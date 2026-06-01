# Field IDs — GitHub Projects v2, Project #18 (TMS / zyni-ai)

> **Source of truth for all board mutations.** Do not duplicate these values in SKILL.md or CLAUDE.md.
> All IDs are specific to `organization: zyni-ai`, `projectV2: 18`.
> To adapt for a different org/project, run the discovery queries below.

---

## Project

| Key | Value |
|---|---|
| Organization login | `zyni-ai` |
| Project number | `18` |
| Project node ID | `PVT_kwDOCrP2y84BUSTb` |

---

## Status field

| Field | Field ID |
|---|---|
| Status | `PVTSSF_lADOCrP2y84BUSTbzhBbik0` |

| Option | Option ID |
|---|---|
| Backlog | *(source — filter to this value in Step 1)* |
| Todo | `c2b8c846` |

---

## Priority field

| Field | Field ID |
|---|---|
| Priority | `PVTSSF_lADOCrP2y84BUSTbzhBbiuk` |

| Label | Board option | Option ID |
|---|---|---|
| `priority: critical` | P0 (Critical) | `550bedbb` |
| `priority: high` | P1 (High) | `b2eca0ce` |
| `priority: medium` | P2 (Medium) | `f05645b9` |
| `priority: low` | P3 (Low) | `d2302afe` |

---

## Area field

| Field | Field ID |
|---|---|
| Area | `PVTSSF_lADOCrP2y84BUSTbzhBbiuo` |

> Area option IDs: derive from the `area:*` label value. Refer to CLAUDE.md "Area" table for the label → option ID mapping, or run the discovery query below to enumerate current options.

---

## Module field

| Field | Field ID |
|---|---|
| Module | `PVTSSF_lADOCrP2y84BUSTbzhBcsv0` |

> Module option IDs: derive from the heuristic match in [`module-heuristics.md`](module-heuristics.md). Run the discovery query below to enumerate current options and verify IDs are still valid.

---

## Discovery queries (run to verify or adapt for a new project)

### List all fields and their option IDs

```bash
gh api graphql -f query='
query {
  organization(login: "zyni-ai") {
    projectV2(number: 18) {
      fields(first: 30) {
        nodes {
          ... on ProjectV2SingleSelectField {
            id
            name
            options { id name }
          }
          ... on ProjectV2Field {
            id
            name
          }
        }
      }
    }
  }
}'
```

### Fetch the project node ID

```bash
gh api graphql -f query='
query {
  organization(login: "zyni-ai") {
    projectV2(number: 18) {
      id
    }
  }
}'
```

---

## Adapting to a different org / project

1. Replace `zyni-ai` with your organization login.
2. Replace `18` with your project number.
3. Run the discovery queries above to get fresh field and option IDs.
4. Update this file. Do not update SKILL.md directly — keep IDs here only.
5. Update [`module-heuristics.md`](module-heuristics.md) with your module taxonomy.
