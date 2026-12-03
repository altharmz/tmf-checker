from contextlib import ExitStack

import pytest

from tests.stub import Gaps, Stub, serve
from tmf_checker import profile as profiles
from tmf_checker import runner
from tmf_checker.checks import Context
from tmf_checker.client import Client
from tmf_checker.listener import Listener
from tmf_checker.spec import Spec
from tmf_checker.values import Values

RUN_ID = "test01"


def seed(
    stub: Stub, collection: str, count: int, fixtures: dict | None = None, **extra
) -> list[dict]:
    """`count` conformant resources: the spec's minimal create body plus `extra`;
    references point at `fixtures` (class -> resource)."""
    if count == 0:
        return []
    spec = stub.spec
    resource = next(r for r in spec.resources() if r.collection == "/" + collection)
    fixtures = fixtures or {}
    values = Values(spec, "seed", refs=fixtures.get, extra_classes=fixtures)
    body = values.minimal(spec.request_schema(resource.op("POST")))
    return [stub.add(collection, {**body, "name": f"seed-{i}", **extra}) for i in range(count)]


def probe(
    spec: Spec,
    gaps: Gaps | None = None,
    *,
    checks=runner.DEFAULT_READ,
    writes: bool = False,
    count: int = 2,
    resource: str = "productOffering",
    headers: dict | None = None,
    orders: bool = False,
    fixtures: dict | None = None,
    before=None,
    profile: dict | None = None,
    listen: bool = False,
    event_wait: float = 2.0,
    hub_query: str | None = None,
    **extra,
) -> tuple[list[str], Stub]:
    """Run checks on one resource of a stub seeded with `count` items; the finding lines."""
    with ExitStack() as stack:
        stub = stack.enter_context(serve(spec, gaps))
        listener = stack.enter_context(Listener("127.0.0.1", 0)) if listen else None
        seed(stub, resource, count, description="seeded", **extra)
        if before:
            before(stub)
        ctx = Context(
            "TMF620",
            spec,
            Client(stub.base_url, headers),
            RUN_ID,
            allow_writes=writes,
            allow_orders=orders,
            fixtures=fixtures or {},
            profile=profiles.parse(profile, spec) if profile is not None else None,
            listener=listener,
            callback=f"http://127.0.0.1:{listener.port}" if listener else None,
            event_wait=event_wait,
            hub_query=hub_query,
        )
        findings = runner.run(ctx, checks, [resource])
        return [f.line for f in findings], stub


@pytest.fixture(params=[4, 5], ids=["v4", "v5"])
def tmf620(request) -> Spec:
    return Spec.bundled("TMF620", request.param)
