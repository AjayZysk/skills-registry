# Input File Reader — read_input.py

Script to read `.xlsx` and `.csv` test case files, normalize column names to the standard 11-column format, and output structured data for the review skill.

Write this script to the current working directory and execute it **before starting the review** whenever the input is `.xlsx` or `.csv`. Skip for inline tables.

---

## Usage

```
py read_input.py "<path_to_test_case_file>"
```

**Example:**
```
py read_input.py "C:/Users/Ajay/Projects/TestCases_Auth_v2.xlsx"
```

The script prints a structured summary to stdout. Claude uses this output to populate the `evaluations`, `test_cases`, and `spec_coverage` lists in `gen_tc_review.py`.

---

## Script — read_input.py

```python
"""
read_input.py — Test Case Input File Reader
Usage: py read_input.py "<path_to_test_case_file>"
Reads .xlsx or .csv files, normalizes column names, and prints structured output.
"""

import sys
import os
import csv

# Column name normalization map — maps common variations to the standard 11-column names.
# Add new mappings here if a client file uses unusual column names.
COLUMN_MAP = {
    # Test Case ID
    "test case id": "Test Case ID",
    "tc id": "Test Case ID",
    "tc_id": "Test Case ID",
    "test id": "Test Case ID",
    "id": "Test Case ID",
    "case id": "Test Case ID",
    # Module Name
    "module name": "Module Name",
    "module": "Module Name",
    "product area": "Module Name",
    "domain": "Module Name",
    # Feature Name
    "feature name": "Feature Name",
    "feature": "Feature Name",
    "story": "Feature Name",
    "user story": "Feature Name",
    "flow": "Feature Name",
    "workstream": "Feature Name",
    # Test Case Category
    "test case category": "Test Case Category",
    "category": "Test Case Category",
    "type": "Test Case Category",
    "test type": "Test Case Category",
    "tc type": "Test Case Category",
    # Test Case Summary
    "test case summary": "Test Case Summary",
    "summary": "Test Case Summary",
    "title": "Test Case Summary",
    "test name": "Test Case Summary",
    "description": "Test Case Summary",
    "test case description": "Test Case Summary",
    "test case name": "Test Case Summary",
    # Pre-conditions
    "pre-conditions": "Pre-conditions",
    "preconditions": "Pre-conditions",
    "pre conditions": "Pre-conditions",
    "precondition": "Pre-conditions",
    "prerequisites": "Pre-conditions",
    "setup": "Pre-conditions",
    "test setup": "Pre-conditions",
    # Test Steps
    "test steps": "Test Steps",
    "steps": "Test Steps",
    "test procedure": "Test Steps",
    "procedure": "Test Steps",
    "steps to execute": "Test Steps",
    "steps to reproduce": "Test Steps",
    "actions": "Test Steps",
    # Test Data
    "test data (if applicable)": "Test Data (if applicable)",
    "test data": "Test Data (if applicable)",
    "data": "Test Data (if applicable)",
    "input data": "Test Data (if applicable)",
    "test inputs": "Test Data (if applicable)",
    # Expected Result
    "expected result": "Expected Result",
    "expected results": "Expected Result",
    "expected outcome": "Expected Result",
    "expected output": "Expected Result",
    "expected behavior": "Expected Result",
    "expected behaviour": "Expected Result",
    "pass criteria": "Expected Result",
    # Severity
    "severity": "Severity",
    "priority": "Severity",
    "risk": "Severity",
    "impact": "Severity",
    # Automation Readiness
    "automation readiness": "Automation Readiness",
    "automation": "Automation Readiness",
    "automated": "Automation Readiness",
    "automation status": "Automation Readiness",
    "can be automated": "Automation Readiness",
    "automatable": "Automation Readiness",
}

REQUIRED_COLUMNS = [
    "Test Case ID", "Module Name", "Feature Name", "Test Case Category",
    "Test Case Summary", "Pre-conditions", "Test Steps",
    "Test Data (if applicable)", "Expected Result", "Severity",
    "Automation Readiness"
]


def normalize_col(name):
    """Map a raw header name to the standard column name, or return as-is."""
    return COLUMN_MAP.get(str(name).strip().lower(), str(name).strip())


def read_xlsx(path):
    try:
        import openpyxl
    except ImportError:
        print("ERROR: openpyxl is required to read .xlsx files. It is pre-installed.")
        sys.exit(1)
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    if not rows:
        return [], []
    headers = [normalize_col(h if h is not None else "") for h in rows[0]]
    data = []
    for row in rows[1:]:
        if any(cell is not None and str(cell).strip() for cell in row):
            data.append([str(cell).strip() if cell is not None else "" for cell in row])
    return headers, data


def read_csv(path):
    encodings = ["utf-8-sig", "utf-8", "latin-1"]
    for enc in encodings:
        try:
            with open(path, newline="", encoding=enc) as f:
                reader = csv.reader(f)
                rows = list(reader)
            headers = [normalize_col(h) for h in rows[0]] if rows else []
            data = [row for row in rows[1:] if any(c.strip() for c in row)] if len(rows) > 1 else []
            return headers, data
        except UnicodeDecodeError:
            continue
    print(f"ERROR: Could not decode '{path}'. Try saving it as UTF-8.")
    sys.exit(1)


def validate_columns(headers):
    found = set(headers)
    missing = [c for c in REQUIRED_COLUMNS if c not in found]
    extra = [h for h in headers if h not in REQUIRED_COLUMNS]
    return missing, extra


def normalize_automation_value(val):
    """Normalize free-text Automation Readiness values to controlled vocabulary."""
    v = str(val).strip().lower()
    if v in ("yes", "true", "1", "automatable", "automated", "automation-ready"):
        return "Automatable"
    if v in ("no", "false", "0", "not automatable", "manual", "manual-only", "not automated"):
        return "Not Automatable"
    if v in ("partial", "partially automatable", "partially automated", "partial automation"):
        return "Partially Automatable"
    return val  # return as-is if unrecognized — will be flagged during review


def main():
    if len(sys.argv) < 2:
        print("Usage: py read_input.py \"<path_to_test_case_file>\"")
        sys.exit(1)

    path = sys.argv[1]
    if not os.path.exists(path):
        print(f"ERROR: File not found — {path}")
        sys.exit(1)

    ext = os.path.splitext(path)[1].lower()
    if ext == ".xlsx":
        headers, data = read_xlsx(path)
    elif ext == ".csv":
        headers, data = read_csv(path)
    else:
        print(f"ERROR: Unsupported format '{ext}'. Accepted: .xlsx, .csv")
        sys.exit(1)

    if not headers:
        print("ERROR: File is empty or has no header row.")
        sys.exit(1)

    missing_cols, extra_cols = validate_columns(headers)

    print("=" * 60)
    print("INPUT FILE SUMMARY")
    print("=" * 60)
    print(f"File      : {os.path.basename(path)}")
    print(f"Total TCs : {len(data)}")
    print(f"Columns   : {', '.join(headers)}")
    if missing_cols:
        print(f"MISSING   : {', '.join(missing_cols)} — will use N/A")
    if extra_cols:
        print(f"EXTRA     : {', '.join(extra_cols)} — will be ignored")
    print("=" * 60)

    if len(data) == 0:
        print("WARNING: No data rows found. File has a header but no test cases.")
        return

    print(f"\nTEST CASES ({len(data)} total)\n")
    for i, row in enumerate(data):
        row_dict = dict(zip(headers, row + [""] * max(0, len(REQUIRED_COLUMNS) - len(row))))
        print(f"--- TC #{i + 1} ---")
        for col in REQUIRED_COLUMNS:
            raw = row_dict.get(col, "N/A") or "N/A"
            # Normalize Automation Readiness values on the fly
            if col == "Automation Readiness":
                raw = normalize_automation_value(raw)
            print(f"  {col}: {raw}")
        print()


if __name__ == "__main__":
    main()
```

---

## Column Normalization Map (summary)

| Raw column name (any case) | Maps to |
|---|---|
| Summary, Title, Test Name, Description | Test Case Summary |
| Priority, Risk, Impact | Severity |
| Steps, Test Procedure, Actions | Test Steps |
| Preconditions, Prerequisites, Setup | Pre-conditions |
| Test Data, Input Data, Data | Test Data (if applicable) |
| Expected Results, Expected Outcome, Pass Criteria | Expected Result |
| Automation, Automated, Can Be Automated | Automation Readiness |
| Module, Domain, Product Area | Module Name |
| Feature, Story, Flow | Feature Name |
| ID, TC ID, Test ID | Test Case ID |
| Type, Test Type | Test Case Category |

Any column not in the map is treated as an **extra column** and ignored. Its name is reported in the summary output.

---

## Automation Readiness Value Normalization

The reader normalizes free-text automation values to the three controlled vocabulary values:

| Input value | Normalized to |
|---|---|
| Yes, true, 1, Automated, Automation-ready | `Automatable` |
| No, false, 0, Manual, Not Automated, Manual-only | `Not Automatable` |
| Partial, Partially Automated, Partial Automation | `Partially Automatable` |
| Any other value | Kept as-is (flagged during review) |

---

## Handling Missing Columns

When a required column is missing from the input file:
- The reader reports it in the `MISSING` line of the summary.
- Each affected TC has `N/A` for that column.
- During review: flag missing Module Name or Feature Name as Blocker (criterion not met). Flag missing Test Data as Minor. Flag missing Pre-conditions as Minor.

---

## Large File Handling

The reader processes all rows in one pass regardless of file size. For files with 100+ test cases, Claude should process the reader output in batches of 40–60 TCs as described in SKILL.md.
