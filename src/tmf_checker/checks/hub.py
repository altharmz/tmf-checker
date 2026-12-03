"""`hub` (writes, with `--listen`): the server notifies a subscriber of creates and deletes.

1. Subscribe: POST `/hub` with the spec's minimal body and `callback` set to the local
   listener (`--callback-url`). 201 and a body that validates against the spec's answer
   (v4 `EventSubscription`, v5 `Hub`); 404/405/501 is `unimplemented`, another status is
   `create-status minimal`. Without a subscription the check stops: `skipped hub ...`.
   `query` is optional and its syntax is not in the OAS, so there is no query by default;
   `--hub-query 'eventType={event}'` makes one subscription per expected event instead,
   for a server that notifies only subscriptions naming an event type.
2. For every collection the spec has a `/listener/<collection>CreateEvent` or
   `...DeleteEvent` for: one more create from the base body (fresh `name`), notified; then
   its DELETE at once, notified too.
3. Wait up to `--event-wait` seconds for every expected notification. A
   notification is the expected one when its `eventType`, `@type` or the last segment of
   the path it was POSTed to names the event (case ignored), and an object with the
   resource's `id` is somewhere in its body. Servers differ in whether they append
   `/listener/<eventName>` to the callback, so the path is not judged.
4. Unsubscribe: DELETE `/hub/{id}`; a refusal is `cleanup-failed`.

A delete event is judged as a partial representation, like a `fields=` answer: inside
`event`, a missing required attribute is not a gap (servers often send only the deleted
resource's `id`, and no public rule says otherwise); a wrong type or a null still is.

All of this is one phase **before the other checks**: a server that queues deliveries
sends the events in order, so the other write checks' events (a change event per PATCH)
must not queue ahead of the ones waited for; the subscription is deleted when the wait
ends, and a server rightly drops what it had not sent.

Lines are on the listener operation: `POST /listener/productOfferingCreateEvent
event-missing create`, and `event-body <path> <keyword>` when a matched notification does
not validate against the listener's request schema.

**No notification at all is a skip, never a gap** (`skipped hub no-notifications`): a
callback the server cannot reach (a container without a route to the host) looks the same
as a server that sends nothing. Once any notification arrives, the callback is proven
reachable and a missing one is a gap.

Not checked yet: attribute-value-change and state-change events, `query` filtering,
and that nothing arrives after unsubscribing.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Any
from urllib.parse import quote

from tmf_checker.checks import NOT_IMPLEMENTED, Context, Forbidden, check_auth, item_path
from tmf_checker.checks import create as creates
from tmf_checker.client import Response
from tmf_checker.findings import Finding
from tmf_checker.listener import Notification
from tmf_checker.spec import Resource, schema_name
from tmf_checker.validate import issues
from tmf_checker.values import Unbuildable

HUB = "/hub"


@dataclass
class Expected:
    resource: Resource
    trigger: str  # "create" or "delete"
    resource_id: str
    listener_path: str  # /listener/productOfferingCreateEvent

    @property
    def event(self) -> str:
        name = self.listener_path.rsplit("/", 1)[-1]
        return name[:1].upper() + name[1:]


@dataclass
class Subscription:
    ids: list[str] = field(default_factory=list)  # to delete at the end
    skip: str | None = None
    response: Response | None = None  # the first subscription's answer
    expected: list[Expected] = field(default_factory=list)


def _listener_path(ctx: Context, resource: Resource, suffix: str) -> str | None:
    path = f"/listener{resource.collection}{suffix}Event"
    found = any(op.path == path for op in ctx.spec.operations(listeners=True))
    return path if found else None


def events(ctx: Context, resources: list[Resource]) -> list[str]:
    """The create and delete event names the spec has a listener for, sorted."""
    names = set()
    for resource in resources:
        for suffix in ("Create", "Delete"):
            path = _listener_path(ctx, resource, suffix)
            if path:
                name = path.rsplit("/", 1)[-1]
                names.add(name[:1].upper() + name[1:])
    return sorted(names)


def subscribe(ctx: Context, resources: list[Resource]) -> Iterator[Finding]:
    """POST /hub, before any write check creates something: one subscription without a
    query, or with `--hub-query` one per event the run may cause."""
    sub = Subscription()
    ctx.hub = sub
    op = next((o for o in ctx.spec.operations() if (o.method, o.path) == ("POST", HUB)), None)
    if op is None:
        sub.skip = "no-hub-operation"
        return
    schema = ctx.spec.request_schema(op)
    body: dict[str, Any] = {}
    if schema is not None:
        try:
            body = creates.values(ctx).minimal(schema)
        except Unbuildable:
            body = {}
    body["callback"] = ctx.callback
    body.pop("query", None)
    if ctx.hub_query:
        bodies = [
            {**body, "query": ctx.hub_query.replace("{event}", e)} for e in events(ctx, resources)
        ]
    else:
        bodies = [body]
    for one in bodies:
        response = ctx.client.request("POST", HUB, json_body=one)
        try:
            check_auth(response)
        except Forbidden:
            sub.skip = "forbidden"
            return
        sub.response = sub.response or response
        answer = response.json() if isinstance(response.json(), dict) else {}
        if response.status in NOT_IMPLEMENTED:
            sub.skip = "no-subscription"
            yield ctx.finding("POST", HUB, "unimplemented", str(response.status), response)
            return
        if not response.ok:
            sub.skip = "no-subscription"
            detail = "query" if "query" in one else "minimal"
            yield ctx.finding("POST", HUB, "create-status", detail, response)
            return
        hub_id = creates.created_id(response, answer)
        if hub_id is not None:
            sub.ids.append(hub_id)
        if response.status != 201:
            yield ctx.finding("POST", HUB, "create-status", "minimal", response)
        answer_schema = schema_name(ctx.spec.response_schema(op, str(response.status)))
        if answer_schema:
            yield from ctx.schema_findings("POST", HUB, answer_schema, answer, response)


def run(ctx: Context, resource: Resource) -> Iterator[Finding]:
    """Create one resource of its own from the base body, delete it at once, and expect
    both notifications (runs in the hub phase, before the other write checks)."""
    sub: Subscription | None = ctx.hub
    if sub is None or sub.skip or not resource.op("POST"):
        return
    on_create = _listener_path(ctx, resource, "Create")
    on_delete = _listener_path(ctx, resource, "Delete")
    if not on_create and not on_delete:
        return
    creation, findings = creates.prepare(ctx, resource, "hub")
    yield from findings
    if creation is None or creation.id is None:
        return
    body = dict(creation.base)
    if isinstance(body.get("name"), str):  # some servers refuse a second resource's name
        body["name"] = creates.values(ctx).value({"type": "string"}, "name")
    response, answer = creates.post(ctx, resource, body)
    own = creates.created_id(response, answer)
    if own is None:
        yield ctx.finding("POST", resource.collection, "skipped", "hub second-create", response)
        return
    if on_create:
        sub.expected.append(Expected(resource, "create", own, on_create))
    if on_delete and resource.op("DELETE", item=True):
        deleted = ctx.client.request("DELETE", item_path(resource, own))
        if deleted.ok:
            ctx.created.remove((resource, own))
            sub.expected.append(Expected(resource, "delete", own, on_delete))
        # else the final cleanup tries again and reports it


def finish(ctx: Context) -> Iterator[Finding]:
    """After cleanup: wait for the notifications, judge them, unsubscribe."""
    sub: Subscription | None = ctx.hub
    if sub is None:
        return
    if sub.skip:
        yield ctx.finding("POST", HUB, "skipped", f"hub {sub.skip}")
        return
    try:
        expected = [e for e in sub.expected if e.trigger == "create" or _deleted(ctx, e)]
        assert ctx.listener is not None
        ctx.listener.wait(
            lambda got: all(_match(got, e) for e in expected), ctx.event_wait if expected else 0
        )
        received = list(ctx.listener.received)
        if expected and not received:
            yield ctx.finding("POST", HUB, "skipped", "hub no-notifications", sub.response)
            return
        for e in expected:
            note = _match(received, e)
            if note is None:
                yield ctx.finding(
                    "POST",
                    e.listener_path,
                    "event-missing",
                    e.trigger,
                    resource_id=e.resource_id,
                    received=[n.path for n in received],
                )
            else:
                yield from _validate(ctx, e, note)
    finally:
        yield from _unsubscribe(ctx, sub)


def _deleted(ctx: Context, e: Expected) -> bool:
    """The cleanup's DELETE of this resource succeeded."""
    url = ctx.client.url(item_path(e.resource, e.resource_id))
    return any(r.method == "DELETE" and r.url == url and r.ok for r in ctx.client.log)


def _match(received: list[Notification], e: Expected) -> Notification | None:
    for note in received:
        body = note.json()
        if not isinstance(body, dict):
            continue
        names = {
            str(body.get("eventType", "")).lower(),
            str(body.get("@type", "")).lower(),
            note.path.split("?", 1)[0].rstrip("/").rsplit("/", 1)[-1].lower(),
        }
        if e.event.lower() in names and _has_id(body, e.resource_id):
            return note
    return None


def _has_id(node: Any, rid: str) -> bool:
    if isinstance(node, dict):
        if str(node.get("id")) == rid:
            return True
        return any(_has_id(v, rid) for v in node.values())
    if isinstance(node, list):
        return any(_has_id(v, rid) for v in node)
    return False


def _validate(ctx: Context, e: Expected, note: Notification) -> Iterator[Finding]:
    op = next((o for o in ctx.spec.operations(listeners=True) if o.path == e.listener_path), None)
    schema = ctx.spec.request_schema(op) if op else None
    name = schema_name(schema)
    if not name:
        return
    for issue in issues(ctx.spec, name, note.json()):
        if (
            e.trigger == "delete"
            and issue.keyword == "required"
            and issue.path.startswith("event.")
        ):
            continue  # a delete event may carry only the identity of what was deleted
        yield ctx.finding(
            "POST",
            e.listener_path,
            "event-body",
            f"{issue.path or '.'} {issue.keyword}",
            message=issue.message,
            **note.evidence(),
        )


def _unsubscribe(ctx: Context, sub: Subscription) -> Iterator[Finding]:
    item = f"{HUB}/{{id}}"
    if not any((o.method, o.path) == ("DELETE", item) for o in ctx.spec.operations()):
        return
    for hub_id in sub.ids:
        response = ctx.client.request("DELETE", f"{HUB}/{quote(hub_id, safe='')}")
        if not response.ok and response.status != 404:
            yield ctx.finding("DELETE", item, "cleanup-failed", "delete-refused", response)
