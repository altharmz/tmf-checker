"""Run the selected checks over every resource of a spec, then clean up."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator
from dataclasses import replace

from tmf_checker.checks import (
    Context,
    Forbidden,
    create,
    errors,
    fields,
    filters,
    hub,
    lists,
    missing,
    patch,
    profile,
    robustness,
)
from tmf_checker.findings import Finding, unique_sorted
from tmf_checker.spec import Resource

CheckFn = Callable[[Context, Resource], Iterable[Finding]]

# name -> (function, writes)
CHECKS: dict[str, tuple[CheckFn, bool]] = {
    "errors": (errors.run, False),
    "lists": (lists.run, False),
    "fields": (fields.run, False),
    "filters": (filters.run, False),
    "missing": (missing.run, False),
    "profile": (profile.run, False),
    "location": (create.run_location, True),
    "requires": (create.run_requires, True),
    "roundtrip": (create.run_roundtrip, True),
    "polymorphism": (create.run_polymorphism, True),
    "patch-formats": (patch.run_formats, True),
    "patch": (patch.run_patch, True),
    "robustness": (robustness.run, True),
    "hub": (hub.run, True),
}
DEFAULT_READ = ("errors", "lists", "fields", "filters")  # `missing` is opt-in: see its docstring
DEFAULT_WRITE = (
    "location",
    "requires",
    "roundtrip",
    "polymorphism",
    "patch-formats",
    "patch",
    "robustness",
)


# they read what the write checks created, so they run after them
READ_LAST = ("missing", "profile")


def default_checks(
    allow_writes: bool, with_profile: bool = False, with_listener: bool = False
) -> list[str]:
    return [
        *DEFAULT_READ,
        *(DEFAULT_WRITE if allow_writes else ()),
        *(("hub",) if allow_writes and with_listener else ()),
        *(("profile",) if with_profile else ()),
    ]


def run(ctx: Context, checks: Iterable[str], resources: Iterable[str] = ()) -> list[Finding]:
    """All findings, sorted and unique. `resources` limits the run to these collections
    (names without the slash). Created resources are deleted even when a check raises."""
    checks = list(checks)
    for name in checks:
        if name not in CHECKS:
            raise ValueError(f"unknown check {name!r} (known: {', '.join(CHECKS)})")
        if CHECKS[name][1] and not ctx.allow_writes:
            raise ValueError(f"check {name!r} writes to the API: pass --allow-writes")
        if name == "profile" and ctx.profile is None:
            raise ValueError("check 'profile' needs --profile")
        if name == "hub" and (ctx.listener is None or not ctx.callback):
            raise ValueError("check 'hub' needs --listen (and --callback-url)")
    checks.sort(key=lambda name: name in READ_LAST)
    wanted = {r.strip("/") for r in resources}
    found: list[Finding] = []
    selected = [r for r in ctx.spec.resources() if not wanted or r.collection.strip("/") in wanted]
    try:
        if "hub" in checks:  # its own phase first: no other check's events queue ahead
            found.extend(_hub_phase(ctx, selected))
            checks = [name for name in checks if name != "hub"]
        for resource in selected:
            for name in checks:
                try:
                    found.extend(list(CHECKS[name][0](ctx, resource)))
                except Forbidden as exc:
                    method = exc.response.method
                    found.append(
                        ctx.finding(
                            method,
                            resource.collection,
                            "skipped",
                            f"{name} forbidden",
                            exc.response,
                        )
                    )
    finally:
        found.extend(create.cleanup(ctx))
    return unique_sorted(_optional_operations(ctx, found))


def _hub_phase(ctx: Context, selected: list[Resource]) -> Iterator[Finding]:
    """Subscribe, create and delete one resource per collection, wait, unsubscribe."""
    yield from hub.subscribe(ctx, selected)
    try:
        for resource in selected:
            try:
                yield from hub.run(ctx, resource)
            except Forbidden as exc:
                yield ctx.finding(
                    exc.response.method,
                    resource.collection,
                    "skipped",
                    "hub forbidden",
                    exc.response,
                )
    finally:
        yield from hub.finish(ctx)


def _optional_operations(ctx: Context, found: list[Finding]) -> Iterator[Finding]:
    """An operation the profile does not make mandatory may be unimplemented."""
    for f in found:
        if (
            f.kind == "unimplemented"
            and ctx.profile
            and ctx.profile.optional_operation(f.method, f.path)
        ):
            yield replace(f, kind="skipped", detail="profile optional-operation")
        else:
            yield f
