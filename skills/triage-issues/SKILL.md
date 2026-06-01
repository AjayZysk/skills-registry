---
name: triage-issues
description: "Promotes Backlog issues to Todo on a GitHub Projects v2 board — derives Priority/Area/Module from labels + title heuristics, flags missing labels and suspected duplicates, requires user approval before mutations."
license: Proprietary
compatibility: Requires gh CLI authenticated with a GitHub token that has `project` and `read:org` scopes. Requires GraphQL access to github.com. Designed for Claude Code.
allowed-tools: Bash(gh:*) Read
metadata:
  version: "1.0.0"
  author: Varun U
  email: varun@zysk.tech
  category: engineering-practice
  tags: project-board github triage graphql workflow
  product: tms
  sprint: "4"
  tested_with: claude-opus-4-7
  user-invocable: "true"
---

# Triage Issues

> Board hygiene for project #18. Auto-add already drops new issues at `Status = Backlog` with no fields set. This skill walks the Backlog, fills in Priority/Severity/Area/Module from the issue's labels and title, flags items that can't be triaged automatically (missing required labels, no module signal, suspected duplicates), and on your approval promotes well-labelled items to `Todo`.

## Configuration

All TMS-specific values (org, project number, field IDs, option IDs, module taxonomy) are in [`references/field-ids.md`](references/field-ids.md) and [`references/module-heuristics.md`](references/module-heuristics.md). **Read those files at the start of any run.** To adapt this skill for a different org or project, update those two files only — do not edit SKILL.md.

| Setting | Value | Where to change |
|---|---|---|
| Organization | `zyni-ai` | `references/field-ids.md` |
| Project number | `18` | `references/field-ids.md` |
| Field / option IDs | `PVT_*`, `PVTSSF_*` | `references/field-ids.md` |
| Module taxonomy | TMS modules | `references/module-heuristics.md` |

## When to use

- Weekly triage cadence to drain the Backlog
- After a batch of new issues lands (e.g., post `/auto-ship` if you opened parent issues)
- Before sprint planning, to make sure board fields reflect reality

### When NOT to use

- To work on a Todo issue — use `/backlog-burn-down` or `/ship-issue`
- To enforce template completeness — use `/gsd-inbox` (different concern)
- To handle stale issues — the `status: stale` label automation auto-applies at 60+ days and auto-closes after another 14 days. This skill only **reports** stale candidates.

## Steps

### Step 0 — Create tasks

**MANDATORY.** TaskCreate one todo per remaining step (1–8). Mark `in_progress`/`completed`. Anti-skip discipline.

### Step 1 — Fetch Backlog items + their current field values

Read [`references/field-ids.md`](references/field-ids.md) to get the current org, project number, and field IDs before constructing any query or mutation.

Paginate with `after: <endCursor>` until `hasNextPage: false`, accumulating nodes across pages. **GitHub caps `first:` at 100** (anything higher returns `EXCESSIVE_PAGINATION` and silently yields zero results). The project board commonly carries 400+ items across all statuses; one page of 100 in insertion order will only cover a fraction of the Backlog.

```bash
gh api graphql -f query='
query($cursor: String) {
  organization(login: "zyni-ai") {
    projectV2(number: 18) {
      items(first: 100, after: $cursor) {
        pageInfo { hasNextPage endCursor }
        nodes {
          id
          fieldValues(first: 20) {
            nodes {
              ... on ProjectV2ItemFieldSingleSelectValue {
                field { ... on ProjectV2SingleSelectField { name } }
                name
                optionId
              }
            }
          }
          content {
            ... on Issue {
              number
              title
              body
              url
              state
              labels(first: 20) { nodes { name } }
            }
          }
        }
      }
    }
  }
}' -f cursor=""
```

After collecting nodes from every page, filter for triage candidates:

```bash
# Applied to the accumulated nodes from all pages:
.[]
  | select(.content.state == "OPEN")
  | select(.fieldValues.nodes[]? | select(.field.name == "Status" and .name == "Backlog"))
  # Idempotency: skip items that already have Priority set
  | select((.fieldValues.nodes[]? | select(.field.name == "Priority")) | not)
```

The idempotency filter prevents double-run confusion: items already promoted to Todo (which have Priority set) won't appear in the triage table or be mutated again.

If, after pagination + filtering, the Backlog set is empty, exit cleanly: "Backlog is empty — nothing to triage."

### Step 2 — Derive intended field values

Read [`references/module-heuristics.md`](references/module-heuristics.md) for the full module mapping table and tokenization algorithm before this step.

For each Backlog item, build a derivation table from the issue's labels and title.

#### Priority (required)

From the `priority:` label. 1:1 mapping — see `references/field-ids.md` Priority table.

If no `priority:` label is present, mark the item `needs-labels` and skip promotion.

#### Severity (skip — user sets manually)

Severity is the bug's impact magnitude (data loss, blocks login, crash for 5% of users) — orthogonal to Priority (when we schedule it). It is **not** derivable from labels. Leave Severity unset.

#### Area (optional)

From the `area:` label. 1:1 mapping — see `references/field-ids.md` Area section. If multiple `area:` labels exist (rare), pick the first; flag in the report.

#### Module (heuristic)

Apply the heuristic table from [`references/module-heuristics.md`](references/module-heuristics.md) top-down, first match wins. If no row matches cleanly, **leave Module unset** — a wrong Module routes sprint planning incorrectly.

#### Environment (skip)

Leave unset. It's a runtime field (Dev/QA/Prod) used to mark where bugs were observed, which can't be derived from labels.

#### Status target

- All required fields derivable (`priority:` label present) → target `Todo`
- Any required field missing → leave at `Backlog`, flag `needs-labels`

### Step 3 — Detect items missing required labels

Required: at least one `type:*` AND at least one `priority:*`. Optional but warn-on-missing: `area:*`.

| Has `type:*`? | Has `priority:*`? | Has `area:*`? | Verdict |
|---|---|---|---|
| ✓ | ✓ | ✓ | OK to promote |
| ✓ | ✓ | ✗ | OK to promote, recommend area label |
| ✗ | — | — | `needs-labels` — defer |
| ✓ | ✗ | — | `needs-labels` — defer |

`needs-labels` items don't get promoted this run. They show up in the report so the user can label them and re-invoke.

### Step 4 — Detect suspected duplicates

Apply the Jaccard-similarity algorithm from [`references/module-heuristics.md`](references/module-heuristics.md) (Tokenization section). For each Backlog item, compare its title against every other open issue on the project (Backlog + Todo + In Progress).

Flag pairs where `similarity ≥ 0.75` AND `min(|tokens(a)|, |tokens(b)|) ≥ 5` AND at least one shared label.

Surface suspected duplicate pairs in the report. Do **not** auto-close — duplicate decisions are user calls.

### Step 5 — Stale report (read-only)

Count and list items currently carrying the `status: stale` label. Do not modify them.

```
Stale items (auto-close pending):
  #N  | last update <date>  | <title>
```

The repo automation auto-applies the label at 60 days inactivity and auto-closes after another 14 days. This skill defers entirely.

### Step 6 — Print triage table and STOP

Show four sections in this order. **🛑 Wait for user approval before any writes.**

```
TRIAGE TABLE — project #18 — <date>
=====================================
Backlog items scanned:    <N>
To be promoted to Todo:   <N>
Need labels (defer):      <N>
Suspected duplicates:     <N pairs>
Stale (FYI only):         <N>

PROMOTING TO TODO
-----------------
#  | type        | priority | area     | module     | title
#42| bug         | high     | security | (unset)    | fix(proctoring): camera shutter not detected
#38| tech-debt   | low      | dx       | Internals  | refactor: extract toError() helper
...

NEEDS LABELS (deferred)
-----------------------
#  | missing       | title
#80| priority:*    | Voice Interview – Video Upload Failure
#75| type:*        | (no labels at all) Investigate flaky test on dev
...

SUSPECTED DUPLICATES (review)
-----------------------------
#42 ↔ #65   sim=0.82   bug,security   "fix(proctoring): camera shutter not detected"
                                       "fix(proctoring): camera detection failure on shutter close"

STALE (FYI — auto-closing per repo automation)
----------------------------------------------
#101 | last activity 67 days ago | Old discussion about adaptive feedback
```

🛑 **Wait for user approval.** Acceptable responses:
- "yes" / "go" / "proceed" → execute Step 7 for all "PROMOTING TO TODO" items
- "skip #N" or "promote only #X, #Y" → execute Step 7 for the named subset
- "no" / "cancel" → exit without writes

### Step 7 — Execute mutations

Read field and option IDs from [`references/field-ids.md`](references/field-ids.md) immediately before running any mutation. Do not rely on values cached earlier in the session.

For each approved item, run mutations **sequentially** (parallel risks GraphQL rate limits and makes failure attribution harder). On Backlogs larger than 20 items, add a 500ms pause between items.

Sequence per item:

1. **Set Priority field** (using Priority field ID + priority option ID from `references/field-ids.md`)
2. **Set Area** (only if `area:*` label present; use Area field ID + area option ID)
3. **Set Module** (only if heuristic matched unambiguously; use Module field ID + module option ID)
4. **Move Status to Todo** (final step — only after all field-setting mutations succeed)

If a field mutation fails partway, **skip the Status promotion** for that item and report the partial state. Do not promote to `Todo` with broken fields. The user can re-run the skill to retry.

```bash
# Example: Set Priority field
gh api graphql -f query='
mutation {
  updateProjectV2ItemFieldValue(input: {
    projectId: "<projectId from references/field-ids.md>"
    itemId: "<projectItemId>"
    fieldId: "<Priority fieldId from references/field-ids.md>"
    value: { singleSelectOptionId: "<priorityOptionId from references/field-ids.md>" }
  }) { projectV2Item { id } }
}'
```

### Step 8 — Report

```
TRIAGE COMPLETE — project #18 — <date>
========================================
Promoted to Todo:        <N> items
Failed mid-mutation:     <N> items (Status not promoted; fields partially set)
Deferred (needs-labels): <N> items
Suspected duplicates:    <N pairs surfaced — your decision
Stale (FYI):             <N items — automation handles

PROMOTED
--------
#42  http://...  →  Todo (priority: P1 High, area: security, module: unset — peer feature)
#38  http://...  →  Todo (priority: P3 Low, area: dx, module: Internals)

DEFERRED
--------
#80  needs `priority:*` — please label and re-invoke /triage-issues

PARTIAL
-------
#92  set priority, FAILED at area mutation: <error>
     Re-invoke to retry.

Suggested follow-ups:
  - Label and re-run on the deferred items
  - Review the duplicate pairs above
  - For partial items, investigate the error before re-running
```

## Output

- **Format:** Triage table at Step 6 + final report at Step 8
- **Location:** Printed to chat; mutations to GitHub Projects v2 fields (Priority / Area / Module / Status) on approved items
- **Side effects:** Backlog → Todo status promotions, Priority/Area/Module field sets on the project board

## Example

**User says:** "Triage the Backlog."

**Claude does:** Reads `references/field-ids.md` for IDs. Paginates every project item, filters to open + Backlog + no Priority set (idempotency guard), derives Priority from `priority:*` labels, Area from `area:*` labels, Module from heuristics in `references/module-heuristics.md`, flags missing-label items and suspected duplicates, surfaces a triage table at the 🛑 gate. On "go", runs sequential mutations per item using IDs from `references/field-ids.md`, reports promoted / deferred / partial counts.

**Result:** Backlog drains into Todo with consistent field values, no guessed Modules, no auto-closed duplicates (user decides). Safe to re-run — already-promoted items are skipped.

## Red flags

- **Skipping Step 0** (Create tasks) when invoked from another skill → step 0's todos coexist with the parent's task list, never replace them.
- **Reading field/option IDs from SKILL.md instead of `references/field-ids.md`** → IDs live in the reference file as the single source of truth. Drift breaks every board-touching skill.
- **Promoting an item to `Todo` despite a failed field mutation** → no. Leave at `Backlog` if any required field setter failed.
- **Auto-closing duplicates** → never. Surface and let the user decide.
- **Acting on `status: stale` items** → defer to the repo's automation. This skill only reports them.
- **Setting `Module` from a guess** → if the heuristic table doesn't match cleanly, leave Module unset.
- **Running mutations in parallel** → sequential per-item, sequential field-then-status.
- **Using `first: 200` or omitting the pagination loop** → GitHub's per-page cap is 100; `first: 200` returns `EXCESSIVE_PAGINATION` and yields zero items. The pagination loop (`after: <endCursor>` until `hasNextPage: false`) is mandatory.
- **Skipping the idempotency filter in Step 1** → double-runs will re-process already-promoted items and produce a misleading triage report.

## Notes

- Pairs with `/backlog-burn-down` (Todo → batch plan) and `/auto-ship` (Todo → PRs).
- All TMS-specific values are isolated to the `references/` files — to adapt for a different org or project, update only those files.
