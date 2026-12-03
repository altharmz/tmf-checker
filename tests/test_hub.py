"""`hub`: proven both ways against the stub, which notifies a local listener."""

import pytest

from tests.conftest import probe
from tests.stub import Gaps
from tmf_checker import runner

HUB = "TMF620 POST /hub"
ON_CREATE = "TMF620 POST /listener/productOfferingCreateEvent"
ON_DELETE = "TMF620 POST /listener/productOfferingDeleteEvent"


def hub_lines(tmf620, gaps=None, **kw):
    lines, stub = probe(tmf620, gaps, checks=("hub",), writes=True, listen=True, **kw)
    return [line for line in lines if "unprobed" not in line], stub


@pytest.mark.parametrize("notify", [None, "as-is"], ids=["listener-path", "callback-as-is"])
def test_clean_hub_has_no_lines_and_is_unsubscribed(tmf620, notify):
    lines, stub = hub_lines(tmf620, Gaps(notify=notify))
    assert lines == []
    assert ("POST", "/api/hub") in stub.requests
    assert stub.hubs == {}  # the subscription was deleted


def test_hub_needs_a_listener_and_writes(tmf620):
    with pytest.raises(ValueError, match="--listen"):
        probe(tmf620, checks=("hub",), writes=True)
    with pytest.raises(ValueError, match="--allow-writes"):
        probe(tmf620, checks=("hub",), listen=True)


def test_hub_is_a_default_check_only_with_writes_and_a_listener():
    assert "hub" in runner.default_checks(True, with_listener=True)
    assert "hub" not in runner.default_checks(True)
    assert "hub" not in runner.default_checks(False, with_listener=True)


def test_no_hub_operation_is_unimplemented_and_stops_the_check(tmf620):
    lines, stub = hub_lines(tmf620, Gaps(no_hub=True))
    assert lines == [f"{HUB} skipped hub no-subscription", f"{HUB} unimplemented 404"]


def test_a_subscription_answered_with_the_wrong_status(tmf620):
    lines, _ = hub_lines(tmf620, Gaps(hub_status=200))
    assert lines == [f"{HUB} create-status minimal"]


def test_a_subscription_answer_without_id_is_invalid_in_v4():
    from tmf_checker.spec import Spec

    lines, stub = hub_lines(Spec.bundled("TMF620", 4), Gaps(hub_without_id=True))
    assert lines == [f"{HUB} invalid id required"]
    assert not any(method == "DELETE" and "/hub/" in path for method, path in stub.requests)


def test_no_notification_at_all_is_a_skip_never_a_gap(tmf620):
    """An unreachable callback and a silent server look the same from here."""
    lines, _ = hub_lines(tmf620, Gaps(notify="none"), event_wait=0.3)
    assert lines == [f"{HUB} skipped hub no-notifications"]


@pytest.mark.parametrize(
    ("event", "line"),
    [
        ("ProductOfferingCreateEvent", f"{ON_CREATE} event-missing create"),
        ("ProductOfferingDeleteEvent", f"{ON_DELETE} event-missing delete"),
    ],
)
def test_a_missing_event_is_found_once_others_arrive(tmf620, event, line):
    lines, _ = hub_lines(tmf620, Gaps(skip_events={event}), event_wait=0.3)
    assert lines == [line]


def test_an_event_about_another_resource_does_not_count(tmf620):
    lines, _ = hub_lines(tmf620, Gaps(other_id_events=True), event_wait=0.3)
    assert lines == [f"{ON_CREATE} event-missing create", f"{ON_DELETE} event-missing delete"]


def test_an_invalid_event_body_is_found(tmf620):
    lines, _ = hub_lines(tmf620, Gaps(bad_events=True))
    assert lines == [
        f"{ON_CREATE} event-body eventTime format:date-time",
        f"{ON_DELETE} event-body eventTime format:date-time",
    ]


def test_no_delete_event_is_expected_when_the_delete_failed(tmf620):
    lines, _ = hub_lines(tmf620, Gaps(no_delete=True), event_wait=0.3)
    assert [line for line in lines if "event" in line] == []


def test_a_server_that_needs_a_query_is_checked_with_hub_query(tmf620):
    lines, stub = hub_lines(tmf620, Gaps(unfiltered_silent=True), event_wait=0.3)
    assert lines == [f"{HUB} skipped hub no-notifications"]
    lines, stub = hub_lines(
        tmf620,
        Gaps(unfiltered_silent=True, skip_events={"ProductOfferingDeleteEvent"}),
        hub_query="eventType={event}",
        event_wait=0.3,
    )
    assert lines == [f"{ON_DELETE} event-missing delete"]
    subscribed = [path for method, path in stub.requests if (method, path) == ("POST", "/api/hub")]
    assert len(subscribed) == 2  # create and delete of productOffering
    assert stub.hubs == {}  # both deleted


def test_a_refused_query_stops_the_check(tmf620):
    lines, _ = hub_lines(tmf620, Gaps(hub_status=400), hub_query="eventType={event}")
    assert lines == [f"{HUB} create-status query", f"{HUB} skipped hub no-subscription"]


def test_a_delete_event_may_carry_only_the_id_but_a_create_event_may_not():
    """v5 ProductOffering requires @type: an id-only create event lacks it, an id-only
    delete event is a partial representation (not judged on `required`)."""
    from tmf_checker.spec import Spec

    lines, _ = hub_lines(Spec.bundled("TMF620", 5), Gaps(id_only_events=True))
    assert lines == [f"{ON_CREATE} event-body event.productOffering.@type required"]


def test_the_hub_runs_its_own_phase_before_the_other_checks(tmf620):
    """A server that queues deliveries sends them in order: the hub's events must not wait
    behind the other checks' (a change event per PATCH). So the hub creates and deletes
    its own resource and unsubscribes before any other check writes."""
    lines, stub = probe(tmf620, checks=("patch", "hub"), writes=True, listen=True)
    assert [line for line in lines if "event-" in line] == []
    requests = stub.requests
    unsubscribe = next(i for i, (m, p) in enumerate(requests) if m == "DELETE" and "/hub/" in p)
    first_patch = next(i for i, (m, _) in enumerate(requests) if m == "PATCH")
    own_delete = next(i for i, (m, p) in enumerate(requests) if m == "DELETE" and "/hub/" not in p)
    assert own_delete < unsubscribe < first_patch
