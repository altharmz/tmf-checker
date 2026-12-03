# Using tmf-checker from an AI agent

tmf-checker checks a running TM Forum Open API implementation against the published spec,
over HTTP. It is a non-interactive command-line tool with no account or API key, which
makes it simple for an agent to run. This page tells an agent how to run it safely and how to
read what it prints. People can read [README.md](../README.md) instead.

## Rules

1. **Never point it at production.** Use a test or throwaway environment. Do not use
   `--allow-writes` unless the person you work for has said writes are fine there.
2. **Read-only is the default.** Without `--allow-writes` it sends only GET requests.
3. **`--allow-writes`** creates resources named `tmf-checker-<run id>-<n>` and deletes them
   at the end. It also sends deliberately invalid bodies (the `robustness` check).
4. **`--allow-orders`** also creates orders, which start real processes (provisioning,
   billing), and resources the spec cannot delete (TMF676 payments and refunds), which
   **stay**. Use it only on a throwaway environment, and only when asked to.
5. **Credentials** go in `--header 'Authorization: Bearer ...'`. They are redacted from all
   evidence. Do not put them in files you commit.

## Install and run

```sh
uvx tmf-checker run --api TMF620 --major 5 \
    --base-url https://test.example.com/tmf-api/productCatalogManagement/v5
# or: pip install tmf-checker && tmf-checker run ...
```

- `--base-url` is always the **full API root**, the URL that `/productOffering` is
  appended to. The tool does not derive it from the spec, because most v5 specs declare no
  path.
- `--api` names a bundled spec (`tmf-checker specs` lists all 40). `--major` is 4 or 5
  (default 5). An unbundled spec file can be passed with `--spec FILE`.
- `--resource productOffering` limits the run to one collection, which is faster when you
  iterate on one fix.
- `--json report.json` writes the full report with request and response evidence. Prefer
  it to parsing the text output.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | no gaps (with `--baseline`: no gaps that are not in the baseline) |
| 1 | gaps found (with `--baseline`: new ones) |
| 2 | error: bad arguments, a 401 (stops the run), a 503 (the API is unavailable), a network failure |

## Reading the output

Each finding is one stable line, sorted:

```
<API> <METHOD> <path> <kind> <detail>
TMF620 POST /productOffering location missing
TMF620 PATCH /productOffering/{id} read-only isBundle
TMF620 GET /catalog skipped paging fewer-than-2-items
```

- **Gaps** are every kind except `skipped` and `unprobed`. Each one says what the server
  did against the spec or the TMF630 design guidelines. The list of kinds with their
  meaning is in [docs/checks.md](checks.md), and in `KINDS` in
  `src/tmf_checker/findings.py`.
- **`skipped <check> <reason>`** and **`unprobed <attribute> <reason>`** mean the tool
  could not judge, never that the server is wrong. The most common reason is
  `no-fixture <attr>`: the body needs a reference to an existing resource of another API.
  Supply one with `--fixtures` (below).
- In `--json`, `findings[]` has `line`, `api`, `method`, `path`, `kind`, `detail` and
  `evidence` (request, status, request and response bodies, and for comparisons `sent` and
  `returned`). Read the evidence before you report or fix a gap: the server's error
  message usually says why.

## Before you call a line a server bug

The tool reports against the OAS. Some lines are the server's documented choices, not bugs.
Check the evidence and the implementation's docs first:

- **`refused` / `read-only` with a message like "set by the server"**: the server owns that
  attribute. It deviates from the OAS, but often on purpose.
- **`refused` / `create-status` with "must be one of ..."**: the server has a vocabulary
  the spec leaves free. Give it with `values:` in the fixtures file and run again; the line
  should go.
- **`requires <attr>`**: the server needs something the spec leaves optional, often a
  business rule.
- **`cleanup-failed delete-refused`**: the server keeps records (orders, tickets). Nothing
  to fix in the tool.
- **`unimplemented 404/405`**: the operation is not served. Check whether the
  implementation documents that.

A `server-error` (5xx) for a body the spec allows is almost always a real bug.

## Fixtures

Write checks need existing resources of other APIs to refer to (a party, a billing
account, an offering). Name them by class in a YAML file:

```yaml
values:                     # preferred values for a server's vocabulary
  role: customer
  severity: minor
Party: {id: "25fa...", "@referredType": Individual}
BillingAccount: {id: "aca9...", href: "https://host/tmf-api/accountManagement/v5/billingAccount/aca9..."}
ProductOffering: {id: "6a57..."}
CommunicationMessage.Party: {id: "...", "@referredType": Customer}   # only inside one class
```

Create the fixtures through the implementation's own APIs first. The details are in
[docs/checks.md](checks.md#values-and-fixtures).

## In CI

To lock today's gaps and fail only on new ones:

```sh
tmf-checker run ... --baseline tmf-gaps.txt --update-baseline   # once; commit the file
tmf-checker run ... --baseline tmf-gaps.txt                     # in CI
```

A fixed gap is reported as fixed; delete its line from the baseline. The GitHub Action
`altharmz/tmf-checker@v0.2.0` wraps this, see [README.md](../README.md#in-github-actions).

## What it is not

It is not TM Forum's Conformance Test Kit, and it gives no certification. It is
independent, not affiliated with or endorsed by TM Forum.
