"""Generated values conform to the spec, and references are never made up."""

import pytest

from tmf_checker.spec import Spec
from tmf_checker.validate import errors
from tmf_checker.values import Unbuildable, Values, class_name

FOUND = {"id": "42", "href": "https://x/42", "name": "n"}


def _create(spec, collection="/productOffering"):
    resource = next(r for r in spec.resources() if r.collection == collection)
    return spec.request_schema(resource.op("POST"))


@pytest.mark.parametrize("major", [4, 5])
@pytest.mark.parametrize("collection", ["/productOffering", "/category", "/productSpecification"])
def test_minimal_body_conforms_to_the_create_schema(major, collection):
    spec = Spec.bundled("TMF620", major)
    schema = _create(spec, collection)
    body = Values(spec, "r1").minimal(schema)
    name = schema["$ref"].rsplit("/", 1)[-1]
    assert errors(spec, name, body) == []
    assert set(body) == spec.required(schema)


def test_v5_minimal_body_has_type_and_quirk_9_attributes():
    body = Values(Spec.bundled("TMF620", 5), "r1").minimal(_create(Spec.bundled("TMF620", 5)))
    assert body["@type"] == "ProductOffering"
    assert {"lastUpdate", "lifecycleStatus"} <= set(body)
    assert body["name"].startswith("tmf-checker-r1-")


@pytest.mark.parametrize("major", [4, 5])
def test_a_period_ends_after_it_starts(major):
    spec = Spec.bundled("TMF620", major)
    period = Values(spec, "r1").value(spec.properties(_create(spec))["validFor"], "validFor")
    assert period["endDateTime"] > period["startDateTime"]


@pytest.mark.parametrize("major", [4, 5])
def test_references_use_the_fixture_of_the_longest_matching_class(major):
    spec = Spec.bundled("TMF620", major)
    asked = []
    values = Values(spec, "r1", refs=lambda c: asked.append(c) or FOUND)
    props = spec.properties(_create(spec))
    price = values.value(props["productOfferingPrice"], "productOfferingPrice")[0]
    assert asked[-1] == "ProductOfferingPrice"  # not ProductOffering
    assert price["id"] == "42"
    bundled = values.value(props["bundledProductOffering"], "bundledProductOffering")[0]
    assert asked[-1] == "ProductOffering" and bundled["id"] == "42"


@pytest.mark.parametrize(
    ("major", "collection", "attr"),
    [
        (4, "/catalog", "relatedParty"),  # v4 RelatedParty: a reference without "Ref"
        (5, "/productOffering", "agreement"),  # another API
        (4, "/category", "parentId"),  # a plain id string
    ],
)
def test_unbuildable_references_say_why(major, collection, attr):
    spec = Spec.bundled("TMF620", major)
    schema = spec.properties(_create(spec, collection))[attr]
    with pytest.raises(Unbuildable, match=f"no-fixture {attr}"):
        Values(spec, "r1", refs=lambda c: FOUND).value(schema, attr)


def test_enum_values_are_stripped():
    """TMF637 v5 ProductStatusType ends with 'aborted ' (spec-quirks #5); the first value
    is used, stripped."""
    spec = Spec.bundled("TMF637", 5)
    value = Values(spec, "r1").value({"$ref": "#/components/schemas/ProductStatusType"})
    assert value == value.strip()


def test_free_strings_use_the_value_the_spec_examples_use():
    """lifecycleStatus is a free string; TMF620 v5's examples say Active. A made-up value
    would test the server's vocabulary, not whether it stores the attribute."""
    spec = Spec.bundled("TMF620", 5)
    body = Values(spec, "r1").minimal(_create(spec))
    assert body["lifecycleStatus"] == "Active"
    assert body["name"].startswith("tmf-checker-r1-")  # our marker, not an example's name
    price = Values(spec, "r1").minimal(_create(spec, "/productOfferingPrice"))
    assert price["priceType"] == "recurring"


def test_preferred_values_win_for_scalars_only():
    """`values:` in the fixtures file: a server's vocabulary (role: customer)."""
    spec = Spec.bundled("TMF666", 5)
    found = {"id": "c1", "@referredType": "Customer"}
    values = Values(
        spec,
        "r1",
        refs=lambda c: found,
        extra_classes={"PartyRole": found},
        preferred={"role": "customer"},
    )
    body = values.minimal(_create(spec, "/billingAccount"))
    party = body["relatedParty"][0]
    assert party["role"] == "customer"
    assert party["partyOrPartyRole"]["@type"] == "PartyRoleRef"
    assert party["partyOrPartyRole"]["@referredType"] == "Customer"


def test_a_nested_merge_value_is_completed_as_its_full_value_object():
    spec = Spec.bundled("TMF622", 5)
    resource = next(r for r in spec.resources() if r.collection == "/productOrder")
    mvo = spec.request_schema(resource.op("PATCH", item=True))
    external = Values(spec, "r1").value(spec.properties(mvo)["externalId"], "externalId")[0]
    assert "id" in external  # ExternalIdentifier_FVO requires it; _MVO does not
    again = Values(spec, "r1")
    first = again.value(spec.properties(mvo)["externalId"], "externalId")[0]["id"]
    assert first != again.value(spec.properties(mvo)["externalId"], "externalId")[0]["id"]
    assert "id" not in Values(spec, "r1").minimal(mvo)  # the top level stays minimal


def test_names_are_unique_per_value():
    spec = Spec.bundled("TMF620", 5)
    values = Values(spec, "r1")
    assert values.minimal(_create(spec))["name"] != values.minimal(_create(spec))["name"]


def test_class_scoped_preferred_values():
    spec = Spec.bundled("TMF666", 5)
    found = {"id": "c1"}
    values = Values(
        spec,
        "r1",
        refs=lambda c: found,
        extra_classes={"PartyRole": found},
        preferred={"role": "customer", "FinancialAccount.role": "owner"},
    )
    with values.scope("FinancialAccount"):
        owner = values.minimal(_create(spec, "/financialAccount"))
    with values.scope("BillingAccount"):
        customer = values.minimal(_create(spec, "/billingAccount"))
    assert owner["relatedParty"][0]["role"] == "owner"
    assert customer["relatedParty"][0]["role"] == "customer"


def test_a_reference_points_only_at_the_class_it_names():
    """FIWARE TMF637: `ProductOfferingRef` was pointed at a created Product (a substring
    match), and the server rightly refused the reference."""
    values = Values(Spec.bundled("TMF637", 4), "t", extra_classes=["ProductOffering"])
    assert values.targets("ProductOfferingRef") == ["ProductOffering"]
    assert values.targets("ProductSpecificationRef") == []
    assert values.targets("ProductRefOrValue") == ["Product"]
    tmf620 = Values(Spec.bundled("TMF620", 5), "t", extra_classes=["Party", "PartyRole"])
    assert "ProductOffering" not in tmf620.targets("ProductOfferingPriceRef")
    assert tmf620.targets("ProductOfferingPriceRef") == ["ProductOfferingPrice"]
    assert tmf620.targets("BundledProductOffering") == ["ProductOffering"]
    assert tmf620.targets("RelatedPartyRefOrPartyRoleRef") == ["PartyRole", "Party"]


def test_a_nested_merge_value_carries_only_what_its_merge_schema_declares():
    """Characteristic_FVO requires @type, but Characteristic_MVO (through an empty
    Extensible_MVO) does not declare it, and a strict server refuses an undeclared
    attribute in a PATCH ("unknown attribute"): it is not sent."""
    spec = Spec.bundled("TMF629", 5)
    patch = spec.properties({"$ref": "#/components/schemas/Customer_MVO"})
    value = Values(spec, "t").value(patch["characteristic"], "characteristic")
    assert "@type" not in value[0] and value[0]["name"]
    create = spec.properties({"$ref": "#/components/schemas/Customer_FVO"})
    assert Values(spec, "t").value(create["characteristic"], "characteristic")[0]["@type"]


def test_a_v4_reference_gets_type_only_when_its_schema_requires_it():
    party = {"id": "p1", "href": "https://x/p1", "name": "p"}
    fixtures = {"Party": party}
    required = Values(
        Spec.bundled("TMF641", 4), "t", refs=fixtures.get, extra_classes=fixtures
    ).value({"$ref": "#/definitions/RelatedParty"}, "relatedParty")
    assert required["@type"] == "RelatedParty"
    optional = Values(
        Spec.bundled("TMF620", 4), "t", refs=fixtures.get, extra_classes=fixtures
    ).value({"$ref": "#/definitions/RelatedParty"}, "relatedParty")
    assert "@type" not in optional


def test_an_example_of_another_type_is_not_used():
    """TMF670 v4 gives the boolean isPreferred the example "True" (spec-quirks #19); an
    example of the right type is still used."""
    spec = Spec.bundled("TMF670", 4)
    props = spec.properties({"$ref": "#/definitions/PaymentMethod_Create"})
    assert props["isPreferred"].get("example") == "True"
    assert Values(spec, "t").value(props["isPreferred"], "isPreferred") is True
    assert Values(spec, "t").value({"type": "string", "example": "card"}, "x") == "card"


def test_a_type_vocabulary_gives_its_first_value_and_a_class_name_otherwise():
    """TMF670 v4 PaymentMethod_Create leaves @type a free string that PaymentMethod
    enumerates (spec-quirks #20): the created resource must be valid when read too."""
    spec = Spec.bundled("TMF670", 4)
    body = Values(spec, "t").minimal({"$ref": "#/definitions/PaymentMethod_Create"})
    enum = spec.properties({"$ref": "#/definitions/PaymentMethod"})["@type"]["enum"]
    assert body["@type"] == enum[0]
    tmf620 = Spec.bundled("TMF620", 5)
    body = Values(tmf620, "t").minimal({"$ref": "#/components/schemas/ProductOffering_FVO"})
    assert body["@type"] == "ProductOffering"


def test_a_preferred_type_is_used_only_from_the_spec_vocabulary():
    """`values: {"@type": tokenizedCard}` picks a kind a server supports; a value outside
    the enum (or a class name the spec does not enumerate) is not taken."""
    spec = Spec.bundled("TMF670", 4)
    schema = {"$ref": "#/definitions/PaymentMethod_Create"}
    assert Values(spec, "t", preferred={"@type": "tokenizedCard"}).minimal(schema)["@type"] == (
        "tokenizedCard"
    )
    assert Values(spec, "t", preferred={"@type": "nonsense"}).minimal(schema)["@type"] == "cash"
    tmf620 = Spec.bundled("TMF620", 5)
    body = Values(tmf620, "t", preferred={"@type": "cash"}).minimal(
        {"$ref": "#/components/schemas/ProductOffering_FVO"}
    )
    assert body["@type"] == "ProductOffering"


def test_a_res_schema_names_its_class_for_scopes_and_base_types():
    """Newer v5 files name the resource schema `Resource_RES` (TMF639, TMF677): class
    scoped preferred values use `Resource.<attr>`, as for every other resource."""
    spec = Spec.bundled("TMF639", 5)
    resource = next(r for r in spec.resources() if r.collection == "/resource")
    assert resource.schema == "Resource_RES" and class_name(resource.schema) == "Resource"
    values = Values(spec, "t", preferred={"Resource.description": "scoped"})
    with values.scope(resource.schema):
        assert values.value({"type": "string"}, "description") == "scoped"


def test_a_ref_or_value_without_a_fixture_is_sent_as_a_value():
    """TMF676 v4 `paymentMethod` is a PaymentMethodRefOrValue: with nothing to refer to,
    a value is valid by the spec. A plain reference without a fixture still cannot be built."""
    spec = Spec.bundled("TMF676", 4)
    value = Values(spec, "t").value({"$ref": "#/definitions/PaymentMethodRefOrValue"}, "pm")
    assert value["name"] and not {"id", "href", "@referredType"} & set(value)
    assert errors(spec, "PaymentMethodRefOrValue", value) == []
    tmf620 = Spec.bundled("TMF620", 5)
    value = Values(tmf620, "t").value({"$ref": "#/components/schemas/AttachmentRefOrValue"}, "a")
    assert value["@type"] == "Attachment" and "id" not in value
    assert errors(tmf620, "AttachmentRefOrValue", value) == []
    with pytest.raises(Unbuildable):
        Values(tmf620, "t").value({"$ref": "#/components/schemas/ProductOfferingRef"}, "po")
