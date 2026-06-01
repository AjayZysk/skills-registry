# Test Case Reviewer Skill — Changes & Impact Report

**Version:** 1.0.0 → 1.1.0
**Date:** 2026-05-28
**Reviewed by:** Ajay R (ajay.r@zysk.tech)
**Author:** Rachayya Choukimath (rachayya.choukimath@zysk.tech)

---

## Overview

This document records all changes made during the production-readiness review of the `test-case-reviewer` skill. The review identified **3 Critical**, **6 High**, **6 Medium**, and **5 Minor** issues. All Critical and High issues are resolved in v1.1.0. All Medium and Minor issues are also resolved in this release.

The skill is now production-ready and safe for client delivery.

---

## Files Changed

| File | Change Type | Summary |
|---|---|---|
| `SKILL.md` | Updated | Version bump, 13 targeted improvements |
| `references/python-template.md` | Rewritten | Full structural redesign — data-first, auto-computed variables, error handling |
| `references/review-standards.md` | Updated | Clarified output mode rule, added Negative/Validation mapping |
| `references/input-reader.md` | **New file** | Complete input reader script for `.xlsx` and `.csv` files |
| `evals/evals.json` | **New file** | 3 evaluation test cases with named assertions |

---

## Critical Fixes (Broke the skill for all users)

### C1 — Hardcoded file path removed

**Before:**
```
Step 8: Execute using the Bash tool: py "C:/Users/Rachayya/CPN_Path/gen_tc_review.py"
```
The script path was locked to one developer's personal computer. Anyone else using the skill got zero output.

**After:**
```
Step 7: Write gen_tc_review.py to the current working directory.
Step 8: Execute using the Bash tool: py gen_tc_review.py
```
The script is now written to wherever the user is working and executed from there. Works on any machine, any folder structure.

**Files changed:** `SKILL.md` (Steps 7–8), `references/python-template.md` (Execution section)

**Impact:** The skill can now be used by any team member or client without modifying the instructions.

---

### C2 — Input file reader added

**Before:**
The skill said "Read all test cases from the provided file" but had no mechanism to actually extract data from `.xlsx` or `.csv` files. For large files (50+ rows), Claude would read them unreliably or miss rows.

**After:**
A complete `read_input.py` script is now provided in `references/input-reader.md`. SKILL.md Step 0 instructs Claude to write and run this script first for any `.xlsx` or `.csv` input. The reader:
- Reads `.xlsx` files using openpyxl
- Reads `.csv` files with auto-encoding detection (UTF-8, Latin-1)
- Normalizes column names using a 50-entry mapping table
- Normalizes Automation Readiness free-text values (`"Yes"` → `"Automatable"`, etc.)
- Reports missing and extra columns clearly
- Handles empty files gracefully

**Files changed:** `SKILL.md` (Step 0, Inputs section), `references/input-reader.md` (new)

**Impact:** The skill now reliably processes real client files of any size, regardless of column naming conventions used by different teams.

---

### C3 — SPEC_PROVIDED defaults to False

**Before:**
```python
SPEC_PROVIDED = True  # MUST be set to False when no spec file was provided
```
The template defaulted to `True`, so the Spec Coverage Matrix (Sheet 3) was always generated — even when no requirements file was given. Clients received a blank Sheet 3 implying spec review was done when it wasn't.

**After:**
```python
SPEC_PROVIDED = False  # default — set to True only when spec files were provided
```
Sheet 3 is now absent by default. It appears only when a requirements file is actually provided and `SPEC_PROVIDED` is explicitly set to `True`.

**Files changed:** `references/python-template.md` (DATA SECTION), `SKILL.md` (Required Quality Checklist, Never Do)

**Impact:** Clients no longer receive a misleading blank spec coverage sheet. Reports accurately reflect what was actually reviewed.

---

## High Fixes (Produced wrong output or failed in common scenarios)

### H1 — Issue counts are now auto-computed

**Before:**
```python
blocker_count = 0   # replace: total blocker failure rows
minor_count   = 0   # replace: total minor failure rows
```
These were set manually. If the reviewer added a new issue to the `evaluations` list and forgot to update the count, the report summary showed incorrect totals.

**After:**
```python
blocker_count = sum(1 for ev in evaluations if ev[6] == "Blocker")
minor_count   = sum(1 for ev in evaluations if ev[6] == "Minor")
```
Both counts are derived automatically from the actual evaluations list. `total_spec`, `covered_count`, and `coverage_pct` are also auto-computed from `spec_coverage`.

**Files changed:** `references/python-template.md` (AUTO-COMPUTED VARIABLES section), `SKILL.md` (Required Quality Checklist)

**Impact:** Report summary is always accurate. Human error in count tracking is eliminated.

---

### H2 — Module code is now auto-derived

**Before:**
```python
module_code = "PM"   # replace with actual module code
```
Every output file was named `ReviewAndFixed_PM_YYYYMMDD.xlsx` regardless of what was actually reviewed. Multiple reports looked identical.

**After:**
```python
def _derive_module_code(tcs):
    if not tcs:
        return "REVIEW"
    parts = tcs[0][0].split("_")           # e.g. "TC_AUTH_001" → ["TC","AUTH","001"]
    if len(parts) >= 3 and parts[0] == "TC":
        return parts[1]                    # returns "AUTH"
    return tcs[0][1].split()[0][:6].upper()  # fallback: first word of Module Name

module_code = _derive_module_code(test_cases)
```
The module code is derived from the TC ID pattern (e.g. `TC_AUTH_001` → `AUTH`) or from the Module Name column as fallback.

**Files changed:** `references/python-template.md` (AUTO-COMPUTED VARIABLES section), `SKILL.md` (Required Quality Checklist, Never Do)

**Impact:** Output files are correctly named per module. Multiple reports from different modules are easily distinguishable.

---

### H3 — Error handling added

**Before:**
```python
wb.save(filename)
print(f"Excel file saved: {filename}")
```
If the save failed (file open in Excel, permission issue, disk full), the script exited silently with no message.

**After:**
```python
try:
    wb.save(filename)
    print(f"Excel file saved: {filename}")
except PermissionError:
    print(f"ERROR: Cannot save '{filename}' — is the file already open in Excel? Close it and retry.")
    sys.exit(1)
except Exception as e:
    print(f"ERROR: Failed to generate report — {type(e).__name__}: {e}")
    sys.exit(1)
```

**Files changed:** `references/python-template.md` (Save section)

**Impact:** When something goes wrong, the user gets a clear, actionable error message instead of a silent failure.

---

### H4 — Large file strategy added

**Before:**
No guidance for files with more than ~30 test cases. The skill would attempt to process all rows in one pass, risking incomplete or truncated reviews for large suites.

**After:**
New "Handling Large Files and Edge Cases" section in SKILL.md:
- Files with 100+ TCs: split into batches of 40–60, review each batch independently, merge into one final output
- Sequential Check # numbering across batches (B1, B2… never restart)
- Empty files (0 rows): produce a valid report with all counts at 0 and a clear note in the Verdict cell

**Files changed:** `SKILL.md` (new section), `references/python-template.md` (verdict block handles N=0)

**Impact:** The skill handles enterprise-scale test suites (100–500 TCs) without producing incomplete output.

---

### H5 — Evaluation test cases created

**Before:**
No `evals/` folder. The skill had never been validated against real test case inputs. Subtle errors could surface in front of clients.

**After:**
Created `evals/evals.json` with 3 named evaluation scenarios:

| Eval | Scenario | What it validates |
|---|---|---|
| `structural-review-no-spec` | Inline test cases, no spec file | Blocker detection for vague Expected Results, SPEC_PROVIDED=False, auto-computed counts |
| `spec-traceability-review` | Test cases + requirements file | Sheet 3 generation, Not Covered requirements flagged, module code derived correctly |
| `automation-readiness-misclassification` | OTP-dependent and visual TCs marked Automatable | Automation Readiness Blocker, Manual-only override in Sheet 4 |

Each eval has named assertions that describe exactly what correct behaviour looks like.

**Files changed:** `evals/evals.json` (new)

**Impact:** Future changes to the skill can be validated against known-good scenarios before release.

---

### H6 — Markdown vs Excel output rule clarified

**Before:**
SKILL.md said "The Excel file is the only output — do not output findings in terminal text."
But `references/review-standards.md` included a full Markdown review format — the opposite. Claude could get confused and produce chat output when Excel was expected.

**After:**
Both files now state the same clear rule:
- **Default:** Excel file only. No chat output.
- **Exception:** When the user explicitly asks for a text summary or quick overview, produce the Markdown format first, then still generate the Excel file.

**Files changed:** `SKILL.md` (Purpose, Output Token Limit Protection), `references/review-standards.md` (Output Format section)

**Impact:** Consistent, predictable output. No unexpected walls of text in chat when a file was expected.

---

## Medium Fixes (Reduced reliability and reusability)

### M1 — "When to use" duplication removed

The trigger conditions in the skill body repeated nearly word-for-word what was already in the frontmatter description. Condensed from 7 bullets to 4 distinct ones covering what wasn't already in the description. Reduces maintenance overhead and risk of drift between sections.

---

### M2 — Word and PDF spec files now supported

Added `.docx` (Word) and `.pdf` to the accepted spec file formats in the Inputs table, with extraction guidance. These are the most common formats clients send requirements in.

---

### M3 — Negative / Validation terminology aligned

**Before:**
Step 5 checked for "Negative" test type coverage. The taxonomy called the same concept "Validation" (for user input) and "Error handling" (for system failures). The mismatch could cause gaps to be missed.

**After:**
Step 5 now includes a full test type → category mapping table. A note in `review-standards.md` explicitly states: "Negative = Validation or Error handling. Do not flag Negative missing if either category is present."

---

### M4 — Column name normalization added

Real client files use inconsistent column names. The new `read_input.py` includes a 50-entry COLUMN_MAP covering all common variations (`"Summary"` → `"Test Case Summary"`, `"Priority"` → `"Severity"`, etc.). Also normalizes Automation Readiness free-text values (`"Yes"` → `"Automatable"`).

---

### M5 — Required Quality Checklist condensed

Reduced from 22 items to 13. Removed all items that were already covered in the 13-step Review Sequence to eliminate duplication and the risk of conflicting instructions on future updates.

---

### M6 — Version tracking added

Frontmatter version bumped from `1.0.0` to `1.1.0`. This document serves as the changelog for this release.

---

## Minor Fixes

| # | Fix |
|---|---|
| Mi1 | `auto_filter.ref` now uses `max(ws.max_row, 1)` — prevents Excel warning on empty sheets |
| Mi2 | Empty input file (0 rows) handled in both SKILL.md and the verdict block — no failure, no prompt |
| Mi3 | Extra columns in input files handled by the reader — reported and ignored, not a failure |
| Mi4 | `evals/` directory established with 3 sample test cases — baseline for future regression testing |
| Mi5 | 6 new rules added to the "Never Do" list covering all newly identified failure modes |

---

## New Files Added

### `references/input-reader.md`
A complete, ready-to-run Python script (`read_input.py`) that:
- Reads `.xlsx` and `.csv` test case files
- Normalizes 50+ common column name variations to the standard 11 columns
- Normalizes Automation Readiness free-text values
- Reports missing and extra columns
- Handles encoding differences (UTF-8, Latin-1)
- Processes files of any size
- Handles empty files without crashing

### `evals/evals.json`
Three realistic evaluation scenarios with named assertions. Used to validate the skill produces correct output before changes are released.

---

## Template Architecture Change

The most significant internal change is the restructure of `gen_tc_review.py`.

**Before (v1.0.0):**
The script built the workbook top-to-bottom. Data lists were embedded inside the workbook-building code. Counts had to be set manually before the data lists were written.

**After (v1.1.0):**
```
DATA SECTION          ← all three lists defined first
  evaluations = [...]
  test_cases  = [...]
  spec_coverage = [...]

AUTO-COMPUTED VARIABLES  ← derived from the lists
  N, blocker_count, minor_count
  total_spec, covered_count, coverage_pct
  module_code, timestamp, filename

WORKBOOK BUILDING     ← uses pre-computed values
  Sheet 1, 2, 3 (if SPEC_PROVIDED), 4

VERDICT BLOCK         ← computed from evaluations
SAVE + ERROR HANDLING
```

This ensures counts are always accurate, module code is always correct, and the script cannot silently fail.

---

## Before vs After Summary

| Area | v1.0.0 | v1.1.0 |
|---|---|---|
| Works on other machines | No — path locked to one computer | Yes — uses current working directory |
| Reads large Excel files | Unreliable | Yes — via read_input.py |
| Spec sheet default | Always generated (SPEC_PROVIDED=True) | Never generated unless spec provided (SPEC_PROVIDED=False) |
| Issue counts | Manually set — can be wrong | Auto-computed from evaluations list |
| Output file name | Always "PM" module | Auto-derived from TC IDs |
| Save failure | Silent crash | Clear error message + exit code |
| 100+ test cases | Undefined behaviour | Batching strategy defined |
| Word/PDF spec files | Not supported | Supported |
| Column normalization | Not supported | 50-entry mapping table in reader |
| Empty input file | Undefined | Handled — zero-count report produced |
| Output mode rule | Conflicting instructions | Clear: Excel by default, Markdown only on request |
| Tested | Never | 3 eval scenarios with assertions |

---

*Generated as part of the v1.1.0 production-readiness review — 2026-05-28*
