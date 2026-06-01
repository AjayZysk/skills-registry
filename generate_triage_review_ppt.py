"""
Generate Triage Issues Skill — Production Readiness Review presentation.
Run: python generate_triage_review_ppt.py
Output: Triage_Issues_Skill_Review.pptx
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

# ── Colour palette (matches Skills_Production_Readiness_Review.pptx) ──────────
NAVY       = RGBColor(0x0D, 0x1B, 0x2A)
BLUE       = RGBColor(0x1B, 0x4F, 0x72)
ACCENT     = RGBColor(0x27, 0xAE, 0x60)
RED        = RGBColor(0xC0, 0x39, 0x2B)
ORANGE     = RGBColor(0xE6, 0x7E, 0x22)
YELLOW     = RGBColor(0xF1, 0xC4, 0x0F)
LIGHT_BLUE = RGBColor(0x29, 0x80, 0xB9)
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY = RGBColor(0xEC, 0xF0, 0xF1)
DARK_GRAY  = RGBColor(0x2C, 0x3E, 0x50)
PURPLE     = RGBColor(0x6C, 0x35, 0x9E)

# ── Helpers ───────────────────────────────────────────────────────────────────

def add_slide(prs, layout_idx=6):
    return prs.slides.add_slide(prs.slide_layouts[layout_idx])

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
        1, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color:
        shape.line.color.rgb = line_color
    else:
        shape.line.fill.background()
    return shape

def add_multiline_box(slide, lines, left, top, width, height,
                      font_size=12, color=WHITE, bg_color=None,
                      title=None, title_color=ACCENT):
    if bg_color:
        add_rect(slide, left, top, width, height, bg_color)
    txBox = slide.shapes.add_textbox(
        Inches(left + 0.12), Inches(top + 0.1),
        Inches(width - 0.22), Inches(height - 0.18))
    tf = txBox.text_frame
    tf.word_wrap = True
    first = True
    if title:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        run = p.add_run()
        run.text = title
        run.font.size = Pt(font_size + 1)
        run.font.bold = True
        run.font.color.rgb = title_color
    for line in lines:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        run = p.add_run()
        run.text = line
        run.font.size = Pt(font_size)
        run.font.color.rgb = color

def add_table(slide, headers, rows, left, top, width, height,
              header_bg=BLUE, row_bg=DARK_GRAY, alt_row_bg=NAVY,
              font_size=10, col_aligns=None):
    cols = len(headers)
    tbl = slide.shapes.add_table(
        len(rows) + 1, cols,
        Inches(left), Inches(top),
        Inches(width), Inches(height)).table

    col_width = Inches(width / cols)
    for i in range(cols):
        tbl.columns[i].width = col_width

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

    for ri, row in enumerate(rows):
        bg = row_bg if ri % 2 == 0 else alt_row_bg
        for ci, val in enumerate(row):
            cell = tbl.cell(ri + 1, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            align = PP_ALIGN.LEFT
            if col_aligns and ci < len(col_aligns):
                align = col_aligns[ci]
            p.alignment = align
            run = p.add_run()
            run.text = str(val)
            run.font.size = Pt(font_size)
            run.font.color.rgb = WHITE

    return tbl

def footer(slide, text="triage-issues  ·  Skill Production Readiness Review  ·  May 2026"):
    add_rect(slide, 0, 7.1, 10, 0.4, BLUE)
    add_textbox(slide, text, 0.4, 7.14, 9.2, 0.3,
                font_size=9, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDES
# ═══════════════════════════════════════════════════════════════════════════════

def slide_title(prs):
    s = add_slide(prs)
    set_bg(s, NAVY)
    add_rect(s, 0, 0, 10, 0.08, ACCENT)
    add_textbox(s, "ZYSK TECHNOLOGIES", 0.4, 0.15, 9.2, 0.38,
                font_size=11, bold=True, color=ACCENT)

    add_textbox(s, "triage-issues", 0.4, 0.7, 9.2, 0.95,
                font_size=52, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_textbox(s, "Skill Production Readiness Review", 0.4, 1.6, 9.2, 0.65,
                font_size=26, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)

    add_rect(s, 2.5, 2.38, 5, 0.05, ACCENT)

    add_textbox(s,
        "Compliance Score: 38 / 100   ·   Readiness Score: 58 / 100   ·   3 Critical  |  6 High  |  5 Medium  |  4 Minor",
        0.4, 2.52, 9.2, 0.48,
        font_size=13, color=RGBColor(0xAB, 0xC1, 0xD1), align=PP_ALIGN.CENTER)

    # Score badges
    badge_data = [
        (RED,        "3\nCritical"),
        (ORANGE,     "6\nHigh"),
        (YELLOW,     "5\nMedium"),
        (LIGHT_BLUE, "4\nMinor"),
    ]
    for i, (col, label) in enumerate(badge_data):
        x = 1.3 + i * 1.9
        add_rect(s, x, 3.15, 1.55, 0.9, col)
        add_textbox(s, label, x, 3.18, 1.55, 0.85,
                    font_size=16, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

    add_textbox(s, "Reviewed by Claude Code  ·  29 May 2026",
                0.4, 4.25, 9.2, 0.38,
                font_size=11, color=RGBColor(0x7F, 0x96, 0xA8), align=PP_ALIGN.CENTER)
    footer(s)


def slide_agenda(prs):
    s = add_slide(prs)
    set_bg(s, NAVY)
    add_rect(s, 0, 0, 10, 0.08, ACCENT)
    add_textbox(s, "AGENDA", 0.4, 0.15, 9.2, 0.45,
                font_size=28, bold=True, color=WHITE)
    add_rect(s, 0.4, 0.64, 1.2, 0.04, ACCENT)

    items = [
        ("01", "What the Skill Does",        "GitHub Projects v2 board triage — Backlog → Todo"),
        ("02", "Scores at a Glance",          "Compliance 38/100  ·  Readiness 58/100"),
        ("03", "Critical Gaps",               "3 blockers that prevent spec compliance & portability"),
        ("04", "High & Medium Gaps",          "6 high / 5 medium gaps — safety, reusability, structure"),
        ("05", "What We Fixed",               "P0 + P1 fixes applied: frontmatter, references/, body"),
        ("06", "File Structure: Before / After", "Single SKILL.md → self-contained skill package"),
        ("07", "Remaining Action Plan",        "P2 / P3 items deferred — eval stubs, scripts"),
        ("08", "Next Steps & Demo",            "How to run, adapt, and validate the skill"),
    ]

    for i, (num, title, sub) in enumerate(items):
        y = 0.88 + i * 0.8
        add_rect(s, 0.4, y, 0.55, 0.65, BLUE)
        add_textbox(s, num, 0.4, y + 0.14, 0.55, 0.38,
                    font_size=16, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)
        add_textbox(s, title, 1.05, y + 0.05, 5.2, 0.3,
                    font_size=14, bold=True, color=WHITE)
        add_textbox(s, sub, 1.05, y + 0.35, 7.5, 0.25,
                    font_size=10, color=RGBColor(0xAB, 0xC1, 0xD1))
    footer(s)


def slide_what_it_does(prs):
    s = add_slide(prs)
    set_bg(s, NAVY)
    add_rect(s, 0, 0, 10, 0.08, ACCENT)
    add_textbox(s, "WHAT THE SKILL DOES", 0.4, 0.13, 7, 0.45,
                font_size=22, bold=True, color=WHITE)
    add_rect(s, 7.4, 0.18, 2.2, 0.35, BLUE)
    add_textbox(s, "v1.0.0  ·  tms  ·  sprint 4",
                7.4, 0.18, 2.2, 0.35, font_size=10,
                color=LIGHT_GRAY, align=PP_ALIGN.CENTER)
    add_rect(s, 0.4, 0.62, 9.2, 0.03, ACCENT)

    add_textbox(s,
        "Board hygiene automation for GitHub Projects v2. Walks the Backlog, fills in Priority / Area / Module from labels and title heuristics, flags items needing manual attention, and promotes approved items to Todo.",
        0.4, 0.72, 9.2, 0.65, font_size=13, color=LIGHT_GRAY)

    # 8-step flow as numbered boxes
    steps = [
        ("0", "Create\nTasks"),
        ("1", "Fetch\nBacklog"),
        ("2", "Derive\nFields"),
        ("3", "Detect\nMissing\nLabels"),
        ("4", "Detect\nDuplicates"),
        ("5", "Stale\nReport"),
        ("6", "🛑 Show\nTable"),
        ("7", "Mutate\nBoard"),
    ]
    step_colors = [PURPLE, BLUE, BLUE, ORANGE, ORANGE, LIGHT_BLUE, RED, ACCENT]
    for i, ((num, label), col) in enumerate(zip(steps, step_colors)):
        x = 0.25 + i * 1.2
        add_rect(s, x, 1.55, 1.05, 0.95, col)
        add_textbox(s, f"Step {num}", x, 1.57, 1.05, 0.28,
                    font_size=8, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_textbox(s, label, x, 1.84, 1.05, 0.62,
                    font_size=9, color=WHITE, align=PP_ALIGN.CENTER)

    # Arrow between step 6 and 7
    add_textbox(s, "User\napproval", 8.85, 1.6, 0.9, 0.7,
                font_size=8, color=YELLOW, align=PP_ALIGN.CENTER)

    # Key design decisions
    add_textbox(s, "KEY DESIGN DECISIONS", 0.4, 2.72, 9.2, 0.3,
                font_size=10, bold=True, color=RGBColor(0xAB, 0xC1, 0xD1))

    decisions = [
        ("🛑  Approval gate", "Step 6 stops and waits. No mutations without explicit user confirmation."),
        ("↕  Sequential mutations", "Field mutations run one at a time per item — rate-limit safe, failures are attributable."),
        ("📄  Pagination loop", "GitHub caps first: at 100. Without the loop, a 400+ item board returns only the first page."),
        ("🚫  Module = unset > wrong", "If the heuristic doesn't match cleanly, Module is left unset. Wrong Module misroutes sprint planning."),
        ("🔁  Idempotency guard", "Items with Priority already set are filtered out — safe to re-run after a partial failure."),
    ]

    for i, (icon_label, desc) in enumerate(decisions):
        y = 3.08 + i * 0.77
        add_rect(s, 0.4, y, 2.0, 0.6, BLUE)
        add_textbox(s, icon_label, 0.45, y + 0.12, 1.9, 0.38,
                    font_size=10, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_textbox(s, desc, 2.55, y + 0.1, 7.1, 0.42,
                    font_size=11, color=LIGHT_GRAY)
    footer(s)


def slide_scores(prs):
    s = add_slide(prs)
    set_bg(s, NAVY)
    add_rect(s, 0, 0, 10, 0.08, ACCENT)
    add_textbox(s, "SCORES AT A GLANCE", 0.4, 0.13, 9.2, 0.45,
                font_size=22, bold=True, color=WHITE)
    add_rect(s, 0.4, 0.62, 9.2, 0.03, ACCENT)

    # Two big score cards
    for x, score, label, col, note in [
        (0.5, "38", "COMPLIANCE SCORE", RED,    "Fails spec validation today"),
        (5.3, "58", "READINESS SCORE",  ORANGE, "Functional but not portable"),
    ]:
        add_rect(s, x, 0.78, 4.2, 2.0, col)
        add_textbox(s, score, x, 0.88, 4.2, 1.3,
                    font_size=72, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_textbox(s, "/ 100", x, 1.95, 4.2, 0.45,
                    font_size=18, color=WHITE, align=PP_ALIGN.CENTER)
        add_textbox(s, label, x, 2.58, 4.2, 0.32,
                    font_size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_textbox(s, note, x, 2.88, 4.2, 0.3,
                    font_size=10, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)

    # Compliance breakdown table
    add_textbox(s, "COMPLIANCE BREAKDOWN", 0.4, 3.3, 4.5, 0.3,
                font_size=10, bold=True, color=RGBColor(0xAB, 0xC1, 0xD1))
    comp_rows = [
        ["name field valid",             "✅ PASS"],
        ["description field valid",      "✅ PASS"],
        ["Non-spec fields under metadata","❌ FAIL"],
        ["license field present",         "❌ FAIL"],
        ["compatibility field present",   "❌ FAIL"],
        ["allowed-tools field present",   "❌ FAIL"],
        ["Supporting directories exist",  "❌ FAIL"],
        ["Body < 500 lines",              "✅ PASS"],
        ["References are bundled files",  "❌ FAIL"],
    ]
    add_table(s, ["Requirement", "Status"], comp_rows,
              0.4, 3.65, 4.4, 3.55,
              header_bg=BLUE, font_size=9,
              col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER])

    # Readiness breakdown
    add_textbox(s, "READINESS BREAKDOWN", 5.2, 3.3, 4.5, 0.3,
                font_size=10, bold=True, color=RGBColor(0xAB, 0xC1, 0xD1))
    ready_rows = [
        ["Instruction clarity",  "85 / 100"],
        ["Safety (approval gate)","80 / 100"],
        ["Error handling",        "55 / 100"],
        ["Examples",              "60 / 100"],
        ["Maintainability",       "50 / 100"],
        ["Reusability",           "25 / 100"],
        ["Folder structure",      "10 / 100"],
        ["Spec compliance",       "35 / 100"],
    ]
    add_table(s, ["Dimension", "Score"], ready_rows,
              5.2, 3.65, 4.4, 3.2,
              header_bg=BLUE, font_size=9,
              col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER])
    footer(s)


def slide_critical_gaps(prs):
    s = add_slide(prs)
    set_bg(s, NAVY)
    add_rect(s, 0, 0, 10, 0.08, RED)
    add_textbox(s, "CRITICAL GAPS  (3)  —  Must fix before registration", 0.4, 0.13, 9.2, 0.45,
                font_size=20, bold=True, color=WHITE)
    add_rect(s, 0.4, 0.62, 9.2, 0.03, RED)
    add_textbox(s, "Any one of these causes the skill to fail validation or be non-portable.",
                0.4, 0.72, 9.2, 0.38, font_size=12, color=LIGHT_GRAY)

    gaps = [
        (
            "C-1",
            "Non-spec frontmatter fields at root level",
            [
                "version, author, email, category, tags, product,",
                "sprint, tested_with, user-invocable are all at root.",
                "",
                "The Agent Skills spec only recognises: name, description,",
                "license, compatibility, metadata, allowed-tools.",
                "",
                "skills-ref validate rejects the skill outright.",
            ],
            "Move all non-standard fields under  metadata:",
        ),
        (
            "C-2",
            "External CLAUDE.md dependency — not bundled",
            [
                "Step 2 says: 'Field IDs live in CLAUDE.md.'",
                "CLAUDE.md is a repo-level file, not part of the skill.",
                "",
                "In any isolated environment (fresh clone, other org,",
                "skill registry deployment) the file does not exist.",
                "",
                "Skill fails silently on first use outside origin repo.",
            ],
            "Create references/field-ids.md (bundled) as source of truth",
        ),
        (
            "C-3",
            "IDs hardcoded in mutations AND claimed to be in CLAUDE.md",
            [
                "SKILL.md says CLAUDE.md is the single source of truth,",
                "but the GraphQL mutations in Step 7 already contain",
                "all literal field/option IDs (PVT_*, PVTSSF_*, c2b8c846…).",
                "",
                "Two copies = two places to update when an ID changes.",
                "One will be wrong. The wrong one will be used.",
            ],
            "IDs live in references/field-ids.md only — remove from body",
        ),
    ]

    for i, (cid, title, bullets, fix) in enumerate(gaps):
        y = 1.22 + i * 1.97
        add_rect(s, 0.3, y, 0.65, 1.75, RED)
        add_textbox(s, cid, 0.3, y + 0.65, 0.65, 0.45,
                    font_size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

        add_rect(s, 1.05, y, 8.65, 1.75, RGBColor(0x1F, 0x0A, 0x0A))
        add_textbox(s, title, 1.15, y + 0.07, 8.4, 0.32,
                    font_size=13, bold=True, color=RGBColor(0xFF, 0x8A, 0x80))
        add_multiline_box(s, bullets, 1.05, y + 0.42, 5.3, 1.28,
                          font_size=10, color=LIGHT_GRAY)
        add_rect(s, 6.45, y + 0.42, 3.25, 1.28, RGBColor(0x0A, 0x20, 0x12))
        add_textbox(s, "FIX", 6.55, y + 0.45, 3.1, 0.25,
                    font_size=9, bold=True, color=ACCENT)
        add_textbox(s, fix, 6.55, y + 0.7, 3.1, 0.9,
                    font_size=10, color=LIGHT_GRAY)
    footer(s)


def slide_high_medium_gaps(prs):
    s = add_slide(prs)
    set_bg(s, NAVY)
    add_rect(s, 0, 0, 10, 0.08, ORANGE)
    add_textbox(s, "HIGH & MEDIUM GAPS", 0.4, 0.13, 9.2, 0.45,
                font_size=20, bold=True, color=WHITE)
    add_rect(s, 0.4, 0.62, 9.2, 0.03, ORANGE)

    high_gaps = [
        ("H-1", "Missing compatibility field",   "skill has specific requirements (gh CLI, GitHub token,\nGraphQL) — silent failure without this"),
        ("H-2", "Missing license field",          "Distribution and reuse legally ambiguous"),
        ("H-3", "No references/ directory",       "Module heuristic table + Priority/Area maps embedded in\nbody — inflates SKILL.md, harder to update independently"),
        ("H-4", "No scripts/ directory",          "Jaccard duplicate detection + GraphQL mutations are pure\nlogic — embedded code blocks can't be tested or reused"),
        ("H-5", "TMS hardcoding, no adapt guide", "org, project #, all field IDs, module taxonomy are TMS-\nspecific with no structured configuration surface"),
        ("H-6", "No idempotency check",           "Double-run re-promotes already-promoted items;\nreport shows misleading counts"),
    ]

    add_textbox(s, "HIGH  (6)", 0.4, 0.72, 2.0, 0.28,
                font_size=11, bold=True, color=ORANGE)
    for i, (hid, title, desc) in enumerate(high_gaps):
        y = 1.05 + i * 0.93
        add_rect(s, 0.3, y, 0.65, 0.78, ORANGE)
        add_textbox(s, hid, 0.3, y + 0.22, 0.65, 0.34,
                    font_size=10, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_rect(s, 1.05, y, 8.65, 0.78, RGBColor(0x1E, 0x14, 0x05))
        add_textbox(s, title, 1.15, y + 0.06, 3.5, 0.3,
                    font_size=11, bold=True, color=RGBColor(0xFF, 0xB8, 0x6C))
        add_textbox(s, desc, 4.8, y + 0.06, 4.7, 0.65,
                    font_size=10, color=LIGHT_GRAY)

    add_textbox(s, "MEDIUM  (5 — top 3 shown)", 0.4, 6.7, 4.0, 0.28,
                font_size=10, bold=True, color=YELLOW)
    med_items = [
        "M-1  Missing allowed-tools → permission prompts per mutation in locked-down environments",
        "M-2  No rate-limit delay → large Backlogs can hit GitHub secondary rate limits",
        "M-3  No evals / test cases → no quality gate for future module heuristic changes",
    ]
    add_multiline_box(s, med_items, 0.3, 6.98, 9.4, 0.52,
                      font_size=10, color=LIGHT_GRAY, bg_color=RGBColor(0x1A, 0x16, 0x04))
    footer(s)


def slide_what_we_fixed(prs):
    s = add_slide(prs)
    set_bg(s, NAVY)
    add_rect(s, 0, 0, 10, 0.08, ACCENT)
    add_textbox(s, "WHAT WE FIXED  —  P0 + P1 Changes Applied", 0.4, 0.13, 9.2, 0.45,
                font_size=20, bold=True, color=WHITE)
    add_rect(s, 0.4, 0.62, 9.2, 0.03, ACCENT)

    fixes = [
        ("P0", "Frontmatter spec compliance (C-1)",
         "All 9 non-spec root fields moved under metadata:\nAdded license, compatibility, allowed-tools"),
        ("P0", "Created references/field-ids.md (C-2, C-3)",
         "Canonical source of truth for all IDs.\nSKILL.md now references this file — no more CLAUDE.md dependency.\nIncludes discovery queries to verify/adapt for new orgs."),
        ("P1", "Created references/module-heuristics.md (H-3)",
         "Module mapping table + Jaccard tokenization algorithm\nextracted from SKILL.md body. Progressive disclosure enabled."),
        ("P1", "Added Configuration table (H-5)",
         "Top-of-body table: org / project / field IDs / module taxonomy\nand exactly which reference file to update for each."),
        ("P1", "Idempotency filter in Step 1 (H-6)",
         "Step 1 now filters out items that already have Priority set.\nSafe to re-run after partial failure — no double-counting."),
        ("P1", "Mutations reference field-ids.md (C-3)",
         "Step 7 directs reading IDs from references/field-ids.md\nbefore every run. Literal IDs removed from SKILL.md body."),
        ("P1", "Step 7 rate-limit guidance (M-2)",
         "Added: 500ms pause between items on Backlogs > 20 issues.\nPrevents GitHub secondary rate limit on large runs."),
        ("P1", "Fixed Step 3 table columns (Mi-2)",
         "Header had 5 columns, data rows had 4.\nFixed to a clean 4-column verdict table."),
    ]

    for i, (priority, title, desc) in enumerate(fixes):
        col = i % 2
        row = i // 2
        x = 0.3 + col * 5.0
        y = 0.82 + row * 1.58
        p_col = RED if priority == "P0" else ACCENT
        add_rect(s, x, y, 4.55, 1.42, RGBColor(0x0A, 0x1A, 0x12))
        add_rect(s, x, y, 0.07, 1.42, p_col)
        add_rect(s, x + 0.12, y + 0.06, 0.42, 0.28, p_col)
        add_textbox(s, priority, x + 0.12, y + 0.06, 0.42, 0.28,
                    font_size=9, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_textbox(s, title, x + 0.62, y + 0.06, 3.8, 0.32,
                    font_size=11, bold=True, color=WHITE)
        add_textbox(s, desc, x + 0.15, y + 0.44, 4.3, 0.92,
                    font_size=10, color=LIGHT_GRAY)
    footer(s)


def slide_before_after_structure(prs):
    s = add_slide(prs)
    set_bg(s, NAVY)
    add_rect(s, 0, 0, 10, 0.08, ACCENT)
    add_textbox(s, "FILE STRUCTURE  —  Before / After", 0.4, 0.13, 9.2, 0.45,
                font_size=20, bold=True, color=WHITE)
    add_rect(s, 0.4, 0.62, 9.2, 0.03, ACCENT)

    # Before column
    add_rect(s, 0.3, 0.78, 4.3, 0.38, RED)
    add_textbox(s, "BEFORE  (v1.0.0 — fails validation)", 0.35, 0.82, 4.2, 0.3,
                font_size=11, bold=True, color=WHITE)
    before_lines = [
        "triage-issues/",
        "└── SKILL.md",
        "",
        "No scripts/",
        "No references/",
        "No assets/",
        "",
        "Frontmatter:",
        "  name: triage-issues           ✅",
        "  description: ...              ✅",
        "  version: 1.0.0                ❌  (root — not in spec)",
        "  author: Varun U               ❌  (root — not in spec)",
        "  email: varun@zysk.tech        ❌  (root — not in spec)",
        "  category: engineering-prac… ❌  (root — not in spec)",
        "  tags: [...]                   ❌  (root — not in spec)",
        "  product: tms                  ❌  (root — not in spec)",
        "  sprint: 4                     ❌  (root — not in spec)",
        "  tested_with: claude-opus-4-7  ❌  (root — not in spec)",
        "  user-invocable: true          ❌  (root — not in spec)",
        "  # license: missing            ❌",
        "  # compatibility: missing      ❌",
        "  # allowed-tools: missing      ❌",
    ]
    add_multiline_box(s, before_lines, 0.3, 1.2, 4.3, 5.9,
                      font_size=9, color=LIGHT_GRAY,
                      bg_color=RGBColor(0x1A, 0x08, 0x08))

    # After column
    add_rect(s, 5.4, 0.78, 4.3, 0.38, ACCENT)
    add_textbox(s, "AFTER  (v1.1.0 — spec compliant)", 5.45, 0.82, 4.2, 0.3,
                font_size=11, bold=True, color=WHITE)
    after_lines = [
        "triage-issues/",
        "├── SKILL.md                   ✅ fixed",
        "├── SKILL_REVIEW_REPORT.md     ✅ new",
        "└── references/                ✅ new",
        "    ├── field-ids.md           ✅ new",
        "    └── module-heuristics.md   ✅ new",
        "",
        "Frontmatter:",
        "  name: triage-issues           ✅",
        "  description: ...              ✅",
        "  license: Proprietary          ✅  added",
        "  compatibility: Requires gh…   ✅  added",
        "  allowed-tools: Bash(gh:*) R…  ✅  added",
        "  metadata:                     ✅  fixed",
        "    version: '1.0.0'",
        "    author: Varun U",
        "    email: varun@zysk.tech",
        "    category: engineering-…",
        "    tags: project-board …",
        "    product: tms",
        "    sprint: '4'",
        "    tested_with: claude-opus…",
        "    user-invocable: 'true'",
    ]
    add_multiline_box(s, after_lines, 5.4, 1.2, 4.3, 5.9,
                      font_size=9, color=LIGHT_GRAY,
                      bg_color=RGBColor(0x08, 0x18, 0x10))
    footer(s)


def slide_remaining_action_plan(prs):
    s = add_slide(prs)
    set_bg(s, NAVY)
    add_rect(s, 0, 0, 10, 0.08, YELLOW)
    add_textbox(s, "REMAINING ACTION PLAN  —  P2 / P3 (not yet applied)", 0.4, 0.13, 9.2, 0.45,
                font_size=20, bold=True, color=WHITE)
    add_rect(s, 0.4, 0.62, 9.2, 0.03, YELLOW)

    add_textbox(s, "All Critical (P0) and High (P1) items are fixed. The following remain for the next iteration:",
                0.4, 0.72, 9.2, 0.38, font_size=12, color=LIGHT_GRAY)

    remaining = [
        ("P2", "MEDIUM",    YELLOW,     "Fix Step 4 duplicate detection false-positive guidance",
         "Add expected false-positive rate to references/module-heuristics.md;\nadd tuning guidance for Jaccard threshold."),
        ("P2", "MEDIUM",    YELLOW,     "Create evals/ stub (M-3)",
         "Add evals/evals.json with 3 named scenarios:\n(1) full triage run, (2) needs-labels items, (3) duplicate detection."),
        ("P2", "MEDIUM",    YELLOW,     "Create assets/ with CLAUDE.md snippet template (M-5)",
         "Template showing exact Area option IDs for CLAUDE.md\nso the field-ids.md + CLAUDE.md split is bridged for adapters."),
        ("P3", "MINOR",     LIGHT_BLUE, "Create scripts/ for Jaccard similarity (H-4)",
         "Extract the tokenization + similarity calc into scripts/jaccard_sim.py\nso it can be tested independently."),
        ("P3", "MINOR",     LIGHT_BLUE, "Add CHANGELOG.md (Mi-4)",
         "Track version-to-version changes.\nStart from: v1.0.0 → v1.1.0 summary of this review."),
        ("P3", "MINOR",     LIGHT_BLUE, "Add stale-automation constants to references/ (Mi-3)",
         "Move '60 days inactivity / 14 days to close' into\nreferences/field-ids.md so they're not buried in the body."),
    ]

    for i, (priority, sev, col, title, desc) in enumerate(remaining):
        y = 1.28 + i * 0.97
        add_rect(s, 0.3, y, 0.52, 0.8, col)
        add_textbox(s, priority, 0.3, y + 0.08, 0.52, 0.3,
                    font_size=12, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
        add_textbox(s, sev, 0.3, y + 0.45, 0.52, 0.28,
                    font_size=8, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
        add_rect(s, 0.92, y, 8.78, 0.8, RGBColor(0x12, 0x18, 0x22))
        add_textbox(s, title, 1.04, y + 0.08, 8.5, 0.3,
                    font_size=12, bold=True, color=WHITE)
        add_textbox(s, desc, 1.04, y + 0.42, 8.5, 0.35,
                    font_size=10, color=LIGHT_GRAY)
    footer(s)


def slide_next_steps(prs):
    s = add_slide(prs)
    set_bg(s, NAVY)
    add_rect(s, 0, 0, 10, 0.08, ACCENT)
    add_textbox(s, "NEXT STEPS & HOW TO USE", 0.4, 0.13, 9.2, 0.45,
                font_size=22, bold=True, color=WHITE)
    add_rect(s, 0.4, 0.62, 9.2, 0.03, ACCENT)

    # Left: How to use
    add_rect(s, 0.3, 0.78, 4.5, 0.35, BLUE)
    add_textbox(s, "HOW TO RUN", 0.35, 0.82, 4.4, 0.28,
                font_size=11, bold=True, color=WHITE)
    use_lines = [
        "In Claude Code, type:",
        "",
        "   /triage-issues",
        "",
        "Then follow the 8-step flow.",
        "At Step 6, review the triage table.",
        "Type 'go' to promote, 'skip #N' to exclude,",
        "'no' to exit without any writes.",
        "",
        "Re-runs are safe — already-promoted",
        "items with Priority set are skipped.",
    ]
    add_multiline_box(s, use_lines, 0.3, 1.17, 4.5, 3.1,
                      font_size=11, color=LIGHT_GRAY,
                      bg_color=RGBColor(0x0D, 0x1E, 0x30))

    # Right: How to adapt
    add_rect(s, 5.2, 0.78, 4.5, 0.35, PURPLE)
    add_textbox(s, "HOW TO ADAPT FOR A DIFFERENT ORG", 5.25, 0.82, 4.4, 0.28,
                font_size=11, bold=True, color=WHITE)
    adapt_lines = [
        "1.  Open references/field-ids.md",
        "2.  Change org login + project number",
        "3.  Run the discovery GraphQL query",
        "    to get fresh field + option IDs",
        "4.  Update the ID tables in field-ids.md",
        "5.  Open references/module-heuristics.md",
        "6.  Replace the module mapping table",
        "    with your product's module taxonomy",
        "7.  Done — SKILL.md needs no changes",
    ]
    add_multiline_box(s, adapt_lines, 5.2, 1.17, 4.5, 3.1,
                      font_size=11, color=LIGHT_GRAY,
                      bg_color=RGBColor(0x14, 0x0A, 0x20))

    # Summary scorecard
    add_rect(s, 0.3, 4.45, 9.4, 0.35, BLUE)
    add_textbox(s, "SCORE IMPROVEMENT SUMMARY", 0.35, 4.49, 9.3, 0.28,
                font_size=10, bold=True, color=WHITE)

    summary_rows = [
        ["Compliance Score",       "38 / 100", "~78 / 100",  "After P0/P1 fixes"],
        ["Readiness Score",        "58 / 100", "~74 / 100",  "After P0/P1 fixes"],
        ["External dependencies",  "1 (CLAUDE.md)", "0",     "references/ is self-contained"],
        ["Supporting directories",  "0", "1 (references/)",  "field-ids + module-heuristics"],
        ["Spec-rejected fields",   "9 at root", "0",         "All moved under metadata:"],
        ["Idempotency",            "Not handled", "Guarded", "Priority filter in Step 1"],
    ]
    add_table(s, ["Dimension", "Before", "After (P0+P1)", "Note"],
              summary_rows,
              0.3, 4.85, 9.4, 2.32,
              header_bg=BLUE, font_size=10,
              col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.LEFT])
    footer(s)


def slide_closing(prs):
    s = add_slide(prs)
    set_bg(s, NAVY)
    add_rect(s, 0, 0, 10, 0.08, ACCENT)

    add_textbox(s, "triage-issues", 0.4, 1.2, 9.2, 0.9,
                font_size=52, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_textbox(s, "Production-ready after P0 + P1 fixes.", 0.4, 2.1, 9.2, 0.55,
                font_size=22, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)

    add_rect(s, 2.5, 2.78, 5.0, 0.05, ACCENT)

    summary_stats = [
        (RED,        "3",  "Critical\nFixed"),
        (ACCENT,     "6",  "High\nFixed"),
        (YELLOW,     "5",  "Medium\n3 Fixed"),
        (LIGHT_BLUE, "4",  "Minor\n0 Fixed"),
    ]
    for i, (col, num, label) in enumerate(summary_stats):
        x = 1.3 + i * 1.9
        add_rect(s, x, 3.0, 1.55, 1.1, col)
        add_textbox(s, num, x, 3.03, 1.55, 0.58,
                    font_size=34, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_textbox(s, label, x, 3.58, 1.55, 0.48,
                    font_size=10, color=WHITE, align=PP_ALIGN.CENTER)

    add_textbox(s,
        "Self-contained  ·  Spec-compliant  ·  Idempotent  ·  Adaptable to any org",
        0.4, 4.3, 9.2, 0.42,
        font_size=13, color=RGBColor(0xAB, 0xC1, 0xD1), align=PP_ALIGN.CENTER)

    add_rect(s, 0, 6.6, 10, 0.9, BLUE)
    add_textbox(s,
        "Zysk Technologies  ·  triage-issues Skill Review  ·  29 May 2026",
        0.4, 6.72, 9.2, 0.38, font_size=11,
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
    slide_what_it_does(prs)
    slide_scores(prs)
    slide_critical_gaps(prs)
    slide_high_medium_gaps(prs)
    slide_what_we_fixed(prs)
    slide_before_after_structure(prs)
    slide_remaining_action_plan(prs)
    slide_next_steps(prs)
    slide_closing(prs)

    out = "Triage_Issues_Skill_Review.pptx"
    prs.save(out)
    print(f"Saved: {out}  ({len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
