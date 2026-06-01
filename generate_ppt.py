"""
Generate Skills Production Readiness Review presentation.
Run: python generate_ppt.py
Output: Skills_Production_Readiness_Review.pptx
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import copy

# ── Colour palette ─────────────────────────────────────────────────────────────
NAVY       = RGBColor(0x0D, 0x1B, 0x2A)   # dark navy  – slide backgrounds
BLUE       = RGBColor(0x1B, 0x4F, 0x72)   # mid blue   – section headers
ACCENT     = RGBColor(0x27, 0xAE, 0x60)   # green      – "after" / positive
RED        = RGBColor(0xC0, 0x39, 0x2B)   # red        – critical / before
ORANGE     = RGBColor(0xE6, 0x7E, 0x22)   # orange     – high
YELLOW     = RGBColor(0xF1, 0xC4, 0x0F)   # yellow     – medium
LIGHT_BLUE = RGBColor(0x29, 0x80, 0xB9)   # light blue – minor / info
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY = RGBColor(0xEC, 0xF0, 0xF1)
DARK_GRAY  = RGBColor(0x2C, 0x3E, 0x50)

# ── Helpers ─────────────────────────────────────────────────────────────────────

def add_slide(prs, layout_idx=6):
    layout = prs.slide_layouts[layout_idx]
    return prs.slides.add_slide(layout)


def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_textbox(slide, text, left, top, width, height,
                font_size=18, bold=False, color=WHITE,
                align=PP_ALIGN.LEFT, wrap=True):
    txBox = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return txBox


def add_rect(slide, left, top, width, height, fill_color, line_color=None):
    shape = slide.shapes.add_shape(
        1,  # MSO_SHAPE_TYPE.RECTANGLE
        Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color:
        shape.line.color.rgb = line_color
    else:
        shape.line.fill.background()
    return shape


def add_paragraph(tf, text, font_size=14, bold=False, color=WHITE,
                  align=PP_ALIGN.LEFT, space_before=0):
    p = tf.add_paragraph()
    p.alignment = align
    p.space_before = Pt(space_before)
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return p


def add_multiline_box(slide, lines, left, top, width, height,
                      font_size=13, color=WHITE, bg_color=None,
                      title=None, title_color=ACCENT):
    if bg_color:
        add_rect(slide, left, top, width, height, bg_color)
    txBox = slide.shapes.add_textbox(
        Inches(left + 0.1), Inches(top + 0.1),
        Inches(width - 0.2), Inches(height - 0.2))
    tf = txBox.text_frame
    tf.word_wrap = True
    first = True
    if title:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = PP_ALIGN.LEFT
        run = p.add_run()
        run.text = title
        run.font.size = Pt(font_size + 1)
        run.font.bold = True
        run.font.color.rgb = title_color
    for line in lines:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = PP_ALIGN.LEFT
        run = p.add_run()
        run.text = line
        run.font.size = Pt(font_size)
        run.font.bold = False
        run.font.color.rgb = color


def add_table(slide, headers, rows, left, top, width, height,
              header_bg=BLUE, row_bg=DARK_GRAY, alt_row_bg=NAVY,
              font_size=11):
    cols = len(headers)
    row_count = len(rows) + 1
    tbl = slide.shapes.add_table(
        row_count, cols,
        Inches(left), Inches(top),
        Inches(width), Inches(height)).table

    col_width = Inches(width / cols)
    for i in range(cols):
        tbl.columns[i].width = col_width

    # Header row
    for ci, h in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = header_bg
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = h
        run.font.size = Pt(font_size)
        run.font.bold = True
        run.font.color.rgb = WHITE

    # Data rows
    for ri, row in enumerate(rows):
        bg = row_bg if ri % 2 == 0 else alt_row_bg
        for ci, val in enumerate(row):
            cell = tbl.cell(ri + 1, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            run = p.add_run()
            run.text = str(val)
            run.font.size = Pt(font_size)
            run.font.color.rgb = WHITE

    return tbl


# ═══════════════════════════════════════════════════════════════════════════════
# SLIDES
# ═══════════════════════════════════════════════════════════════════════════════

def slide_title(prs):
    """Slide 1 – Title"""
    s = add_slide(prs)
    set_bg(s, NAVY)

    # Decorative top bar
    add_rect(s, 0, 0, 10, 0.08, ACCENT)

    # Company name
    add_textbox(s, "ZYSK TECHNOLOGIES", 0.4, 0.15, 9.2, 0.4,
                font_size=11, color=ACCENT, bold=True)

    # Main title
    add_textbox(s, "AI Skills", 0.4, 0.7, 9.2, 0.9,
                font_size=48, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_textbox(s, "Production Readiness Review", 0.4, 1.5, 9.2, 0.7,
                font_size=30, bold=False, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)

    # Divider
    add_rect(s, 2.5, 2.3, 5, 0.05, ACCENT)

    # Subtitle stats
    add_textbox(s, "4 Skills Upgraded  ·  73 Issues Resolved  ·  May 2026",
                0.4, 2.45, 9.2, 0.5,
                font_size=15, color=RGBColor(0xAB, 0xC1, 0xD1),
                align=PP_ALIGN.CENTER)

    # Bottom bar
    add_rect(s, 0, 7.0, 10, 0.5, BLUE)
    add_textbox(s, "Prepared by Zysk Technologies  ·  Internal Review  ·  28 May 2026",
                0.4, 7.05, 9.2, 0.4,
                font_size=10, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)


def slide_agenda(prs):
    """Slide 2 – Agenda"""
    s = add_slide(prs)
    set_bg(s, NAVY)
    add_rect(s, 0, 0, 10, 0.08, ACCENT)
    add_textbox(s, "AGENDA", 0.4, 0.15, 9.2, 0.45,
                font_size=28, bold=True, color=WHITE)
    add_rect(s, 0.4, 0.65, 1.2, 0.04, ACCENT)

    items = [
        ("01", "Why We Did This Review",       "The problem with v1.0.0 skills"),
        ("02", "QA Handoff Skill",              "v1.0.0 → v1.1.0  |  17 fixes"),
        ("03", "Resume Hiring Manager Skill",   "v1.0.0 → v2.0.0  |  20 fixes"),
        ("04", "Test Case Reviewer Skill",      "v1.0.0 → v1.1.0  |  20 fixes"),
        ("05", "Resume Recruiter Skill",        "v1.0.0 → v1.1.0  |  16 fixes"),
        ("06", "Impact Summary",                "Before vs After across all skills"),
    ]

    for i, (num, title, sub) in enumerate(items):
        y = 0.9 + i * 0.97
        add_rect(s, 0.4, y, 0.55, 0.75, BLUE)
        add_textbox(s, num, 0.4, y + 0.18, 0.55, 0.4,
                    font_size=18, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)
        add_textbox(s, title, 1.05, y + 0.05, 5.5, 0.38,
                    font_size=15, bold=True, color=WHITE)
        add_textbox(s, sub, 1.05, y + 0.4, 5.5, 0.3,
                    font_size=11, color=RGBColor(0xAB, 0xC1, 0xD1))


def slide_why(prs):
    """Slide 3 – Why We Did This"""
    s = add_slide(prs)
    set_bg(s, NAVY)
    add_rect(s, 0, 0, 10, 0.08, ACCENT)
    add_textbox(s, "WHY WE DID THIS REVIEW", 0.4, 0.15, 9.2, 0.5,
                font_size=24, bold=True, color=WHITE)
    add_rect(s, 0.4, 0.7, 1.5, 0.04, ACCENT)

    add_textbox(s,
        "Our v1.0.0 skills were shipped but never production-hardened.\n"
        "We ran a full end-to-end audit — and what we found demanded a fix.",
        0.4, 0.85, 9.2, 0.7, font_size=14, color=LIGHT_GRAY)

    problems = [
        ("Skills failed on first use", "Hardcoded paths, missing setup guides, undocumented placeholders."),
        ("Wrong output silently", "Incorrect defaults like SPEC_PROVIDED=True, broken score formulas."),
        ("Collected inputs, ignored them", "Resume, seniority level, target companies — all collected, never used."),
        ("No consistency", "Same skill, different structure every run — no templates, no guardrails."),
        ("Security & privacy gaps", "PII leaking into Git, unrestricted tool permissions, no .gitignore steps."),
    ]

    for i, (title, desc) in enumerate(problems):
        y = 1.65 + i * 1.02
        add_rect(s, 0.4, y, 0.08, 0.75, RED)
        add_textbox(s, title, 0.6, y + 0.05, 8.8, 0.32,
                    font_size=13, bold=True, color=RGBColor(0xFF, 0x8A, 0x80))
        add_textbox(s, desc, 0.6, y + 0.38, 8.8, 0.32,
                    font_size=12, color=LIGHT_GRAY)


def slide_summary_dashboard(prs):
    """Slide 4 – Summary Dashboard"""
    s = add_slide(prs)
    set_bg(s, NAVY)
    add_rect(s, 0, 0, 10, 0.08, ACCENT)
    add_textbox(s, "SUMMARY DASHBOARD", 0.4, 0.15, 9.2, 0.5,
                font_size=24, bold=True, color=WHITE)
    add_rect(s, 0.4, 0.7, 2.5, 0.04, ACCENT)

    add_textbox(s, "73 issues identified and resolved across 4 skills",
                0.4, 0.82, 9.2, 0.4, font_size=14, color=LIGHT_GRAY)

    headers = ["Skill", "Version", "Critical", "High", "Medium", "Minor", "Total", "Status"]
    rows = [
        ["QA Handoff",             "1.0→1.1", "3", "5", "5", "4", "17", "✅ Ready"],
        ["Resume Hiring Manager",  "1.0→2.0", "4", "5", "6", "5", "20", "✅ Ready"],
        ["Test Case Reviewer",     "1.0→1.1", "3", "6", "6", "5", "20", "✅ Ready"],
        ["Resume Recruiter",       "1.0→1.1", "3", "4", "5", "4", "16", "✅ Ready"],
        ["TOTAL",                  "—",       "13","20","22","18","73", "✅ All Fixed"],
    ]
    add_table(s, headers, rows, 0.3, 1.35, 9.4, 3.2,
              header_bg=BLUE, font_size=11)

    # Severity legend
    legend = [
        (RED,    "Critical – Skill fails for all users"),
        (ORANGE, "High – Wrong output or unpredictable failures"),
        (YELLOW, "Medium – Friction, inconsistency, data quality"),
        (LIGHT_BLUE, "Minor – Polish, professionalism, maintainability"),
    ]
    add_textbox(s, "SEVERITY GUIDE", 0.4, 4.75, 9.2, 0.3,
                font_size=10, bold=True, color=RGBColor(0xAB, 0xC1, 0xD1))
    for i, (col, label) in enumerate(legend):
        x = 0.4 + i * 2.4
        add_rect(s, x, 5.1, 0.2, 0.2, col)
        add_textbox(s, label, x + 0.28, 5.05, 2.1, 0.3,
                    font_size=9, color=LIGHT_GRAY)


def _skill_overview_slide(prs, skill_name, version_before, version_after,
                          tagline, critical, high, medium, minor,
                          before_bullets, after_bullets, accent_color=BLUE):
    """Reusable skill overview slide (before/after two-column layout)."""
    s = add_slide(prs)
    set_bg(s, NAVY)
    add_rect(s, 0, 0, 10, 0.08, accent_color)

    add_textbox(s, skill_name.upper(), 0.4, 0.13, 7, 0.45,
                font_size=22, bold=True, color=WHITE)
    add_rect(s, 7.5, 0.2, 2.1, 0.35, accent_color)
    add_textbox(s, f"{version_before}  →  {version_after}",
                7.5, 0.2, 2.1, 0.35, font_size=13, bold=True,
                color=WHITE, align=PP_ALIGN.CENTER)

    add_textbox(s, tagline, 0.4, 0.63, 9.2, 0.35,
                font_size=12, color=RGBColor(0xAB, 0xC1, 0xD1))
    add_rect(s, 0.4, 1.01, 9.2, 0.03, accent_color)

    # Issue count badges
    badges = [
        (RED,        f"🔴 {critical}  Critical"),
        (ORANGE,     f"🟠 {high}  High"),
        (YELLOW,     f"🟡 {medium}  Medium"),
        (LIGHT_BLUE, f"🔵 {minor}  Minor"),
    ]
    for i, (col, label) in enumerate(badges):
        x = 0.4 + i * 2.3
        add_rect(s, x, 1.1, 2.1, 0.42, col)
        add_textbox(s, label, x + 0.07, 1.15, 2.0, 0.32,
                    font_size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

    # Before column
    add_rect(s, 0.3, 1.65, 4.5, 0.35, RED)
    add_textbox(s, "BEFORE  (v1.0.0 pain points)", 0.35, 1.68, 4.4, 0.3,
                font_size=11, bold=True, color=WHITE)
    add_multiline_box(s, before_bullets, 0.3, 2.03, 4.5, 4.9,
                      font_size=11, color=LIGHT_GRAY,
                      bg_color=RGBColor(0x1A, 0x10, 0x10))

    # After column
    add_rect(s, 5.2, 1.65, 4.5, 0.35, ACCENT)
    add_textbox(s, "AFTER  (what we fixed)", 5.25, 1.68, 4.4, 0.3,
                font_size=11, bold=True, color=WHITE)
    add_multiline_box(s, after_bullets, 5.2, 2.03, 4.5, 4.9,
                      font_size=11, color=LIGHT_GRAY,
                      bg_color=RGBColor(0x0A, 0x1A, 0x12))


def _skill_deep_dive(prs, skill_name, fixes, accent_color=BLUE):
    """Reusable key-fixes deep-dive slide."""
    s = add_slide(prs)
    set_bg(s, NAVY)
    add_rect(s, 0, 0, 10, 0.08, accent_color)
    add_textbox(s, f"{skill_name.upper()}  —  KEY FIXES", 0.4, 0.13, 9.2, 0.45,
                font_size=20, bold=True, color=WHITE)
    add_rect(s, 0.4, 0.62, 9.2, 0.03, accent_color)

    cols = 2
    col_w = 4.55
    for i, (severity, title, desc) in enumerate(fixes):
        col = i % cols
        row = i // cols
        x = 0.3 + col * 5.0
        y = 0.75 + row * 1.72

        sev_colors = {"C": RED, "H": ORANGE, "M": YELLOW, "N": LIGHT_BLUE}
        sev_col = sev_colors.get(severity[0], LIGHT_BLUE)

        add_rect(s, x, y, col_w, 1.55, RGBColor(0x14, 0x22, 0x30))
        add_rect(s, x, y, 0.08, 1.55, sev_col)
        add_textbox(s, severity, x + 0.15, y + 0.08, 0.6, 0.3,
                    font_size=9, bold=True, color=sev_col)
        add_textbox(s, title, x + 0.15, y + 0.32, col_w - 0.25, 0.35,
                    font_size=12, bold=True, color=WHITE)
        add_textbox(s, desc, x + 0.15, y + 0.7, col_w - 0.25, 0.75,
                    font_size=10, color=LIGHT_GRAY)


# ── Skill-specific slides ────────────────────────────────────────────────────

def slides_qa_handoff(prs):
    _skill_overview_slide(
        prs,
        skill_name="QA Handoff",
        version_before="v1.0.0", version_after="v1.1.0",
        tagline="Automates GitHub QA issue creation and test plan generation after a PR merge.",
        critical=3, high=5, medium=5, minor=4,
        before_bullets=[
            "✗  8 config placeholders (<your-org>, <dev-url>…) scattered across 5 files — never documented",
            "✗  No setup guide — new users hit cryptic errors with zero guidance",
            "✗  QA assignee username could leak into Git history (.qa-assignee.local not gitignored)",
            "✗  report-templates.md not listed in the supporting files index",
            "✗  URL mapping hardcoded for one project — no instructions to adapt",
            "✗  Silent truncation when backlog exceeded 30 PRs",
            "✗  Dates shown as ISO timestamp (2026-05-16T14:23:11Z) in QA issues",
            "✗  No GitHub API rate-limit recovery path",
        ],
        after_bullets=[
            "✓  references/setup.md created — 6-step checklist with GraphQL queries for all placeholders",
            "✓  .gitignore entry step added before first save of assignee file",
            "✓  All 5 reference files now indexed with descriptions in SKILL.md",
            "✓  URL mapping table labelled 'Project-specific' with adapt instructions",
            "✓  Batch-limit warning fires when result set hits exactly 30 PRs",
            "✓  mergedAt formatted as '16 May 2026' in all templates",
            "✓  Rate-limit recovery: check gh api rate_limit, wait, re-run failed PRs",
            "✓  Draft PR exclusion explicitly confirmed in Step 0.5a guardrail",
        ],
        accent_color=LIGHT_BLUE,
    )

    _skill_deep_dive(
        prs,
        skill_name="QA Handoff",
        fixes=[
            ("C1 — Critical", "Placeholders never documented",
             "8 config values scattered across 5 files. Every gh command failed for new users. Fixed with a full setup.md including GraphQL lookup queries."),
            ("C2 — Critical", "No first-time setup guide",
             "Users had to reverse-engineer requirements from error messages. A 6-step setup checklist with dry-run verification now ships with the skill."),
            ("C3 — Critical", "PII could leak into Git history",
             ".qa-assignee.local was 'gitignored' in theory but the .gitignore step was never documented. setup.md Step 5 adds the exact entry and git commands."),
            ("H3 — High", "URL table hardcoded for one project",
             "QA testers on any other project would be sent to wrong URLs. Added a 'Project-specific' callout and step-by-step adapt instructions."),
            ("M2 — Medium", "Silent 30-PR truncation",
             "Older PRs could be silently skipped. Step 0.5a now warns when the result set hits exactly 30 and suggests --limit 50."),
            ("M4 — Medium", "Ambiguous variant selection for multi-category PRs",
             "Two runs on the same PR could pick different variants. A 5-row combination table now gives concrete examples for all common cross-category cases."),
        ],
        accent_color=LIGHT_BLUE,
    )


def slides_resume_hm(prs):
    _skill_overview_slide(
        prs,
        skill_name="Resume Hiring Manager",
        version_before="v1.0.0", version_after="v2.0.0",
        tagline="Simulates a full mock interview with scoring, feedback, and a personalised study plan.",
        critical=4, high=5, medium=6, minor=5,
        before_bullets=[
            "✗  Resume collected but never actually read — questions were generic for all candidates",
            "✗  8 questions scored /10, but final score was /100 — no formula, AI invented a different calc every run",
            "✗  Interview jumped straight to hard technical questions — no intro, no warm-up",
            "✗  No progress indicator — users had no idea how far through the interview they were",
            "✗  Push-back rule existed but was undefined — no script, no follow-up limit",
            "✗  Seniority (Junior/Senior/Lead) was collected but never used",
            "✗  Company type: only 3 narrow examples; persona was generic '8+ years experience'",
            "✗  Session control: no way to pause, skip, restart, or get a partial report",
        ],
        after_bullets=[
            "✓  Step 2 extracts roles, projects, achievements, gaps — every question references resume",
            "✓  Weighted scoring defined: warm-up ×0.5, technical ×1.0, behavioural ×1.5 = exactly 100",
            "✓  AI introduces itself by name/title, sets expectations, asks warm-up first",
            "✓  'Round 1 — Question 3 of 5' label on every question",
            "✓  Push-back script defined; one follow-up max; score reflects vagueness",
            "✓  Full calibration table: Junior → Lead with distinct question focus per level",
            "✓  7 company types with distinct interviewer priorities (startup vs enterprise vs govt…)",
            "✓  stop / skip / restart / redo commands; partial reports on early exit",
        ],
        accent_color=RGBColor(0x88, 0x4E, 0xA0),
    )

    _skill_deep_dive(
        prs,
        skill_name="Resume Hiring Manager",
        fixes=[
            ("C1 — Critical", "Resume collected, never read",
             "Questions were identical regardless of candidate background. Now Step 2 extracts roles, achievements, gaps — and every question must reference at least one specific resume detail."),
            ("C2 — Critical", "Final score formula undefined",
             "AI invented a different calculation every session. Now: warm-up ×0.5 (5pts), technical ×1.0 (50pts), behavioural ×1.5 (45pts) = 100. Scores are now reproducible and explainable."),
            ("C3 — Critical", "No interview opening",
             "Jumped straight to hardest question. Now the AI introduces itself with a persona matched to company type, sets expectations, and asks a warm-up question first."),
            ("H3 — High", "Seniority level ignored",
             "Junior and Principal Engineer got identical interviews. Full calibration table added: Junior=fundamentals, Mid=ownership, Senior=systems thinking, Lead=org strategy."),
            ("H4 — High", "Generic interviewer persona",
             "Persona was 'someone with 8+ years experience.' Now: 7 company types each with distinct priorities — startup cares about speed/ambiguity, fintech cares about precision/compliance."),
            ("M4 — Medium", "No session controls",
             "Users who quit early got nothing. Added stop/skip/restart/redo commands. Partial reports now generated for all answered questions regardless of exit point."),
        ],
        accent_color=RGBColor(0x88, 0x4E, 0xA0),
    )


def slides_tc_reviewer(prs):
    _skill_overview_slide(
        prs,
        skill_name="Test Case Reviewer",
        version_before="v1.0.0", version_after="v1.1.0",
        tagline="Reviews QA test case files and generates a structured Excel report with findings and spec coverage.",
        critical=3, high=6, medium=6, minor=5,
        before_bullets=[
            "✗  Script path hardcoded to one developer's machine: C:/Users/Rachayya/CPN_Path/…",
            "✗  No mechanism to read .xlsx or .csv files — large files processed unreliably",
            "✗  SPEC_PROVIDED defaulted to True — blank Spec Coverage sheet in every report",
            "✗  Issue counts set manually — one missed edit = wrong totals in report summary",
            "✗  Module code always 'PM' regardless of actual module being reviewed",
            "✗  Save failure was silent — no error message, no exit code",
            "✗  No strategy for 100+ test case files — undefined behaviour",
            "✗  Conflicting output instructions: SKILL.md said Excel only; review-standards.md said Markdown",
        ],
        after_bullets=[
            "✓  Script written to current working directory; executed as: py gen_tc_review.py",
            "✓  read_input.py added: reads .xlsx/.csv, normalises 50+ column name variations",
            "✓  SPEC_PROVIDED defaults to False — Sheet 3 only appears when spec file provided",
            "✓  blocker_count and minor_count auto-computed from evaluations list",
            "✓  module_code auto-derived from TC ID pattern (TC_AUTH_001 → AUTH)",
            "✓  Try/except on save: clear PermissionError message + sys.exit(1)",
            "✓  100+ TC batching strategy: split into 40–60 batches, sequential Check # numbering",
            "✓  Output rule unified: Excel by default; Markdown only on explicit request",
        ],
        accent_color=RGBColor(0xD4, 0x7E, 0x10),
    )

    _skill_deep_dive(
        prs,
        skill_name="Test Case Reviewer",
        fixes=[
            ("C1 — Critical", "Hardcoded file path",
             "Path locked to one developer's computer. Anyone else got zero output. Fixed: script is written to CWD and run as 'py gen_tc_review.py'. Works on any machine."),
            ("C2 — Critical", "No input file reader",
             "Large .xlsx files were processed unreliably. New read_input.py: openpyxl + auto-encoding CSV, 50-entry column normalisation map, graceful empty-file handling."),
            ("C3 — Critical", "SPEC_PROVIDED defaulted True",
             "Every report included a blank Spec Coverage sheet, implying spec review was done when it wasn't. Default flipped to False — Sheet 3 now absent unless a spec file is actually provided."),
            ("H1 — High", "Issue counts manually set",
             "A missed edit produced wrong totals in the summary. Now: blocker_count = sum(1 for ev in evaluations if ev[6] == 'Blocker'). Always accurate."),
            ("H3 — High", "Error handling added",
             "Silent crash on save failure. Now: PermissionError tells the user to close the file in Excel; generic Exception prints the error type; both call sys.exit(1)."),
            ("H5 — High", "Evaluation test cases created",
             "The skill had never been validated. Created evals/evals.json with 3 named scenarios: structural review, spec traceability, and automation readiness misclassification."),
        ],
        accent_color=RGBColor(0xD4, 0x7E, 0x10),
    )


def slides_resume_recruiter(prs):
    _skill_overview_slide(
        prs,
        skill_name="Resume Recruiter",
        version_before="v1.0.0", version_after="v1.1.0",
        tagline="Acts as a senior recruiter to analyse a resume against a target role and surface keyword gaps.",
        critical=3, high=4, medium=5, minor=4,
        before_bullets=[
            "✗  [TARGET ROLE], [INDUSTRY] placeholders could appear verbatim in reports",
            "✗  Section 3 hardcoded 'trending up in 2026' — would age badly",
            "✗  No fallback if user declined to provide required inputs — skill looped or generated vague output",
            "✗  ATS tagged but zero ATS guidance in the actual output",
            "✗  Output had no fixed template — different structure every run",
            "✗  Keyword gap was binary (yes/no) — partial matches not handled",
            "✗  Target companies input collected but never used in analysis",
            "✗  allowed-tools was '*' — unrestricted access to all tools",
        ],
        after_bullets=[
            "✓  All bracket placeholders removed; instructions use natural language references",
            "✓  Year references replaced with 'trending right now' / 'current-year market signals'",
            "✓  Fallback rule: proceed with stated assumptions if user skips an input",
            "✓  Full ATS Quick Check section: format risks, keyword placement, file format, verdict",
            "✓  Exact output template with fixed headings, keyword table, status icons (✅ ❌ ⚠️)",
            "✓  Three-state keyword match: Yes / No / Weak — each Weak includes a specific fix",
            "✓  Target companies now weight keyword priorities; noted at top of Section 1",
            "✓  allowed-tools restricted to Read only",
        ],
        accent_color=RGBColor(0x1A, 0x8A, 0x6A),
    )

    _skill_deep_dive(
        prs,
        skill_name="Resume Recruiter",
        fixes=[
            ("C1 — Critical", "Template brackets in output",
             "Placeholders like [TARGET ROLE] could appear verbatim in the report. Fixed by removing all bracket syntax from instructions — inputs are now referenced in natural language."),
            ("C2 — Critical", "Hard-coded year '2026'",
             "Section 3 said 'trending up in 2026.' Would become wrong after one year. Replaced with 'trending skills to add right now' — accurate indefinitely."),
            ("C3 — Critical", "No fallback for missing inputs",
             "Skill looped or generated vague output when users skipped required fields. Now proceeds with reasonable assumptions, states them at the report top, flags affected sections."),
            ("H2 — High", "ATS promised but absent",
             "The skill was tagged ATS but contained no ATS guidance. Added a dedicated ATS Quick Check section: format risks, keyword placement, job title alignment, .docx vs PDF, overall verdict."),
            ("H3 — High", "No fixed output template",
             "Different structure every run. Added an exact template with fixed headings, a keyword table (Rank / Keyword / Type / In Your Resume?), and ✅ ❌ ⚠️ status icons."),
            ("H4 — High", "Binary keyword matching",
             "A keyword present in weak form would show as 'Yes.' Now: three states — Yes, No, Weak. Weak findings include the exact phrasing or credential the market expects."),
        ],
        accent_color=RGBColor(0x1A, 0x8A, 0x6A),
    )


def slide_impact_summary(prs):
    """Final slide – Impact Summary"""
    s = add_slide(prs)
    set_bg(s, NAVY)
    add_rect(s, 0, 0, 10, 0.08, ACCENT)
    add_textbox(s, "IMPACT SUMMARY", 0.4, 0.13, 9.2, 0.48,
                font_size=24, bold=True, color=WHITE)
    add_rect(s, 0.4, 0.65, 9.2, 0.03, ACCENT)

    headers = ["Dimension", "Before", "After"]
    rows = [
        ["First-time usability",    "Fails immediately — no setup guide",          "6-step setup guide; works on first run"],
        ["Data safety",             "PII could enter Git history",                  "Mandatory .gitignore step before first save"],
        ["Score reliability",       "Different formula every session",               "Weighted formula, sums to exactly 100"],
        ["Input usage",             "Resume / seniority / companies collected, ignored", "Every input drives output content"],
        ["ATS coverage",            "Tagged but absent",                             "Full ATS Quick Check in every report"],
        ["Output consistency",      "Different structure per run",                   "Fixed templates — same structure always"],
        ["Large file handling",     "Undefined / silent truncation",                 "Batching + limit warnings defined"],
        ["Tool permissions",        "Unrestricted (*)",                              "Minimum required (Read only)"],
        ["Tested before release",   "Never",                                         "3 eval scenarios with named assertions"],
        ["Total issues",            "73 known gaps",                                 "73 / 73 resolved — all skills production-ready"],
    ]

    add_table(s, headers, rows, 0.3, 0.82, 9.4, 5.5,
              header_bg=BLUE, font_size=10)

    add_rect(s, 0, 6.55, 10, 0.95, BLUE)
    add_textbox(s,
        "All 4 skills are now production-ready and safe for client delivery.",
        0.4, 6.65, 9.2, 0.4, font_size=14, bold=True,
        color=ACCENT, align=PP_ALIGN.CENTER)
    add_textbox(s,
        "Zysk Technologies  ·  Skills Production Readiness Review  ·  May 2026",
        0.4, 6.98, 9.2, 0.35, font_size=10,
        color=LIGHT_GRAY, align=PP_ALIGN.CENTER)


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    prs = Presentation()
    prs.slide_width  = Inches(10)
    prs.slide_height = Inches(7.5)

    slide_title(prs)
    slide_agenda(prs)
    slide_why(prs)
    slide_summary_dashboard(prs)
    slides_qa_handoff(prs)
    slides_resume_hm(prs)
    slides_tc_reviewer(prs)
    slides_resume_recruiter(prs)
    slide_impact_summary(prs)

    out = "Skills_Production_Readiness_Review.pptx"
    prs.save(out)
    print(f"Saved: {out}  ({len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
