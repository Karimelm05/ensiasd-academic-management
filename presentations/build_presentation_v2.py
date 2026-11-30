"""Build the v2 presentation without touching G1's deck.

Usage:
    python presentations/build_presentation_v2.py

The script writes ``presentations/presentation_v2.pptx`` and embeds the
occupancy heatmap from ``presentations/assets/`` when it is available.
"""

from __future__ import annotations

import os
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "presentation_v2.pptx"
HEATMAP = HERE / "assets" / "occupancy_heatmap.png"

# =====================================================================
# NUMBERS TABLE: the only place to edit when the final run changes them.
# Measured on main at ffa1b06 (2026-11-30): pytest --cov=app
# =====================================================================
N = {
    "tests_passed": 93,
    "tests_skipped": 1,
    "empty_tests": 4,  # passing G1 placeholders (body is only `pass`)
    "coverage_pct": 43,  # coverage of app/
    "validator_tests": 10,  # tests/test_validators.py
    "validator_subtests": 19,
    "validation_api_tests": 20,  # tests/test_validation_api.py
    "dead_files": 7,
    "dead_lines": "1,911",
    "prints_before": 84,
    "prints_after": 0,
}
# Set to True once the pull request is merged: slides only claim merged work.
README_MERGED = True  # PR #3
LEGACY_DOCS_MERGED = True  # PR #4
DOCS_DONE = [text for merged, text in ((README_MERGED, "Linux-first README"),
                                       (LEGACY_DOCS_MERGED, "G1 phase docs archived")) if merged]
# =====================================================================

NAVY = RGBColor(0x0B, 0x25, 0x45)
TEAL = RGBColor(0x1B, 0x99, 0x8B)
ORANGE = RGBColor(0xF4, 0xA2, 0x61)
BG = RGBColor(0xF7, 0xF9, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEXT = RGBColor(0x1B, 0x2A, 0x3A)
MUTED = RGBColor(0x5B, 0x6B, 0x7C)
LIGHT_LINE = RGBColor(0xD8, 0xE0, 0xE8)
SOFT_TEAL = RGBColor(0xE6, 0xF4, 0xF1)
SOFT_ORANGE = RGBColor(0xFD, 0xF0, 0xE6)

FONT = "Calibri"
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def _set_bg(slide, color: RGBColor = BG) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_text(
    slide,
    text: str,
    left,
    top,
    width,
    height,
    *,
    size: int = 18,
    bold: bool = False,
    color: RGBColor = TEXT,
    align=PP_ALIGN.LEFT,
    anchor=MSO_ANCHOR.TOP,
    font: str = FONT,
):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    run = paragraph.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return box


def _add_bullets(
    slide,
    items: list[str],
    left,
    top,
    width,
    height,
    *,
    size: int = 17,
    color: RGBColor = TEXT,
    space_after: int = 8,
):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    for index, item in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.space_after = Pt(space_after)
        paragraph.line_spacing = 1.05
        if item.startswith("  - "):
            paragraph.level = 1
            prefix = "– "
            text = item[4:]
            font_size = size - 2
            font_color = MUTED
        else:
            prefix = "• "
            text = item
            font_size = size
            font_color = color
        run = paragraph.add_run()
        run.text = prefix + text
        run.font.name = FONT
        run.font.size = Pt(font_size)
        run.font.color.rgb = font_color
    return box


def _header(slide, title: str, kicker: str | None = None) -> None:
    _set_bg(slide)
    band = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, Inches(1.18))
    band.fill.solid()
    band.fill.fore_color.rgb = NAVY
    band.line.fill.background()

    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(1.18), SLIDE_W, Inches(0.06))
    accent.fill.solid()
    accent.fill.fore_color.rgb = TEAL
    accent.line.fill.background()

    _add_text(slide, title, Inches(0.55), Inches(0.22), Inches(12.2), Inches(0.75),
              size=28, bold=True, color=WHITE)
    if kicker:
        _add_text(slide, kicker, Inches(0.58), Inches(0.82), Inches(12.0), Inches(0.3),
                  size=12, color=RGBColor(0xBF, 0xD4, 0xE6))


def _footer(slide, number: int, note: str = "ENSIASD Academic Management · v2 · based on the G1 project") -> None:
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(7.02), Inches(12.2), Inches(0.01))
    line.fill.solid()
    line.fill.fore_color.rgb = LIGHT_LINE
    line.line.fill.background()
    _add_text(slide, note, Inches(0.55), Inches(7.08), Inches(10.8), Inches(0.25),
              size=9, color=MUTED)
    _add_text(slide, str(number), Inches(12.2), Inches(7.08), Inches(0.55), Inches(0.25),
              size=9, color=MUTED, align=PP_ALIGN.RIGHT)


def _card(slide, left, top, width, height, title: str, body: str, accent: RGBColor = TEAL,
          fill: RGBColor = WHITE) -> None:
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = LIGHT_LINE
    shape.line.width = Pt(1)
    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, Inches(0.07))
    strip.fill.solid()
    strip.fill.fore_color.rgb = accent
    strip.line.fill.background()
    _add_text(slide, title, left + Inches(0.18), top + Inches(0.16), width - Inches(0.36),
              Inches(0.35), size=14, bold=True, color=NAVY)
    _add_text(slide, body, left + Inches(0.18), top + Inches(0.52), width - Inches(0.36),
              height - Inches(0.62), size=11, color=TEXT)


def _title_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(slide, NAVY)

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.75), Inches(1.05), Inches(0.12), Inches(2.45))
    bar.fill.solid()
    bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()

    _add_text(slide, "ENSIASD Academic Management System", Inches(1.05), Inches(1.0),
              Inches(11.3), Inches(1.1), size=38, bold=True, color=WHITE)
    _add_text(slide, "v2 improvements: security, reliability, analytics", Inches(1.08), Inches(2.05),
              Inches(11.2), Inches(0.55), size=22, color=RGBColor(0xD6, 0xE6, 0xF2))
    _add_text(slide, "Based on the G1 team's project", Inches(1.08), Inches(2.75),
              Inches(8.5), Inches(0.45), size=17, bold=True, color=ORANGE)

    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.05), Inches(3.55),
                                  Inches(7.9), Inches(0.55))
    pill.fill.solid()
    pill.fill.fore_color.rgb = RGBColor(0x14, 0x36, 0x5C)
    pill.line.color.rgb = TEAL
    _add_text(slide, "Audit · fixes · tests · analytics · documentation", Inches(1.22), Inches(3.66),
              Inches(7.6), Inches(0.3), size=12, color=WHITE)

    _add_text(slide, "Mostafa  ·  Karim  ·  Yahya", Inches(1.08), Inches(5.55),
              Inches(8.0), Inches(0.4), size=18, bold=True, color=WHITE)
    _add_text(slide, "M237 — Python Programming · 2026", Inches(1.08), Inches(5.95),
              Inches(8.0), Inches(0.35), size=13, color=RGBColor(0xBF, 0xD4, 0xE6))
    _add_text(slide, "The starting code and its history are credited to the G1 team (tag v1-g1-original).",
              Inches(1.08), Inches(6.65), Inches(11.2), Inches(0.35), size=10,
              color=RGBColor(0x8F, 0xA9, 0xC0))


def _contexte_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _header(slide, "Context: a complete system, three roles",
            "What the G1 project does, and what we found")

    _add_text(slide, "The G1 project", Inches(0.65), Inches(1.55), Inches(5.8), Inches(0.4),
              size=17, bold=True, color=TEAL)
    _add_bullets(slide, [
        "Academic resources: departments, majors, modules, elements.",
        "Assignment of professors, rooms and sessions.",
        "Timetable generation with OR-Tools CP-SAT.",
        "Three interfaces: administrator, professor, student.",
    ], Inches(0.65), Inches(2.0), Inches(5.9), Inches(3.6), size=15)

    _add_text(slide, "Our starting point", Inches(6.95), Inches(1.55), Inches(5.8), Inches(0.4),
              size=17, bold=True, color=ORANGE)
    _add_bullets(slide, [
        "A working prototype, but no API authentication.",
        "No automated test suite that runs without MySQL.",
        "Input validation limited to field presence.",
        "Documentation claiming “production ready” without proof.",
    ], Inches(6.95), Inches(2.0), Inches(5.8), Inches(3.6), size=15)

    role_cards = [
        ("Admin", "Resources, generation, conflicts, analytics."),
        ("Professor", "Timetable, workload, availability."),
        ("Student", "Timetable of their major."),
    ]
    x = Inches(0.65)
    for title, body in role_cards:
        _card(slide, x, Inches(4.45), Inches(3.85), Inches(1.35), title, body, accent=TEAL)
        x += Inches(4.15)

    _add_text(slide, "Stack: Flask 3 · SQLAlchemy 2 · MySQL/MariaDB · OR-Tools  |  Next.js 16 · React 19 · TypeScript",
              Inches(0.65), Inches(6.25), Inches(12.1), Inches(0.35), size=11, color=MUTED)
    _footer(slide, 2)


def _demarche_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _header(slide, "Our method: audit, fix, prove",
            "A traceable method: one branch and one pull request per change")

    steps = [
        ("1. Audit", "Read the G1 code and check each bug in the source."),
        ("2. Tasks", "Turn each problem into a task with a clear scope."),
        ("3. Branches", "One branch and one pull request per change."),
        ("4. Tests", "pytest on in-memory SQLite, against regressions."),
        ("5. Docs", "OUR_IMPROVEMENTS.md: what, why, who."),
    ]
    x = Inches(0.55)
    for index, (title, body) in enumerate(steps):
        _card(slide, x, Inches(1.65), Inches(2.35), Inches(1.55), title, body,
              accent=TEAL if index % 2 == 0 else ORANGE)
        x += Inches(2.48)

    _add_bullets(slide, [
        "Authentication, CORS, validation, conflicts and analytics come with tests.",
        "The test suite runs without MySQL.",
        "G1's work stays credited: nothing of theirs is presented as ours.",
        "Our changes are listed in docs/OUR_IMPROVEMENTS.md.",
    ], Inches(0.7), Inches(3.65), Inches(12.0), Inches(2.5), size=16)
    _footer(slide, 3)


def _audit_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _header(slide, "Audit: the problems that matter",
            "Prioritized by impact: security, reliability, features, quality")

    cards = [
        ("Security", "No authentication, open CORS, public default SECRET_KEY.", ORANGE),
        ("Conflicts", "resolve_conflict defined twice; status 'resolved' not in the enum.", ORANGE),
        ("Validation", "Only field presence was checked: not emails, capacities or dates.", TEAL),
        ("Reliability", "No pytest setup, print() logging, generation errors partly handled.", TEAL),
        ("Dead code", "Old solver, debug scripts, backup file.", TEAL),
        ("Documentation", "Unverified “production ready” claims; Windows-oriented README.", TEAL),
    ]
    positions = [
        (Inches(0.55), Inches(1.55)), (Inches(4.55), Inches(1.55)), (Inches(8.55), Inches(1.55)),
        (Inches(0.55), Inches(3.55)), (Inches(4.55), Inches(3.55)), (Inches(8.55), Inches(3.55)),
    ]
    for (title, body, accent), (left, top) in zip(cards, positions):
        _card(slide, left, top, Inches(3.75), Inches(1.65), title, body, accent=accent)

    _add_text(slide, "Checked in the G1 code: resolve_conflict at lines 420 and 657; status 'resolved' at lines 438, 449, 455, 461, 507, 521.",
              Inches(0.65), Inches(5.55), Inches(12.0), Inches(0.45), size=11, color=MUTED)
    _add_text(slide, "Original code: tag v1-g1-original. Our fixes are in the pull requests.",
              Inches(0.65), Inches(6.05), Inches(12.0), Inches(0.35), size=11, color=MUTED)
    _footer(slide, 4)


def _securite_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _header(slide, "Security: token, roles, CORS", "Team: Karim, Yahya, Mostafa")

    _add_text(slide, "What changed", Inches(0.65), Inches(1.55), Inches(5.7), Inches(0.4),
              size=17, bold=True, color=TEAL)
    _add_bullets(slide, [
        "Login → signed token (itsdangerous), valid 8 hours.",
        "Authorization: Bearer <token> on protected routes.",
        "Admin / professor / student roles; writes are admin only.",
        "CORS limited to configured origins; SECRET_KEY required.",
        "Frontend sends the token; a 401 logs the user out.",
    ], Inches(0.65), Inches(2.0), Inches(5.9), Inches(3.8), size=15)

    _card(slide, Inches(6.95), Inches(1.75), Inches(5.75), Inches(1.55),
          "Before", "POST /auth/login returned the user, with no token or session. Every route was open.",
          accent=ORANGE, fill=SOFT_ORANGE)
    _card(slide, Inches(6.95), Inches(3.55), Inches(5.75), Inches(1.55),
          "After", "Signed token, before_request hook, role checks, 401/403 tests and restricted CORS.",
          accent=TEAL, fill=SOFT_TEAL)
    _add_text(slide, "The token is the only proof of identity: protected routes reject calls without it.",
              Inches(6.95), Inches(5.35), Inches(5.75), Inches(0.6), size=12, color=MUTED)
    _footer(slide, 5)


def _fiabilite_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _header(slide, "Reliability: tests, logs, cleanup", "Team: Karim, Yahya, Mostafa")

    _add_bullets(slide, [
        "pytest + conftest.py: in-memory SQLite, no email sent.",
        "Tests for auth, CORS, validation, conflicts, analytics.",
        "Failed generation: status='failed', error_message, completed_at.",
        "print() replaced by logging in the solver.",
        f"{N['dead_files']} dead files removed: old solver, debug scripts, backup.",
    ], Inches(0.65), Inches(1.55), Inches(7.1), Inches(4.2), size=15)

    _card(slide, Inches(8.15), Inches(1.65), Inches(4.55), Inches(1.35),
          "Before", "1 unittest file needing MySQL, plus manual scripts.",
          accent=ORANGE, fill=SOFT_ORANGE)
    _card(slide, Inches(8.15), Inches(3.2), Inches(4.55), Inches(1.35),
          "After", f"One pytest command: {N['tests_passed']} passed*, {N['tests_skipped']} skipped.",
          accent=TEAL, fill=SOFT_TEAL)
    _add_text(slide, "Goal: see regressions before the demo, not during it.",
              Inches(8.15), Inches(4.85), Inches(4.55), Inches(0.55), size=12, color=MUTED)
    _add_text(slide, f"* {N['empty_tests']} of the passing tests are empty placeholders inherited from G1",
              Inches(0.65), Inches(6.62), Inches(12.0), Inches(0.3), size=10, color=MUTED)
    _footer(slide, 6)


def _corrections_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _header(slide, "Functional fixes: conflicts and validation", "Team: Karim, Yahya, Mostafa")

    _add_text(slide, "Conflicts", Inches(0.65), Inches(1.5), Inches(5.9), Inches(0.35),
              size=17, bold=True, color=ORANGE)
    _add_bullets(slide, [
        "Before: resolve_conflict at line 420, again at 657: the second wins.",
        "Before: the chosen strategy was therefore never applied.",
        "Before: status 'resolved' is not in the database enum.",
        "After: one function, strategies applied, valid statuses.",
        "After: 'pending' filter, 400 on empty body, failures recorded.",
    ], Inches(0.65), Inches(1.95), Inches(5.9), Inches(4.0), size=14)

    _add_text(slide, "Validation", Inches(6.95), Inches(1.5), Inches(5.8), Inches(0.35),
              size=17, bold=True, color=TEAL)
    _add_bullets(slide, [
        "Before: only field presence was checked ('name' in data).",
        "After: validators.py: email, positive integer, date range.",
        "4 controllers: student, professor, classroom, academic session.",
        "400 {\"error\": \"...\"}; the frontend already reads data.error.",
        f"Tests: {N['validator_tests']} unit tests ({N['validator_subtests']} sub-tests) "
        f"and {N['validation_api_tests']} API tests.",
    ], Inches(6.95), Inches(1.95), Inches(5.8), Inches(4.0), size=14)
    _footer(slide, 7)


def _analytique_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _header(slide, "Analytics: measuring timetable quality", "Team: Karim, Yahya, Mostafa")

    _add_bullets(slide, [
        "GET /api/v1/analytics/overview (admin).",
        "pandas: scheduled vs assigned hours, session types, occupancy.",
        "Score = 100 × (1 − (0.6·min(G,1) + 0.4·W)).",
        "  - G = gap hours / session hours (gaps ≥ 1 h, lunch excluded).",
        "  - W = mean unused room capacity in lectures.",
        "scripts/make_heatmap.py draws the heatmap from the database.",
    ], Inches(0.55), Inches(1.55), Inches(6.3), Inches(4.6), size=14)

    if HEATMAP.exists():
        pic = slide.shapes.add_picture(str(HEATMAP), Inches(7.0), Inches(1.65), width=Inches(5.75))
        _add_text(slide, "Room occupancy (hours): synthetic example data, not a real timetable.",
                  Inches(7.0), pic.top + pic.height + Inches(0.08), Inches(5.75), Inches(0.35),
                  size=10, color=MUTED)
    else:
        _card(slide, Inches(7.0), Inches(1.65), Inches(5.75), Inches(4.4),
              "Heatmap", "Image missing: run presentations/assets/make_demo_heatmap.py.", accent=TEAL)
    _footer(slide, 8)


def _resultats_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _header(slide, "Results in numbers", "Before / after, measured in the repository")

    rows = [
        ("Indicator", "Before (G1)", "After (v2)"),
        ("API authentication", "none", "signed token + roles"),
        ("Automated tests", "1 unittest file (MySQL) + manual scripts",
         f"{N['tests_passed']} passed ({N['empty_tests']} empty G1 placeholders), {N['tests_skipped']} skipped"),
        ("Coverage of app/", "not measured", f"{N['coverage_pct']}%"),
        ("Dead files", f"{N['dead_files']} ({N['dead_lines']} lines)", "removed"),
        ("print() in the solver", str(N["prints_before"]), str(N["prints_after"])),
        ("Input validation", "presence only", "email, capacity, dates → 400"),
        ("Conflicts", "invalid status, strategy ignored", "valid statuses, strategies applied"),
        ("Timetable quality", "not measured", "score + heatmap"),
    ]
    if DOCS_DONE:
        rows.append(("Documentation", "Windows-oriented README", ", ".join(DOCS_DONE)))
    table_shape = slide.shapes.add_table(len(rows), 3, Inches(0.55), Inches(1.55),
                                         Inches(12.2), Inches(4.85))
    table = table_shape.table
    table.columns[0].width = Inches(3.2)
    table.columns[1].width = Inches(4.4)
    table.columns[2].width = Inches(4.6)

    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.text = ""
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = NAVY
            elif r % 2 == 0:
                cell.fill.fore_color.rgb = RGBColor(0xEF, 0xF4, 0xF8)
            else:
                cell.fill.fore_color.rgb = WHITE
            paragraph = cell.text_frame.paragraphs[0]
            run = paragraph.add_run()
            run.text = value
            run.font.name = FONT
            run.font.size = Pt(11 if r else 12)
            run.font.bold = r == 0
            run.font.color.rgb = WHITE if r == 0 else TEXT

    _add_text(slide, "Tests and coverage: pytest with pytest-cov on in-memory SQLite.",
              Inches(0.6), Inches(6.55), Inches(12.1), Inches(0.3), size=10, color=MUTED)
    _footer(slide, 9)


def _perspectives_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _header(slide, "Outlook: going further", "Not implemented: ideas for later")

    _card(slide, Inches(0.55), Inches(1.55), Inches(3.95), Inches(3.3),
          "Weighted CP-SAT objective",
          "Minimize Z = w1·Gaps + w2·Discomfort + w3·Waste with model.Minimize(...). "
          "Today the solver only maximizes the number of placed sessions. The efficiency "
          "score can measure the result.", accent=TEAL)
    _card(slide, Inches(4.7), Inches(1.55), Inches(3.95), Inches(3.3),
          "Infeasibility diagnosis",
          "Find the constraints that contradict each other and guide the administrator "
          "instead of returning an opaque failure.", accent=ORANGE)
    _card(slide, Inches(8.85), Inches(1.55), Inches(3.95), Inches(3.3),
          "Smart rescheduling",
          "Freeze almost all sessions and move only those affected by a change, "
          "without regenerating everything.", accent=TEAL)

    _add_text(slide, "Generation already runs in a background thread; progress reporting would be the next improvement.",
              Inches(0.65), Inches(5.2), Inches(12.0), Inches(0.55), size=14, color=TEXT)
    _add_text(slide, "These ideas go beyond the course: documented, not implemented.",
              Inches(0.65), Inches(5.85), Inches(12.0), Inches(0.4), size=13, bold=True, color=ORANGE)
    _footer(slide, 10)


def _conclusion_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _header(slide, "Conclusion", "What changes, and what we demonstrate")

    _add_text(slide, "What changes", Inches(0.65), Inches(1.55), Inches(5.8), Inches(0.4),
              size=17, bold=True, color=TEAL)
    changes = [
        "Security: token, roles, CORS, SECRET_KEY.",
        "Reliability: pytest, logs, cleanup, failures recorded.",
        "Features: conflicts resolved, input validated.",
        "Analytics: hours, occupancy, score, heatmap.",
    ]
    if DOCS_DONE:
        changes.append(f"Documentation: {', '.join(DOCS_DONE)}.")
    _add_bullets(slide, changes, Inches(0.65), Inches(2.0), Inches(5.9), Inches(3.8), size=15)

    _add_text(slide, "Demo", Inches(6.95), Inches(1.55), Inches(5.8), Inches(0.4),
              size=17, bold=True, color=ORANGE)
    _add_bullets(slide, [
        "Admin login and a protected call.",
        "Timetable generation.",
        "Resolving a conflict (change_room).",
        "GET /analytics/overview + heatmap.",
    ], Inches(6.95), Inches(2.0), Inches(5.8), Inches(2.8), size=15)

    badges = [
        (N["tests_passed"], "tests passing"),
        (f"{N['coverage_pct']}%", "coverage"),
        ("1", "analytics endpoint"),
        (N["dead_files"], "dead files removed"),
    ]
    x = Inches(0.65)
    for value, label in badges:
        badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(4.45),
                                       Inches(2.9), Inches(0.75))
        badge.fill.solid()
        badge.fill.fore_color.rgb = SOFT_TEAL
        badge.line.color.rgb = TEAL
        _add_text(slide, f"{value} {label}", x + Inches(0.12), Inches(4.56),
                  Inches(2.66), Inches(0.45), size=14, bold=True, color=NAVY,
                  align=PP_ALIGN.CENTER)
        x += Inches(3.0)

    _add_bullets(slide, [
        "Limitation. Demo data inherited from G1: seeded professor types, assignments and timetable are "
        "not realistic (workload shows 200-600%, and the seeded timetable double-books some professors). "
        "In the seeders we only changed schedule status values and one printed login; the workload figures "
        "and the heatmap are shown as example data, not as results.",
    ], Inches(0.65), Inches(5.35), Inches(6.1), Inches(0.9), size=11, color=MUTED, space_after=0)
    _add_text(slide, "Thank you. Questions?", Inches(6.95), Inches(5.55), Inches(5.8), Inches(0.5),
              size=26, bold=True, color=NAVY)
    _add_text(slide, "Based on the G1 team's project (tag v1-g1-original).",
              Inches(0.65), Inches(6.35), Inches(12.0), Inches(0.35), size=11, color=MUTED)
    _footer(slide, 11)


def build() -> Path:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    _title_slide(prs)
    _contexte_slide(prs)
    _demarche_slide(prs)
    _audit_slide(prs)
    _securite_slide(prs)
    _fiabilite_slide(prs)
    _corrections_slide(prs)
    _analytique_slide(prs)
    _resultats_slide(prs)
    _perspectives_slide(prs)
    _conclusion_slide(prs)

    prs.save(OUTPUT)
    return OUTPUT


if __name__ == "__main__":
    path = build()
    print(f"Presentation written to: {path}")
    print(f"Slides: {len(Presentation(path).slides)}")
