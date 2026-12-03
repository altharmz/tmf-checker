# Changelog

All notable changes are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- `docs/agents.md`, `llms.txt` and `AGENTS.md`: how an AI agent runs tmf-checker safely
  and reads its output. PyPI keywords and classifiers, for discovery.

## [0.2.0] - 2026-12-03

### Added

- Check `filters` (default): an equality filter `?<attr>=<value>` on a list returns only
  resources with that value (TMF630). New kinds `filter-refused`, `filter-ignored` and
  `filter-empty`. Existing baselines may see new lines from it; exclude it with `--checks`.
- `run --profile FILE`: a conformance profile in YAML, per collection: mandatory
  `operations` (others may be unimplemented: `skipped profile optional-operation`),
  mandatory `attributes` (new check `profile`, kind `profile-missing`), and `create`
  attributes a server may require (no `requires` line). See docs/checks.md.
- Check `hub` (with `--allow-writes` and `--listen HOST:PORT`): subscribes to `/hub` with a
  local listener as the callback, expects a create and a delete notification for each base
  resource the spec has listener events for, validates them, and unsubscribes. New kinds
  `event-missing` and `event-body`. Options `--callback-url`, `--event-wait` and
  `--hub-query` (one subscription per event, e.g. `eventType={event}`). Nothing arriving at
  all is a skip (`no-notifications`), since an unreachable callback looks the same.
  It runs as its own phase before the other checks, with a resource of its own that it
  creates and deletes at once, so a server that queues deliveries in order does not hold
  its events behind the other checks' change events.

- Check `robustness` (default with `--allow-writes`): creates without a required attribute,
  with one of another JSON type, with an empty optional array, and with an optional object
  without its `id`. A 5xx is `server-error <probe> <attr>`; a 4xx without the `Error` body
  is `error-body <probe> <attr>`. Existing baselines may see new lines from it.

### Changed

- Seven more bundled APIs: TMF629 Customer, TMF632 Party, TMF633 Service Catalog (v4),
  TMF638 Service Inventory, TMF639 Resource Inventory, TMF641 Service Ordering (v4) and
  TMF669 Party Role.
- Eleven more bundled APIs: TMF621 Trouble Ticket, TMF635 Usage, TMF644 Privacy, TMF667
  Document, TMF677
  Usage Consumption, TMF679 Product Offering Qualification, TMF683 Party Interaction (v4
  and v5), and TMF654 Prepay Balance, TMF670 Payment Method, TMF676 Payment, TMF681
  Communication (v4; upstream has no v5).
- A resource the spec offers no DELETE for (TMF676 payments and refunds) is created only
  with `--allow-orders` (`skipped <check> undeletable` without it); what the run leaves
  is `skipped cleanup no-delete-operation`, with the ids, instead of a `cleanup-failed`
  gap.
- A 503 answer stops the run with exit 2 ("the API is unavailable") instead of being
  reported as gaps.

### Fixed

- A nested PATCH value carries only attributes its `_MVO` schema declares: v5
  `Extensible_MVO` declares no `@type`, and a strict server refuses it as unknown.
- `patch`: the probes share one resource, so a refusal caused by an earlier probe (a bundle
  flag set, say) was reported as `read-only`. A refusal is now confirmed on a fresh
  resource made from the base body before it is a gap.
- `errors`: a POST of malformed JSON answered 404, 405 or 501 (an API with no create, such
  as a read-only inventory) is `unimplemented`, not `error-status malformed-json`.
- A `...RefOrValue` attribute with no fixture to refer to is sent as a value, which the
  spec allows (TMF676 v4 `paymentMethod`), instead of skipping the resource.
- Newer v5 files name the resource schema `<Class>_RES` (TMF639, TMF677): `polymorphism`
  sent `@baseType: Resource_RES`, and class-scoped `values:` needed `Resource_RES.<attr>`.
  Both now use the class name.
- A create answered 405 or 501, or 404 when a GET of the collection is 404 too, is
  `unimplemented <status>` instead of `create-status minimal` (a 404 alone may be about a
  reference in the body, so it stays `create-status`).
- A scalar example of another JSON type than its property (TMF670 v4 `isPreferred:
  "True"`) is no longer sent; a required `@type` that the spec enumerates (TMF670 v4
  payment method kinds) gets an enum value instead of the class name.
- A v4 reference whose schema requires `@type` (TMF641 `RelatedParty`) is sent with it.

## [0.1.0] - 2026-11-23

### Added

- TMF620, TMF622, TMF637, TMF666 and TMF678 specs, v4 and v5, with upstream provenance.
- Spec loader for Swagger 2.0 and OpenAPI 3.0 with schema walking.
- TMF-aware schema validator (discriminator branches, self-mapping discriminators).
- CLI: `specs`, `operations`, `validate`.
- `run`: probe a live API and report one stable line per gap; `--allow-writes`,
  `--checks`, `--resource`, `--header`, `--json` (with evidence), `--baseline` and
  `--update-baseline`. Exit 0 (no gaps, or none new), 1 (gaps), 2 (error).
- Checks `errors`, `lists` (items, listed ids, count headers, `href`, paging), `fields`,
  `missing` (opt-in), and with `--allow-writes` `location` and `roundtrip`; everything
  created is deleted.
- The validator checks `date-time` values (RFC 3339) and reports a `null` once.
- `--fixtures FILE`: existing resources by class for references to other APIs, class-scoped
  entries, and preferred `values:` for a server's vocabulary.
- Checks `requires` (names each attribute the server requires and the spec does not),
  `polymorphism`, `patch-formats` and `patch`; `roundtrip` one level into objects.
- `--html FILE` report; `--allow-orders` (orders are not created without it).
- A composite GitHub Action (`action.yml`): run with a baseline, headers from secrets, and
  the HTML report uploaded as an artifact.
- A release workflow: a `v*` tag publishes to PyPI by trusted publishing.

### Changed

- `openapi-schema-validator` is no longer a dependency (nine fewer packages, no pydantic).
  Validation results are unchanged, except that a `date-time` with a trailing newline is
  now invalid.

### Fixed

- `missing` no longer reports `a.b` for a value the run itself sent without `b` (seen on
  FIWARE as `missing pricingLogicAlgorithm.href` and `missing tax.href`).

- The validator accepts a TMF630 extension subtype inside a `...RefOrValue` (an unknown
  `@type` with a known `@baseType`) and validates it as that base type. A non-string
  `@type` is an error instead of a crash.
- A reference points only at the class it names: `ProductOfferingRef` was pointed at a
  created Product (a substring match), so a server that checks references refused it and
  tmf-checker reported `refused` and `read-only` lines (seen on FIWARE TMF637).
