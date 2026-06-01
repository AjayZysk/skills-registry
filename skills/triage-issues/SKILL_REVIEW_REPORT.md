# SKILL_REVIEW_REPORT.md — `triage-issues`

**Reviewer:** Claude Code (automated)
**Reviewed against:** Agent Skills Specification — https://agentskills.io/specification
**Review date:** 2026-05-29
**Skill version:** 1.0.0
**Author:** Varun U (varun@zysk.tech)

---

## Executive Summary

`triage-issues` is a well-reasoned, operationally thoughtful skill that handles GitHub Projects v2 board hygiene for TMS/zyni-ai. The step-by-step workflow is solid, the approval gate before mutations is correct, and the pagination loop and sequential-mutation sequencing show production awareness. However, the skill **fails spec compliance** on frontmatter structure, has a critical external dependency on `CLAUDE.md` (not bundled), and contains hardcoded org/project IDs that make it non-reusable outside its origin environment. The folder structure is bare (single file). These gaps must be closed before this skill can be registered as production-ready.

---

## Readiness Score: 58 / 100

| Dimension | Score | Notes |
|---|---|---|
| Instruction clarity | 85 | Step-by-step flow is clear, approval gate is explicit |
| Error handling | 55 | Partial-failure case covered; no idempotency, no rate-limit delay |
| Reusability | 25 | Org, project, field IDs, and module table are TMS-specific and hardcoded |
| Folder structure | 10 | Single file; no scripts/, references/, assets/ |
| Examples | 60 | One end-to-end example; no edge-case examples |
| Maintainability | 50 | Field IDs in mutations + in CLAUDE.md (contradicts "single source of truth") |
| Safety | 80 | 🛑 approval gate, sequential mutations, no auto-close of duplicates |
| Spec compliance | 35 | Multiple frontmatter violations; external dependencies not bundled |

---

## Compliance Score: 38 / 100

| Spec requirement | Status | Detail |
|---|---|---|
| `name` present and valid | ✅ PASS | `triage-issues` matches directory name, valid characters |
| `description` present and valid | ✅ PASS | ~165 chars, descriptive |
| Non-spec fields under `metadata:` | ❌ FAIL | `version`, `author`, `email`, `category`, `tags`, `product`, `sprint`, `tested_with`, `user-invocable` are all at the root level — spec requires non-standard fields inside `metadata:` |
| `license` field | ❌ FAIL | Missing entirely |
| `compatibility` field | ❌ FAIL | Missing — skill requires `gh` CLI, GitHub token, GraphQL API access |
| `allowed-tools` field | ❌ FAIL | Missing — skill runs `gh api graphql` Bash commands |
| Supporting directories | ❌ FAIL | No `scripts/`, `references/`, or `assets/` |
| Body < 500 lines | ✅ PASS | 357 lines — within limit |
| File references to bundled files | ❌ FAIL | References `CLAUDE.md` (external, not bundled), never references bundled files because there are none |

---

## Gap Analysis

### Critical

| ID | Gap | Impact |
|---|---|---|
| C-1 | **Non-spec frontmatter fields at root level.** `version`, `author`, `email`, `category`, `tags`, `product`, `sprint`, `tested_with`, `user-invocable` are not recognized by the spec. Validators (`skills-ref validate`) will reject the skill outright. | Fails validation; breaks registration |
| C-2 | **External `CLAUDE.md` dependency not bundled.** Step 2 and the "Red flags" section say "Field IDs and option IDs live in `CLAUDE.md`." `CLAUDE.md` is a repo-level file, not part of the skill package. The skill cannot function if deployed outside its origin repo. | Non-portable; breaks in any isolated context |
| C-3 | **Self-contradiction: field IDs are hardcoded in mutations AND claimed to be in CLAUDE.md.** The GraphQL mutations in Steps 7 already contain the literal field/option IDs (`PVT_kwDOCrP2y84BUSTb`, `PVTSSF_*`, `c2b8c846`, etc.), undermining the "single source of truth" claim. When IDs change, there are now two places to update. | Maintenance hazard; inconsistent documentation |

### High

| ID | Gap | Impact |
|---|---|---|
| H-1 | **Missing `compatibility` field.** The skill requires `gh` CLI authenticated with a GitHub token, `jq`, and GraphQL access to `github.com`. Users without this setup will get cryptic failures. | Silent failure at runtime |
| H-2 | **Missing `license` field.** Spec-recommended; absence makes distribution and reuse ambiguous. | Compliance gap |
| H-3 | **No `references/` directory.** The module heuristic table (Step 2) and Priority/Area mappings are embedded in SKILL.md body. These are stable lookup tables that should live in `references/` for progressive disclosure. | Body bloat; harder to update lookup tables independently |
| H-4 | **No `scripts/` directory.** The Jaccard duplicate-detection algorithm (Step 4) and the multi-step GraphQL mutation sequence (Step 7) are pure logic that should be scripts. Embedding them as fenced code blocks makes them harder to test and extend. | Reduces testability and reusability |
| H-5 | **TMS-specific hardcoding with no adaptation guide.** `organization(login: "zyni-ai")`, `projectV2(number: 18)`, all field/option IDs, and the module heuristic table are TMS-specific. The "Notes" section mentions this but provides no structured configuration surface. | Zero reusability outside TMS |
| H-6 | **No idempotency check.** Running the skill twice on the same Backlog will attempt to re-promote already-promoted items. The GraphQL mutations will silently succeed (setting the same value), but the triage report will be misleading. | Confusing double-run behavior |

### Medium

| ID | Gap | Impact |
|---|---|---|
| M-1 | **Missing `allowed-tools` field.** `gh api graphql` Bash calls would benefit from pre-approval; missing this requires a manual permission prompt per mutation in restrictive permission modes. | User friction in locked-down environments |
| M-2 | **No rate-limit handling between mutations.** Step 7 runs mutations sequentially (correct) but with no delay. Under high load or on large Backlogs, hitting GitHub's secondary rate limits is plausible. | Rare but unhandled failure mode |
| M-3 | **No eval / test cases.** No `evals/` directory or example fixture data for validation. Cannot benchmark skill accuracy or regression-test the module heuristics. | No quality gates |
| M-4 | **Step 4 duplicate detection has high false-positive risk.** The Jaccard threshold (0.75) and the `min ≥ 5 tokens` guard are noted as potentially noisy. There's no guidance on expected false-positive rate or how to tune the threshold. | User adjudication burden |
| M-5 | **No `assets/` directory.** No template for the triage table output or for the CLAUDE.md snippet a new user would need to add field IDs. | Onboarding friction |

### Minor

| ID | Gap | Impact |
|---|---|---|
| Mi-1 | **"When NOT to use" section references other skills by name but not by invocation syntax.** Links like `/backlog-burn-down`, `/gsd-inbox` should use consistent invocation syntax so users can act on them. | Minor UX |
| Mi-2 | **Step 3 table has a formatting inconsistency.** The header row has 5 columns but data rows have 4 (the `Has type:*?` and `Has priority:*?` columns are merged). | Misleading table |
| Mi-3 | **"Red flags" section mentions `status: stale` automation constants (60 days, 14 days) that may change.** These should live in references/ not hardcoded in the skill body. | Minor maintenance risk |
| Mi-4 | **No changelog.** Harder to track what changed between skill versions. | Traceability gap |

---

## Risks

| Risk | Likelihood | Severity |
|---|---|---|
| Running on wrong org/project due to hardcoded IDs | Medium | High — mutates the wrong board |
| CLAUDE.md missing in a fresh clone → skill fails on Step 2 | High | Critical — skill is unusable |
| Double-run promotes already-promoted items and shows confusing report | Medium | Medium |
| GitHub secondary rate limit hit on large Backlogs | Low | Medium — partial promotion, hard to recover |
| Module heuristic matches wrong module on near-miss title | Medium | Medium — bad routing in sprint planning |

---

## Improvements

### Frontmatter (Spec Compliance)
- Move all non-spec root fields (`version`, `author`, `email`, `category`, `tags`, `product`, `sprint`, `tested_with`, `user-invocable`) under `metadata:`
- Add `license: Proprietary`
- Add `compatibility:` describing gh CLI + GitHub token requirements
- Add `allowed-tools: Bash(gh:*) Read`

### Structure
- Create `references/field-ids.md` — canonical field/option IDs for project #18 (replaces CLAUDE.md dependency)
- Create `references/module-heuristics.md` — module mapping table, extracted from SKILL.md body
- Update SKILL.md to reference these files instead of embedding the tables

### Content
- Add idempotency note: filter out Backlog items already having Priority set
- Add explicit rate-limit guidance (e.g., 0.5s sleep between mutations on large Backlogs)
- Fix the Step 3 table formatting inconsistency (C-3 row)
- Add configuration surface — a "Configuration" section listing all TMS-specific values that must be changed for other orgs

---

## Action Plan

| Priority | Action | File(s) |
|---|---|---|
| P0 | Fix frontmatter spec compliance (C-1) | `SKILL.md` |
| P0 | Create `references/field-ids.md` as bundled source of truth (C-2, C-3) | new file |
| P1 | Create `references/module-heuristics.md` (H-3) | new file |
| P1 | Add `compatibility`, `license`, `allowed-tools` fields (H-1, H-2, M-1) | `SKILL.md` |
| P1 | Add idempotency check to Step 1 filter (H-6) | `SKILL.md` |
| P1 | Add Configuration section listing all TMS-specific values (H-5) | `SKILL.md` |
| P2 | Fix Step 3 table formatting (Mi-2) | `SKILL.md` |
| P2 | Add rate-limit guidance to Step 7 (M-2) | `SKILL.md` |
| P3 | Add `evals/` stub and CHANGELOG (M-3, Mi-4) | new files |

---

## Demo-Friendly Summary

> **tl;dr for stakeholders:**
>
> The `triage-issues` skill has solid operational logic — the approval gate, pagination loop, and sequential mutations are production-grade. Its two critical blockers are (1) frontmatter that fails spec validation and (2) a dependency on `CLAUDE.md` that is not bundled with the skill. The module heuristic table and field IDs are also embedded directly in the skill body rather than in structured reference files. After the P0/P1 fixes in the action plan above, this skill will be spec-compliant, self-contained, and ready for use beyond its origin repo with only a configuration swap.
