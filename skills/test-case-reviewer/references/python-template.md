# Python Script Template — gen_tc_review.py

Full script structure for the four-sheet Excel review output.

Write this file to the **current working directory** using the Write tool, then execute with `py gen_tc_review.py`.

---

## Complete Template

```python
import openpyxl, os, sys
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime
from collections import defaultdict

# ══════════════════════════════════════════════════════════════════════════════
# DATA SECTION — populate all three lists before the workbook is created.
# Counts and derived variables are auto-computed below; do not set them manually.
# ══════════════════════════════════════════════════════════════════════════════

# Set True ONLY when spec/requirement files were provided by the user.
# Default is False — Sheet 3 is omitted and spec rows in Sheet 1 show N/A.
SPEC_PROVIDED = False

# ── Evaluation table — FAILS ONLY, no pass rows ───────────────────────────────
# Tuple: (Check#, TC_ID, Criterion, CurrentValue, Finding, SuggestedFix, ResultType)
# Check#  : "B1", "B2"… for Blockers  |  "M1", "M2"… for Minors
# ResultType: exactly "Blocker" or "Minor" — never "Pass"
# Sort: all B rows first (by TC ID), then all M rows (by TC ID)
evaluations = [
    # INSERT ALL BLOCKER AND MINOR TUPLES HERE — NO PASS ROWS
    # ("B1", "TC_AUTH_001", "Expected Result", "login works correctly",
    #  "Expected result is vague — 'works correctly' is not testable.",
    #  "Replace with: 'User is redirected to /dashboard. Welcome banner displays: \"Welcome, <username>\".'",
    #  "Blocker"),
    # ("M1", "TC_AUTH_002", "Test Data", "valid credentials",
    #  "Test data uses vague descriptor — exact values required for automation.",
    #  "Replace with: Username: qa_user@example.com | Password: Test@1234",
    #  "Minor"),
]

# ── Fixed test cases ───────────────────────────────────────────────────────────
# Tuple: (TC_ID, Module, Feature, Category, Summary, PreConds, Steps, TestData, ExpResult, Severity, AutomationReadiness)
# Steps / PreConds : use \n inside string literals for multi-line cells.
# AutomationReadiness: "Automatable" | "Partially Automatable" | "Not Automatable"
# A TC failing 2 or more of the 6 conditions (Stable, Repeatable, High-value,
# Low-flaky, Clearly assertable, Maintainable) MUST be "Not Automatable".
test_cases = [
    # INSERT ALL FIXED TEST CASE TUPLES HERE
    # ("TC_AUTH_001", "Authentication", "User Login",
    #  "Functional",
    #  "Verify a registered user can log in with valid credentials.",
    #  "1. User account exists with email qa_user@example.com.\n2. User is on the Login page.",
    #  "1. Enter Email: qa_user@example.com.\n2. Enter Password: Test@1234.\n3. Click Login.",
    #  "Email: qa_user@example.com | Password: Test@1234",
    #  "User is redirected to /dashboard. Welcome banner displays: \"Welcome, qa_user\".",
    #  "High",
    #  "Automatable"),
]

# ── Spec coverage — populate only when SPEC_PROVIDED = True ───────────────────
# Tuple: (SpecID, SourceFile, RequirementText, BusinessRisk, CoverageStatus, LinkedTCIDs, GapNotes, RequiredAction)
# CoverageStatus : "Covered" | "Partially Covered" | "Not Covered"
# BusinessRisk   : "High" | "Medium" | "Low"
# RequiredAction : "No action" | "Expand TCs" | "Add TCs"
spec_coverage = [
    # INSERT ALL SPEC COVERAGE TUPLES HERE (only when SPEC_PROVIDED = True)
    # ("SR-001", "login_spec.md", "User can log in with valid email and password.",
    #  "High", "Covered", "TC_AUTH_001", "N/A", "No action"),
    # ("SR-002", "login_spec.md", "System locks account after 5 failed login attempts.",
    #  "High", "Not Covered", "—",
    #  "No TC tests account lockout after repeated failures.",
    #  "Add TCs"),
] if SPEC_PROVIDED else []

# ══════════════════════════════════════════════════════════════════════════════
# AUTO-COMPUTED VARIABLES — derived from the lists above. Do not edit manually.
# ══════════════════════════════════════════════════════════════════════════════

N             = len(test_cases)
blocker_count = sum(1 for ev in evaluations if ev[6] == "Blocker")
minor_count   = sum(1 for ev in evaluations if ev[6] == "Minor")
total_spec    = len(spec_coverage) if SPEC_PROVIDED else 0
covered_count = sum(1 for sr in spec_coverage if sr[4] == "Covered") if SPEC_PROVIDED else 0
coverage_pct  = round(covered_count / total_spec * 100, 1) if (SPEC_PROVIDED and total_spec > 0) else None

# Replace these two strings with the actual test types identified during review.
# types_covered: comma-separated types present  (e.g. "Functional, Negative, Smoke")
# types_missing: comma-separated missing types, or "None"
types_covered = ""   # replace after review
types_missing = ""   # replace after review

# Auto-derive module code from TC ID pattern (e.g. "TC_AUTH_001" → "AUTH").
# Falls back to the first word of Module Name (max 6 chars) if pattern does not match.
def _derive_module_code(tcs):
    if not tcs:
        return "REVIEW"
    parts = tcs[0][0].split("_")          # TC_ID split by underscore
    if len(parts) >= 3 and parts[0] == "TC":
        return parts[1]
    return tcs[0][1].split()[0][:6].upper()

module_code = _derive_module_code(test_cases)
timestamp   = datetime.now().strftime("%Y%m%d_%H%M%S")
out_dir     = os.path.join(os.getcwd(), "Testcases")
os.makedirs(out_dir, exist_ok=True)
filename    = os.path.join(out_dir, f"ReviewAndFixed_{module_code}_{timestamp}.xlsx")

# ══════════════════════════════════════════════════════════════════════════════
# SHARED STYLE OBJECTS
# ══════════════════════════════════════════════════════════════════════════════

hdr_font       = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
hdr_fill       = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
hdr_align      = Alignment(horizontal="center", vertical="center", wrap_text=True)
bold_font      = Font(name="Calibri", bold=True, size=10)
row_font       = Font(name="Calibri", size=10)
data_alignment = Alignment(vertical="top", wrap_text=True)
thin           = Side(style="thin")
thin_border    = Border(left=thin, right=thin, top=thin, bottom=thin)
alt_fill       = PatternFill(start_color="D6E4F0", end_color="D6E4F0", fill_type="solid")
no_fill        = PatternFill(fill_type=None)
blocker_fill   = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")
minor_fill     = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")
covered_fill   = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
appr_fill4     = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
fix_fill4      = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")
rej_fill4      = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")
bl_border      = Side(style="medium", color="C00000")
mn_border      = Side(style="medium", color="ED7D31")
cov_border     = Side(style="medium", color="70AD47")
part_border    = Side(style="medium", color="ED7D31")
nocov_border   = Side(style="medium", color="C00000")
appr_side4     = Side(style="medium", color="70AD47")
fix_side4      = Side(style="medium", color="ED7D31")
rej_side4      = Side(style="medium", color="C00000")
sev_hex        = {"Critical": "C00000", "High": "FF0000", "Medium": "ED7D31", "Low": "70AD47"}

# ══════════════════════════════════════════════════════════════════════════════
# WORKBOOK
# ══════════════════════════════════════════════════════════════════════════════

wb = openpyxl.Workbook()

# ── Sheet 1: Review Feedback ──────────────────────────────────────────────────
ws1 = wb.active
ws1.title = "Review Feedback"

summary = [
    ("Total Test Cases Reviewed",         N),
    ("Total Issues Found — Blocker",       blocker_count),
    ("Total Issues Found — Minor",         minor_count),
    ("Total Issues Found",                 blocker_count + minor_count),
    ("Test Types Covered",                 types_covered),
    ("Test Types Missing",                 types_missing),
    ("Total Spec Requirements",            total_spec if SPEC_PROVIDED else "N/A — No spec file provided"),
    ("Requirements Covered",               covered_count if SPEC_PROVIDED else "N/A"),
    ("Coverage %",                         f"{coverage_pct:.1f}%" if isinstance(coverage_pct, float) else "N/A"),
    ("Verdict",                            ""),   # filled by auto-compute block
]

for r, (label, value) in enumerate(summary, start=1):
    ws1.cell(row=r, column=1, value=label).font = bold_font
    ws1.cell(row=r, column=2, value=value)

# Coverage % cell coloring (row 9)
cov_cell = ws1.cell(row=9, column=2)
if isinstance(coverage_pct, float):
    if coverage_pct >= 80:
        cov_cell.fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
    elif coverage_pct >= 50:
        cov_cell.fill = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")
    else:
        cov_cell.fill = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")
cov_cell.font = Font(name="Calibri", bold=True, size=10)

# Evaluation table header at row 12 (blank row 11)
# Evaluation table: FAILS ONLY — no pass rows
eval_headers = ["Check #", "TC ID", "Criterion", "Current Value",
                "Finding", "Suggested Fix", "Result Type"]
for c, h in enumerate(eval_headers, start=1):
    cell = ws1.cell(row=12, column=c, value=h)
    cell.font = hdr_font; cell.fill = hdr_fill; cell.alignment = hdr_align

for r, ev in enumerate(evaluations, start=13):
    rt = ev[6]
    fill   = blocker_fill if rt == "Blocker" else minor_fill
    lbside = bl_border    if rt == "Blocker" else mn_border
    for c, val in enumerate(ev, start=1):
        cell = ws1.cell(row=r, column=c, value=val)
        cell.fill = fill
        cell.alignment = Alignment(vertical="top", wrap_text=True)
        cell.font = Font(name="Calibri", size=10)
        cell.border = Border(
            left=lbside if c == 1 else thin,
            right=thin, top=thin, bottom=thin
        )

# ── Sheet 2: Fixed Test Cases ─────────────────────────────────────────────────
ws2 = wb.create_sheet(title="Fixed Test Cases")

headers = [
    "Test Case ID", "Module Name", "Feature Name", "Test Case Category",
    "Test Case Summary", "Pre-conditions", "Test Steps",
    "Test Data (if applicable)", "Expected Result", "Severity", "Automation Readiness"
]
for col_idx, header in enumerate(headers, start=1):
    cell = ws2.cell(row=1, column=col_idx, value=header)
    cell.font = hdr_font; cell.fill = hdr_fill
    cell.alignment = hdr_align; cell.border = thin_border
ws2.row_dimensions[1].height = 30

for row_idx, tc in enumerate(test_cases, start=2):
    color = sev_hex.get(tc[9], "000000")
    fill  = alt_fill if row_idx % 2 == 0 else no_fill
    for col_idx, value in enumerate(tc, start=1):
        cell = ws2.cell(row=row_idx, column=col_idx, value=value)
        cell.font = row_font; cell.alignment = data_alignment; cell.fill = fill
        cell.border = Border(
            left   = Side(style="medium" if col_idx == 1 else "thin",
                          color=color if col_idx == 1 else "000000"),
            right  = Side(style="thin"),
            top    = Side(style="thin"),
            bottom = Side(style="thin")
        )

col_widths = [15, 25, 22, 22, 55, 45, 65, 40, 65, 12, 24]
for i, w in enumerate(col_widths, start=1):
    ws2.column_dimensions[get_column_letter(i)].width = w
ws2.freeze_panes = "A2"
ws2.auto_filter.ref = f"A1:K{max(ws2.max_row, 1)}"

# ── Sheet 3: Spec Coverage Matrix ────────────────────────────────────────────
# Generated ONLY when SPEC_PROVIDED = True.
if SPEC_PROVIDED:
    ws3 = wb.create_sheet(title="Spec Coverage Matrix")

    spec_headers = [
        "Spec ID", "Source File", "Requirement / Scenario", "Business Risk",
        "Coverage Status", "Linked TC IDs", "Gap Notes", "Required Action"
    ]
    for col_idx, header in enumerate(spec_headers, start=1):
        cell = ws3.cell(row=1, column=col_idx, value=header)
        cell.font = hdr_font; cell.fill = hdr_fill
        cell.alignment = hdr_align; cell.border = thin_border
    ws3.row_dimensions[1].height = 30

    partial_fill3 = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")
    notcov_fill3  = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")

    for row_idx, sr in enumerate(spec_coverage, start=2):
        status = sr[4]
        if status == "Covered":
            row_fill = covered_fill; lborder = cov_border
        elif status == "Partially Covered":
            row_fill = partial_fill3; lborder = part_border
        else:
            row_fill = notcov_fill3; lborder = nocov_border
        for col_idx, value in enumerate(sr, start=1):
            cell = ws3.cell(row=row_idx, column=col_idx, value=value)
            cell.font = row_font; cell.alignment = data_alignment; cell.fill = row_fill
            cell.border = Border(
                left=lborder if col_idx == 1 else thin,
                right=thin, top=thin, bottom=thin
            )

    spec_col_widths = [12, 30, 60, 15, 22, 35, 60, 18]
    for i, w in enumerate(spec_col_widths, start=1):
        ws3.column_dimensions[get_column_letter(i)].width = w
    ws3.freeze_panes = "A2"
    ws3.auto_filter.ref = f"A1:H{max(ws3.max_row, 1)}"

# ── Sheet 4: TC Review Status ─────────────────────────────────────────────────
# Always generated — one row per TC regardless of SPEC_PROVIDED.
ws4 = wb.create_sheet(title="TC Review Status")

tc_status_headers = [
    "TC ID", "Review Status", "Readiness",
    "Execution Ready", "Client Deliverable", "Production Ready",
    "Reviewer Comments", "Required Corrections", "Defects"
]
for col_idx, header in enumerate(tc_status_headers, start=1):
    cell = ws4.cell(row=1, column=col_idx, value=header)
    cell.font = hdr_font; cell.fill = hdr_fill
    cell.alignment = hdr_align; cell.border = thin_border
ws4.row_dimensions[1].height = 30

# Build per-TC issue index from evaluations list
tc_issues = defaultdict(lambda: {"blockers": [], "minors": [], "corrections": []})
for ev in evaluations:
    tc_id_ev = ev[1]; criterion_ev = ev[2]; finding_ev = ev[4]
    fix_ev = ev[5]; rt_ev = ev[6]
    if rt_ev == "Blocker":
        tc_issues[tc_id_ev]["blockers"].append(f"{criterion_ev}: {finding_ev}")
    else:
        tc_issues[tc_id_ev]["minors"].append(f"{criterion_ev}: {finding_ev}")
    tc_issues[tc_id_ev]["corrections"].append(f"{criterion_ev}: {fix_ev}")

# Criteria that trigger quality gate failures
EXEC_CRITERIA   = {"Test Steps", "Pre-conditions", "Test Data"}
CLIENT_CRITERIA = {"Expected Result", "Severity", "Test Case Summary"}

ar_map = {"Automatable": "Automation-ready", "Not Automatable": "Manual-only",
          "Partially Automatable": "Partially Automatable"}

for row_idx4, tc4 in enumerate(test_cases, start=2):
    tc_id4  = tc4[0]
    ar_val4 = tc4[10]
    issues4 = tc_issues[tc_id4]
    has_b4  = len(issues4["blockers"]) > 0
    has_m4  = len(issues4["minors"]) > 0

    # Review Status
    review_status4 = "Rejected" if has_b4 else ("Needs Fix" if has_m4 else "Approved")

    # Readiness — 6-condition override: if TC is Automatable but has a Blocker on
    # "Automation Readiness", it failed 2+ conditions → force Manual-only.
    ar_blocker4 = any("Automation Readiness" in b for b in issues4["blockers"])
    readiness4  = "Manual-only" if (ar_val4 == "Automatable" and ar_blocker4) \
                  else ar_map.get(ar_val4, "Partially Automatable")

    # Quality gates
    all4        = issues4["blockers"] + issues4["minors"]
    exec_fail4  = any(any(c in i for c in EXEC_CRITERIA)   for i in all4)
    client_fail4 = has_b4 or any(any(c in i for c in CLIENT_CRITERIA) for i in all4)
    exec_ready4  = "No" if exec_fail4 else "Yes"
    client4      = "No" if client_fail4 else "Yes"
    prod4        = "Yes" if (exec_ready4 == "Yes" and client4 == "Yes" and not has_b4) else "No"

    # Text fields
    comments4    = "; ".join(all4) if all4 else "No issues found"
    corrections4 = "; ".join(issues4["corrections"]) if issues4["corrections"] else "None"
    defects4     = "; ".join(issues4["blockers"]) if has_b4 else "None"

    row4 = (tc_id4, review_status4, readiness4, exec_ready4, client4, prod4,
            comments4, corrections4, defects4)

    if review_status4 == "Rejected":
        fill4 = rej_fill4; lbside4 = rej_side4
    elif review_status4 == "Needs Fix":
        fill4 = fix_fill4; lbside4 = fix_side4
    else:
        fill4 = appr_fill4; lbside4 = appr_side4

    for col_idx4, val4 in enumerate(row4, start=1):
        cell4 = ws4.cell(row=row_idx4, column=col_idx4, value=val4)
        cell4.font = row_font; cell4.alignment = data_alignment; cell4.fill = fill4
        cell4.border = Border(
            left=lbside4 if col_idx4 == 1 else thin,
            right=thin, top=thin, bottom=thin
        )

tc4_col_widths = [15, 18, 22, 18, 20, 20, 60, 60, 55]
for i4, w4 in enumerate(tc4_col_widths, start=1):
    ws4.column_dimensions[get_column_letter(i4)].width = w4
ws4.freeze_panes = "A2"
ws4.auto_filter.ref = f"A1:I{max(ws4.max_row, 1)}"

# ── Auto-compute Overall Verdict ──────────────────────────────────────────────
# Suite-level verdict — distinct from per-TC Review Status.
_CRITICAL_TYPES = {"Functional", "Negative", "E2E (End-to-End)"}
_tc_with_b      = len(set(ev[1] for ev in evaluations if ev[6] == "Blocker"))
_b_ratio        = _tc_with_b / N if N > 0 else 0
_miss_crit      = [t for t in _CRITICAL_TYPES if t in types_missing]
_spec_ok        = coverage_pct is None or coverage_pct >= 80

if N == 0:
    verdict_value = "No test cases found in input file."
elif blocker_count == 0 and not _miss_crit and _spec_ok:
    verdict_value = "Approved"
elif _b_ratio < 0.20 and not _miss_crit and (coverage_pct is None or coverage_pct >= 50):
    verdict_value = "Approved with changes"
else:
    verdict_value = "Needs rework"

_vc = ws1.cell(row=10, column=2)
_vc.value = verdict_value
if "Needs rework" in verdict_value or "No test cases" in verdict_value:
    _vc.fill = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")
elif "Approved with changes" in verdict_value:
    _vc.fill = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")
else:
    _vc.fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
_vc.font = Font(name="Calibri", bold=True, size=10)

# ── Save ──────────────────────────────────────────────────────────────────────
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

---

## Variable Reference

| Variable | Type | Source | Description |
|---|---|---|---|
| `SPEC_PROVIDED` | bool | **Manual** | `True` if spec files were provided; `False` (default) otherwise — controls Sheet 3 generation |
| `evaluations` | list | **Manual** | All Blocker and Minor failure tuples — no pass rows |
| `test_cases` | list | **Manual** | All fixed test case tuples (11 positions each) |
| `spec_coverage` | list | **Manual** | All spec requirement tuples (only when `SPEC_PROVIDED = True`) |
| `N` | int | **Auto** | `len(test_cases)` |
| `blocker_count` | int | **Auto** | Count of Blocker rows in `evaluations` |
| `minor_count` | int | **Auto** | Count of Minor rows in `evaluations` |
| `total_spec` | int | **Auto** | `len(spec_coverage)` when provided, else `0` |
| `covered_count` | int | **Auto** | Count of `"Covered"` entries in `spec_coverage` |
| `coverage_pct` | float or None | **Auto** | `covered_count / total_spec × 100` or `None` |
| `module_code` | str | **Auto** | Derived from TC ID pattern or Module Name |
| `types_covered` | str | **Manual** | Comma-separated test types present after review |
| `types_missing` | str | **Manual** | Comma-separated missing types, or `"None"` |

**Manual** = populate in the DATA SECTION before running.
**Auto** = computed automatically from the data — do not set manually.

---

## Automation Readiness Override Logic

| Step | What happens |
|---|---|
| 1 — Review (Step 12) | Evaluate each TC against all 6 conditions: Stable, Repeatable, High-value, Low-flaky, Clearly assertable, Maintainable. |
| 2 — Flag Blocker | If TC is marked `Automatable` and fails 2+ conditions, add a Blocker row to `evaluations` with `Criterion = "Automation Readiness"`. |
| 3 — Fix in Sheet 2 | In the `test_cases` tuple, correct `AutomationReadiness` to `"Not Automatable"` for that TC. |
| 4 — Override in Sheet 4 | `ar_blocker4` detects the Blocker. If `ar_val4 == "Automatable"` and `ar_blocker4 is True`, `readiness4` is forced to `"Manual-only"`. |
| 5 — Gates cascade | The Blocker sets: `Client Deliverable = No`, `Production Ready = No`, `Review Status = Rejected`. |

---

## Tuple Formats

**`evaluations` tuple** (7 positions):
```
(Check#, TC_ID, Criterion, CurrentValue, Finding, SuggestedFix, ResultType)
```
- `Check#`: `"B1"`, `"B2"`, … for Blockers; `"M1"`, `"M2"`, … for Minors
- `ResultType`: exactly `"Blocker"` or `"Minor"` — never `"Pass"`

**`test_cases` tuple** (11 positions):
```
(TC_ID, Module, Feature, Category, Summary, PreConds, Steps, TestData, ExpResult, Severity, AutomationReadiness)
```
- Use `\n` inside string literals for multi-line Pre-conditions and Test Steps
- `AutomationReadiness`: `"Automatable"` | `"Partially Automatable"` | `"Not Automatable"`

**`spec_coverage` tuple** (8 positions):
```
(SpecID, SourceFile, RequirementText, BusinessRisk, CoverageStatus, LinkedTCIDs, GapNotes, RequiredAction)
```
- `CoverageStatus`: `"Covered"` | `"Partially Covered"` | `"Not Covered"`
- `BusinessRisk`: `"High"` | `"Medium"` | `"Low"`
- `RequiredAction`: `"No action"` | `"Expand TCs"` | `"Add TCs"`

---

## Execution

Write the script to the current working directory, then run:

```
py gen_tc_review.py
```

After execution, output exactly one line:

```
Excel file saved: ReviewAndFixed_<ModuleCode>_<YYYYMMDD_HHMMSS>.xlsx
```
