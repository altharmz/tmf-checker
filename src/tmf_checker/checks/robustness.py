"""`robustness` (writes): the server answers bad and edge-case bodies without a 5xx.

On the body the base create was accepted with (create.py), one change at a time:

- `without <attr>`: a required attribute of the create schema left out (invalid);
- `wrong-type <attr>`: that attribute with a JSON value of another type (invalid);
- `empty <attr>`: an optional array attribute as `[]`, which the spec allows when the
  array has no `minItems` (valid);
- `no-id <attr>`: an optional object attribute whose schema has an `id` it does not
  require, sent without `id` or `href` (valid by the schema; a server that checks
  references may refuse it, which is fine). FIWARE answered 500 to a v4
  `bundledProductOffering` without `id`.

A 5xx is `server-error <probe> <attr>`: a server must answer a body it cannot take with a
4xx, and must take a valid one. A 4xx must carry the spec's `Error` resource
(`error-body <probe> <attr>`), as for malformed JSON in `errors`. Nothing else is judged:
accepting an invalid body is leniency, not a gap, and refusing an empty array may be a
business rule. Whatever a probe creates is deleted at the end.
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from tmf_checker.checks import Context
from tmf_checker.checks.create import (
    SERVER_SET,
    create_schema,
    post,
    prepare,
    probe_attributes,
    values,
)
from tmf_checker.client import Response
from tmf_checker.findings import Finding
from tmf_checker.spec import Resource
from tmf_checker.validate import errors
from tmf_checker.values import Unbuildable


def run(ctx: Context, resource: Resource) -> Iterator[Finding]:
    if not resource.op("POST"):
        return
    creation, findings = prepare(ctx, resource, "robustness")
    yield from findings
    if creation is None or creation.id is None:
        return
    schema = create_schema(ctx, resource)
    assert schema is not None
    base = creation.base
    props = ctx.spec.properties(schema)
    for attr in sorted(ctx.spec.required(schema)):
        if attr in SERVER_SET or attr not in base:
            continue
        yield from _probe(
            ctx, resource, {k: v for k, v in base.items() if k != attr}, "without", attr
        )
        wrong = _wrong_type(ctx, props.get(attr, {}), base[attr])
        yield from _probe(ctx, resource, {**base, attr: wrong}, "wrong-type", attr)
    for attr, sub in sorted(probe_attributes(ctx, schema).items()):
        resolved = ctx.spec.resolve(sub)
        if resolved.get("type") == "array" and not resolved.get("minItems"):
            yield from _probe(ctx, resource, {**base, attr: []}, "empty", attr)
        value = _without_id(ctx, sub)
        if value is not None:
            yield from _probe(ctx, resource, {**base, attr: value}, "no-id", attr)


def _without_id(ctx: Context, schema: dict[str, Any]) -> Any:
    """A value of an object (or array of objects) schema that has an optional `id`, built
    with its scalar attributes and without `id` and `href`; None when there is none."""
    resolved = ctx.spec.resolve(schema)
    is_array = resolved.get("type") == "array"
    item = resolved.get("items", {}) if is_array else schema
    props = ctx.spec.properties(item)
    if "id" not in props or "id" in ctx.spec.required(item):
        return None
    value: dict[str, Any] = {}
    for name, sub in props.items():
        if name in ("id", "href") or name.startswith("@"):
            continue
        kind = ctx.spec.resolve(sub).get("type")
        if name in ctx.spec.required(item) or (name == "name" and kind == "string"):
            try:
                value[name] = values(ctx).value(sub, name)
            except Unbuildable:
                return None
    if not value:
        return None
    return [value] if is_array else value


def _wrong_type(ctx: Context, schema: dict[str, Any], current: Any) -> Any:
    """A JSON value of another type than the schema's (or than the current value's)."""
    kind = ctx.spec.resolve(schema).get("type")
    if kind is None:
        kind = {str: "string", bool: "boolean", int: "integer", float: "number"}.get(
            type(current), "object"
        )
    return 12345 if kind == "string" else "tmf-checker"


def _probe(
    ctx: Context, resource: Resource, body: dict[str, Any], probe: str, attr: str
) -> Iterator[Finding]:
    response, _ = post(ctx, resource, body)
    path, detail = resource.collection, f"{probe} {attr}"
    if response.status >= 500:
        yield ctx.finding("POST", path, "server-error", detail, response)
    elif 400 <= response.status < 500 and probe not in ("empty", "no-id"):
        yield from _error_body(ctx, path, detail, response)


def _error_body(ctx: Context, path: str, detail: str, response: Response) -> Iterator[Finding]:
    body = response.json()
    problems = ["the body is not JSON"] if body is None else errors(ctx.spec, "Error", body)
    if problems:
        yield ctx.finding("POST", path, "error-body", detail, response, problems=problems)
