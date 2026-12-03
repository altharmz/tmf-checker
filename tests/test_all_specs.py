"""Every check on every resource of every bundled spec, against a strict stub.

The stub is conformant and refuses any POST or merge-PATCH body that does not validate
against the spec's request schema, so this proves two things per resource: a conformant
server gets no gap line (only skips), and everything the run sends is valid by the spec.
A new bundled spec is covered by adding it to `BUNDLED`.
"""

import pytest

from tests.conftest import seed
from tests.stub import Gaps, serve
from tmf_checker import runner
from tmf_checker.checks import Context
from tmf_checker.client import Client
from tmf_checker.listener import Listener
from tmf_checker.spec import BUNDLED, Spec

# opt-in or input-driven checks: `missing` judges data, `profile` needs a profile
CHECKS = [name for name in runner.CHECKS if name not in ("missing", "profile")]
# existing resources of other APIs that bodies may reference
CLASSES = (
    "Account Agreement BillFormat BillingAccount BillingCycleSpecification "
    "BillPresentationMedia Bucket Catalog Category Channel Contact Customer CustomerBill "
    "FinancialAccount PartyPrivacyProfileSpecification "
    "GeographicAddress GeographicSite Individual Organization Party PartyAccount PartyRole "
    "PaymentMethod Place Product ProductCatalog ProductOffering ProductOfferingPrice "
    "ProductOrder ProductSpecification Quote Resource ResourceSpecification Service "
    "ServiceOrder ServiceSpecification SettlementAccount UsageSpecification"
).split()
FIXTURES = {
    c: {"id": f"fixture-{c}", "href": f"https://fixtures.example/{c}/1", "name": c} for c in CLASSES
}
CASES = [
    (api, major, resource.collection.strip("/"))
    for api, major in sorted(BUNDLED)
    for resource in Spec.bundled(api, major).resources()
]


@pytest.mark.parametrize(
    ("api", "major", "name"), CASES, ids=["-".join(map(str, c)) for c in CASES]
)
def test_a_conformant_server_has_no_gaps_and_every_body_is_valid(api, major, name):
    spec = Spec.bundled(api, major)
    resource = next(r for r in spec.resources() if r.collection == f"/{name}")
    with serve(spec, Gaps(strict=True)) as stub, Listener("127.0.0.1", 0) as listener:
        if resource.op("POST"):
            seed(stub, name, 2, FIXTURES, description="seeded")
        ctx = Context(
            api,
            spec,
            Client(stub.base_url),
            "sweep1",
            allow_writes=True,
            allow_orders=True,
            fixtures=FIXTURES,
            listener=listener,
            callback=f"http://127.0.0.1:{listener.port}",
            event_wait=1.0,
        )
        findings = runner.run(ctx, CHECKS, [name])
    assert [f.line for f in findings if not f.is_skip] == []
    assert ctx.client.log, "nothing was sent"


def test_the_strict_stub_refuses_an_invalid_body():
    spec = Spec.bundled("TMF620", 5)
    with serve(spec, Gaps(strict=True)) as stub:
        client = Client(stub.base_url)
        refused = client.request("POST", "/productOffering", json_body={"name": 1})
        accepted = seed(stub, "productOffering", 1)[0]
        patched = client.request(
            "PATCH", f"/productOffering/{accepted['id']}", json_body={"@type": "ProductOffering"}
        )
    assert refused.status == 400 and "type:string" in refused.body.decode()
    assert patched.status == 200
