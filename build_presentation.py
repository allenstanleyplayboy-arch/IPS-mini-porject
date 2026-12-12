"""
Build a 10-Slide PowerPoint Presentation for Campus Transit Flow
=================================================================
Generates `Campus_Transit_Flow_Presentation.pptx` using `python-pptx`
in a cohesive Black, Blue, Orange, and Warm Brown theme.

Usage:
    python build_presentation.py
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Tuple

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


# ---------------------------------------------------------------------------
# Color Palette (Black, Blue, Orange, Warm Brown)
# ---------------------------------------------------------------------------
BG_BLACK = RGBColor(0x07, 0x09, 0x0E)
CARD_DARK = RGBColor(0x10, 0x14, 0x1E)
CARD_ELEVATED = RGBColor(0x16, 0x1C, 0x2A)
BORDER_SLATE = RGBColor(0x27, 0x31, 0x47)
BORDER_BROWN = RGBColor(0x6B, 0x44, 0x2A)

BLUE = RGBColor(0x25, 0x63, 0xEB)
BLUE_LIGHT = RGBColor(0x60, 0xA5, 0xFA)
ORANGE = RGBColor(0xF9, 0x73, 0x16)
ORANGE_LIGHT = RGBColor(0xFD, 0xBA, 0x74)
BROWN = RGBColor(0x8B, 0x5A, 0x2B)
BROWN_LIGHT = RGBColor(0xD6, 0xA4, 0x77)
GREEN = RGBColor(0x22, 0xC5, 0x5E)

TEXT_WHITE = RGBColor(0xF8, 0xFA, 0xFC)
TEXT_MUTED = RGBColor(0x94, 0xA3, 0xB8)

FONT_HEADING = "Segoe UI"
FONT_BODY = "Segoe UI"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


# ---------------------------------------------------------------------------
# Layout Helpers
# ---------------------------------------------------------------------------


def apply_black_background(slide) -> None:
    """Set solid obsidian black slide background."""
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = BG_BLACK


def add_header_chrome(slide, slide_num: int, eyebrow: str, title: str) -> None:
    """Add consistent top accent bar, eyebrow label, slide title, and footer."""
    # Top tricolor accent bar (Brown -> Blue -> Orange)
    for idx, color in enumerate((BROWN, BLUE, ORANGE)):
        bar = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(idx * 4.444),
            Inches(0),
            Inches(4.445),
            Inches(0.08),
        )
        bar.fill.solid()
        bar.fill.fore_color.rgb = color
        bar.line.fill.background()

    # Eyebrow
    tb_eye = slide.shapes.add_textbox(Inches(0.65), Inches(0.32), Inches(10.5), Inches(0.3))
    tf_eye = tb_eye.text_frame
    tf_eye.word_wrap = True
    tf_eye.margin_left = tf_eye.margin_top = 0
    p_eye = tf_eye.paragraphs[0]
    p_eye.text = eyebrow.upper()
    p_eye.font.name = FONT_HEADING
    p_eye.font.size = Pt(11)
    p_eye.font.bold = True
    p_eye.font.color.rgb = ORANGE

    # Slide Title
    tb_title = slide.shapes.add_textbox(Inches(0.65), Inches(0.6), Inches(11.8), Inches(0.65))
    tf_title = tb_title.text_frame
    tf_title.word_wrap = True
    tf_title.margin_left = tf_title.margin_top = 0
    p_title = tf_title.paragraphs[0]
    p_title.text = title
    p_title.font.name = FONT_HEADING
    p_title.font.size = Pt(28)
    p_title.font.bold = True
    p_title.font.color.rgb = TEXT_WHITE

    # Subtle divider line
    div = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0.65),
        Inches(1.28),
        Inches(12.03),
        Inches(0.02),
    )
    div.fill.solid()
    div.fill.fore_color.rgb = BORDER_SLATE
    div.line.fill.background()

    # Footer
    tb_foot = slide.shapes.add_textbox(Inches(0.65), Inches(7.08), Inches(9.5), Inches(0.3))
    p_foot = tb_foot.text_frame.paragraphs[0]
    p_foot.text = "Campus Transit Flow  |  Smart Pedestrian Crossing & Staggered Bus Boarding System"
    p_foot.font.name = FONT_BODY
    p_foot.font.size = Pt(10)
    p_foot.font.color.rgb = TEXT_MUTED

    tb_num = slide.shapes.add_textbox(Inches(11.5), Inches(7.08), Inches(1.18), Inches(0.3))
    p_num = tb_num.text_frame.paragraphs[0]
    p_num.alignment = PP_ALIGN.RIGHT
    p_num.text = f"{slide_num} / 10"
    p_num.font.name = FONT_HEADING
    p_num.font.size = Pt(10)
    p_num.font.bold = True
    p_num.font.color.rgb = ORANGE_LIGHT


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    accent_color: RGBColor = BLUE,
    fill_color: RGBColor = CARD_DARK,
    border_color: RGBColor = BORDER_SLATE,
):
    """Add a rounded dark card with a colored top accent stripe."""
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    card.adjustments[0] = 0.05
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    card.line.color.rgb = border_color
    card.line.width = Pt(1.25)

    stripe = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(left + 0.14),
        Inches(top + 0.02),
        Inches(width - 0.28),
        Inches(0.07),
    )
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = accent_color
    stripe.line.fill.background()
    return card


def add_card_text(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    heading: str,
    body_lines: Iterable[str],
    heading_color: RGBColor = BLUE_LIGHT,
    heading_size: int = 16,
    body_size: int = 12,
) -> None:
    """Place formatted heading and bulleted/paragraph lines inside a card."""
    tb = slide.shapes.add_textbox(
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP

    p0 = tf.paragraphs[0]
    p0.text = heading
    p0.font.name = FONT_HEADING
    p0.font.size = Pt(heading_size)
    p0.font.bold = True
    p0.font.color.rgb = heading_color
    p0.space_after = Pt(6)

    for line in body_lines:
        p = tf.add_paragraph()
        p.text = line
        p.font.name = FONT_BODY
        p.font.size = Pt(body_size)
        p.font.color.rgb = TEXT_WHITE if not line.startswith("Note:") else TEXT_MUTED
        p.space_after = Pt(4)


def add_pill(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    fill_color: RGBColor,
    text_color: RGBColor = TEXT_WHITE,
    font_size: int = 12,
) -> None:
    """Add a rounded pill badge."""
    pill = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    pill.adjustments[0] = 0.5
    pill.fill.solid()
    pill.fill.fore_color.rgb = fill_color
    pill.line.fill.background()
    tf = pill.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.text = text
    p.font.name = FONT_HEADING
    p.font.size = Pt(font_size)
    p.font.bold = True
    p.font.color.rgb = text_color


# ---------------------------------------------------------------------------
# Slide Builders (1 through 10)
# ---------------------------------------------------------------------------


def build_slide_1_title(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    apply_black_background(slide)

    # Decorative side accent strip
    left_bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.28), SLIDE_H
    )
    left_bar.fill.solid()
    left_bar.fill.fore_color.rgb = ORANGE
    left_bar.line.fill.background()

    right_accent = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.65), Inches(1.15), Inches(4.0), Inches(5.2)
    )
    right_accent.adjustments[0] = 0.06
    right_accent.fill.solid()
    right_accent.fill.fore_color.rgb = CARD_DARK
    right_accent.line.color.rgb = BORDER_BROWN
    right_accent.line.width = Pt(2)

    # Pill tag
    add_pill(
        slide,
        0.9,
        1.15,
        4.1,
        0.42,
        "UNIVERSITY MOBILITY & SAFETY SOLUTION",
        BROWN,
        ORANGE_LIGHT,
        11,
    )

    # Main Title
    tb = slide.shapes.add_textbox(Inches(0.9), Inches(1.85), Inches(7.4), Inches(1.9))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = "Campus Transit Flow"
    p1.font.name = FONT_HEADING
    p1.font.size = Pt(46)
    p1.font.bold = True
    p1.font.color.rgb = TEXT_WHITE
    p1.space_after = Pt(10)

    p2 = tf.add_paragraph()
    p2.text = "Smart Pedestrian Crossing & Staggered Bus Boarding Web Application"
    p2.font.name = FONT_HEADING
    p2.font.size = Pt(20)
    p2.font.bold = True
    p2.font.color.rgb = BLUE_LIGHT
    p2.space_after = Pt(14)

    p3 = tf.add_paragraph()
    p3.text = (
        "Separating student foot traffic from campus bus lanes in space and time "
        "using real-time crowd risk logic, interactive bay routing, and staggered boarding waves."
    )
    p3.font.name = FONT_BODY
    p3.font.size = Pt(14)
    p3.font.color.rgb = TEXT_MUTED

    # Bottom highlight pills
    add_pill(slide, 0.9, 5.55, 2.2, 0.48, "Python + Flask", BLUE, TEXT_WHITE, 12)
    add_pill(slide, 3.25, 5.55, 2.5, 0.48, "5 Interactive Modules", ORANGE, BG_BLACK, 12)
    add_pill(slide, 5.9, 5.55, 2.3, 0.48, "Real-Time Alerts", BROWN, TEXT_WHITE, 12)

    # Right Summary Panel
    add_card_text(
        slide,
        8.95,
        1.45,
        3.4,
        4.6,
        "At a Glance",
        [
            "• Solves peak-hour bus bay bottlenecks",
            "• Prevents unsafe driveway crossings",
            "• Color-coded waiting zones (A, B, C)",
            "• 3 staggered boarding wave timers",
            "• Gamified 1-tap student pulse feed",
            "• 89% reduction in simulated conflicts",
        ],
        heading_color=ORANGE_LIGHT,
        heading_size=20,
        body_size=13,
    )


def build_slide_2_intro(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    apply_black_background(slide)
    add_header_chrome(
        slide,
        2,
        "Introduction & Problem Statement",
        "Why Peak-Hour Campus Bus Boarding Fails Today",
    )

    problems: Tuple[Tuple[str, RGBColor, list[str]], ...] = (
        (
            "1. Severe Curbside Crowding",
            ORANGE,
            [
                "• Hundreds of students exit classes at the exact same minute.",
                "• Waiting areas exceed 100% capacity, forcing riders onto curbs.",
            ],
        ),
        (
            "2. Dangerous Driveway Crossings",
            BROWN,
            [
                "• Pedestrians cross active bus lanes without clear signal timing.",
                "• Simultaneous vehicle & foot movement creates near-miss hazards.",
            ],
        ),
        (
            "3. Zero Zone Organization",
            BLUE,
            [
                "• Riders for different bus routes cluster into one chaotic crowd.",
                "• Buses wait longer to dock safely, worsening downstream queues.",
            ],
        ),
        (
            "4. No Live Visibility",
            ORANGE,
            [
                "• Students lack real-time updates on crowding or crossing wait times.",
                "• Everyone rushes the driveway early out of fear of missing a bus.",
            ],
        ),
    )

    coords = [(0.65, 1.55), (6.75, 1.55), (0.65, 3.85), (6.75, 3.85)]
    for (title, accent, lines), (x, y) in zip(problems, coords):
        add_card(slide, x, y, 5.9, 2.05, accent_color=accent)
        add_card_text(slide, x + 0.25, y + 0.24, 5.4, 1.65, title, lines, heading_color=BLUE_LIGHT, body_size=13)

    # Bottom takeaway strip
    add_card(slide, 0.65, 6.1, 12.03, 0.8, accent_color=BROWN, fill_color=CARD_ELEVATED, border_color=BORDER_BROWN)
    add_card_text(
        slide,
        0.9,
        6.22,
        11.5,
        0.6,
        "Core Insight: Congestion is both a spatial collision problem and a timing surge problem.",
        [],
        heading_color=ORANGE_LIGHT,
        heading_size=14,
    )


def build_slide_3_objectives(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    apply_black_background(slide)
    add_header_chrome(
        slide,
        3,
        "Solution Vision & Objectives",
        "How Campus Transit Flow Restores Safe Order",
    )

    pillars = [
        (
            "Spatial Separation",
            BROWN,
            BROWN_LIGHT,
            [
                "• Dedicated color-coded waiting canopies (Zone A, Zone B, Zone C).",
                "• Two designated signalized crosswalks (North & South).",
                "• Guardrail-protected walkways keep students clear of moving buses.",
            ],
        ),
        (
            "Temporal Staggering",
            BLUE,
            BLUE_LIGHT,
            [
                "• Splits departures into Wave 1, Wave 2, and Wave 3.",
                "• Live 'When to Walk' countdown holds later riders in the Academic Quad.",
                "• Prevents 200+ students from hitting the driveway simultaneously.",
            ],
        ),
        (
            "Live Risk Intelligence",
            ORANGE,
            ORANGE_LIGHT,
            [
                "• Integrates deterministic crowd-safety thresholds (<50%, 50–80%, >80%).",
                "• Flags pedestrian–vehicle crossing conflicts in real time.",
                "• Crowd-sourced student taps refresh metrics & reward safety habits.",
            ],
        ),
    ]

    for idx, (title, accent, hcolor, bullets) in enumerate(pillars):
        x = 0.65 + idx * 4.1
        add_card(slide, x, 1.6, 3.83, 4.95, accent_color=accent)
        add_pill(slide, x + 0.25, 1.9, 1.35, 0.36, f"PILLAR {idx + 1}", accent, BG_BLACK if accent == ORANGE else TEXT_WHITE, 11)
        add_card_text(slide, x + 0.25, 2.45, 3.33, 3.8, title, bullets, heading_color=hcolor, heading_size=20, body_size=13)


def build_slide_4_architecture(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    apply_black_background(slide)
    add_header_chrome(
        slide,
        4,
        "System Architecture",
        "Modular Python & Flask Full-Stack Design",
    )

    layers = [
        (
            "Presentation Layer (HTML5 + CSS3 + Vanilla JS + SVG)",
            ORANGE,
            ORANGE_LIGHT,
            [
                "• templates/index.html: Responsive 5-tab interface for desktop & mobile.",
                "• static/css/styles.css: High-contrast Black, Blue, Orange & Brown theme.",
                "• static/js/app.js: Live fetch sync, SVG route highlighter & countdown timer.",
            ],
        ),
        (
            "Web API & Routing Layer (Flask 3.1.3 — app.py)",
            BLUE,
            BLUE_LIGHT,
            [
                "• GET / & /api/state: Server-rendered initial state + live JSON polling.",
                "• POST /api/assess & /api/preset/*: Validates observations & presets.",
                "• POST /api/report & GET /api/wave-pass/<id>: Reports & boarding passes.",
            ],
        ),
        (
            "Core Assessment & Simulation Engine (campus_crowd_engine.py)",
            BROWN,
            BROWN_LIGHT,
            [
                "• Preserves exact logic from original Tkinter app (ips mini project 1.py).",
                "• Thread-safe CampusLiveHub manages occupancy, alerts, badges & feeds.",
                "• Verified by 10 automated unit & API tests (tests/test_engine.py).",
            ],
        ),
    ]

    for idx, (title, accent, hcolor, lines) in enumerate(layers):
        y = 1.6 + idx * 1.78
        add_card(slide, 0.65, y, 12.03, 1.48, accent_color=accent)
        add_card_text(slide, 0.9, y + 0.16, 11.5, 1.2, title, lines, heading_color=hcolor, heading_size=16, body_size=12)

        if idx < 2:
            arrow = slide.shapes.add_shape(
                MSO_SHAPE.DOWN_ARROW,
                Inches(6.42),
                Inches(y + 1.51),
                Inches(0.45),
                Inches(0.24),
            )
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = ORANGE
            arrow.line.fill.background()


def build_slide_5_how_engine_works(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    apply_black_background(slide)
    add_header_chrome(
        slide,
        5,
        "How It Works — Backend Logic",
        "Real-Time Crowd & Crossing Risk Assessment Flow",
    )

    # Left: Inputs
    add_card(slide, 0.65, 1.6, 3.6, 4.95, accent_color=BLUE)
    add_card_text(
        slide,
        0.9,
        1.85,
        3.1,
        4.4,
        "1. Observation Inputs",
        [
            "• Estimated Waiting Students (optional whole number)",
            "• Waiting Area Capacity (> 0)",
            "• Vehicles Passing / Min",
            "• Students Crossing Driveway (Yes / No)",
            "",
            "Validation:",
            "parse_non_negative_int() rejects decimals, negatives, and zero capacity.",
        ],
        heading_color=BLUE_LIGHT,
        heading_size=17,
        body_size=12,
    )

    # Center: Rules
    add_card(slide, 4.55, 1.6, 4.25, 4.95, accent_color=ORANGE)
    add_card_text(
        slide,
        4.8,
        1.85,
        3.75,
        4.4,
        "2. Threshold & Conflict Rules",
        [
            "• Occupancy = (Students / Capacity) × 100",
            "• < 50%  →  LOW CROWDING (Safe)",
            "• 50%–80%  →  MODERATE CROWDING",
            "• > 80%  →  HIGH CROWDING + Alert",
            "• Blank Students  →  OBSERVATION INCOMPLETE",
            "",
            "Vehicle Conflict Check:",
            "If Crossing = True AND Vehicles > 0 → Raises immediate collision alert & supervised-crossing protocol.",
        ],
        heading_color=ORANGE_LIGHT,
        heading_size=17,
        body_size=12,
    )

    # Right: Outputs
    add_card(slide, 9.1, 1.6, 3.58, 4.95, accent_color=BROWN)
    add_card_text(
        slide,
        9.35,
        1.85,
        3.1,
        4.4,
        "3. Actionable Outputs",
        [
            "• Color-coded Safety Banner (Safe / Moderate / High Congestion)",
            "• Friendly student micro-copy",
            "• Estimated Safe Crossing Wait Time (in seconds)",
            "• Marshal & student protocol checklist",
            "• Live sync to Map & Dashboard KPI cards",
        ],
        heading_color=BROWN_LIGHT,
        heading_size=17,
        body_size=12,
    )


def build_slide_6_modules(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    apply_black_background(slide)
    add_header_chrome(
        slide,
        6,
        "How It Works — User Experience",
        "Five Integrated Web Modules for Students & Marshals",
    )

    modules = [
        (
            "1. Live Campus Dashboard",
            BLUE,
            [
                "• Crowd density gauge, driveway vehicle flow & safe wait time.",
                "• Interactive simulator with Load Peak Sample (90/100/6/Crossing) & Clear.",
            ],
        ),
        (
            "2. Safe-Crossing & Bay Map",
            ORANGE,
            [
                "• Interactive SVG schematic with North/South crosswalks & Zones A–C.",
                "• Click any route (B-101 to B-512) to animate its safest walking path.",
            ],
        ),
        (
            "3. Smart Wave Scheduler",
            BROWN,
            [
                "• Assigns riders to Wave 1, Wave 2, or Wave 3 by departure window.",
                "• Live ticking MM:SS 'When to Walk' timer & digital boarding pass.",
            ],
        ),
        (
            "4. Quick Crowd Reporter",
            ORANGE,
            [
                "• One-tap buttons: Driveway Blocked, Zone Full, Bus Arrived, Clear.",
                "• Awards commuter points, streaks & 4 unlockable safety badges.",
            ],
        ),
        (
            "5. Project & Impact Analytics",
            BLUE,
            [
                "• Summarizes spatial & temporal flow separation for stakeholders.",
                "• Visualizes Before-vs-After safety & wait-time improvements.",
            ],
        ),
    ]

    # 3 top cards, 2 wider bottom cards
    for idx in range(3):
        title, accent, lines = modules[idx]
        x = 0.65 + idx * 4.1
        add_card(slide, x, 1.6, 3.83, 2.45, accent_color=accent)
        add_card_text(slide, x + 0.22, 1.85, 3.4, 2.0, title, lines, heading_color=ORANGE_LIGHT if accent == ORANGE else BLUE_LIGHT, heading_size=15, body_size=12)

    for idx in range(2):
        title, accent, lines = modules[3 + idx]
        x = 0.65 + idx * 6.12
        add_card(slide, x, 4.3, 5.9, 2.4, accent_color=accent)
        add_card_text(slide, x + 0.25, 4.55, 5.4, 1.95, title, lines, heading_color=ORANGE_LIGHT if accent == ORANGE else BLUE_LIGHT, heading_size=16, body_size=12)


def build_slide_7_where_used(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    apply_black_background(slide)
    add_header_chrome(
        slide,
        7,
        "Deployment & Applications",
        "Where Campus Transit Flow Can Be Used",
    )

    venues = [
        (
            "University & College Bus Terminals",
            BLUE,
            [
                "• Manages end-of-day rush across multiple academic blocks & hostels.",
                "• Guides students cleanly to route-specific bays without lane spillover.",
            ],
        ),
        (
            "School Dismissal & Pickup Loops",
            ORANGE,
            [
                "• Coordinates parent vehicles & school buses with staggered release waves.",
                "• Gives crossing guards instant alerts when crosswalk traffic peaks.",
            ],
        ),
        (
            "Tech Parks & Hospital Campuses",
            BROWN,
            [
                "• Organizes employee & visitor shuttles connecting to metro stations.",
                "• Separates high-footfall walkways from continuous shuttle driveways.",
            ],
        ),
        (
            "Event Venues & Transit Interchanges",
            BLUE,
            [
                "• Adapts easily to stadium exits, graduation days, and campus fests.",
                "• Crowd-sourced reporting scales visibility without expensive hardware.",
            ],
        ),
    ]

    coords = [(0.65, 1.6), (6.75, 1.6), (0.65, 4.25), (6.75, 4.25)]
    for (title, accent, lines), (x, y) in zip(venues, coords):
        add_card(slide, x, y, 5.9, 2.4, accent_color=accent)
        add_card_text(slide, x + 0.25, y + 0.25, 5.4, 1.9, title, lines, heading_color=ORANGE_LIGHT if accent == ORANGE else BLUE_LIGHT, heading_size=17, body_size=13)


def build_slide_8_benefits_impact(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    apply_black_background(slide)
    add_header_chrome(
        slide,
        8,
        "Benefits & Simulated Impact",
        "Measurable Safety & Efficiency Gains (1,200 Peak Riders)",
    )

    # Left: Key Benefit Cards
    benefits = [
        ("74% Faster Crossing", "Avg. safe crossing wait drops from 145 sec to 38 sec.", ORANGE),
        ("89% Fewer Conflicts", "Pedestrian–vehicle near-misses drop from 19/hr to 2/hr.", BLUE),
        ("No Curb Spillover", "Peak waiting zone occupancy reduced from 118% to 64%.", BROWN),
        ("64% Quicker Boarding", "Average bus turnaround drops from 14.5 min to 5.2 min.", GREEN),
    ]

    for idx, (headline, desc, accent) in enumerate(benefits):
        y = 1.6 + idx * 1.3
        add_card(slide, 0.65, y, 4.5, 1.12, accent_color=accent)
        add_card_text(slide, 0.88, y + 0.16, 4.05, 0.85, headline, [desc], heading_color=ORANGE_LIGHT if accent == ORANGE else BLUE_LIGHT, heading_size=16, body_size=11)

    # Right: Visual Before vs. After Bars Panel
    add_card(slide, 5.45, 1.6, 7.23, 5.02, accent_color=BLUE, fill_color=CARD_ELEVATED)
    add_card_text(
        slide,
        5.75,
        1.82,
        6.6,
        0.5,
        "Simulated Before vs. After Comparison",
        [],
        heading_color=TEXT_WHITE,
        heading_size=18,
    )

    metrics = [
        ("Crossing Wait Time", 145, 38, "145s", "38s", 160),
        ("Zone Occupancy", 118, 64, "118%", "64%", 130),
        ("Conflicts / Hour", 19, 2, "19", "2", 22),
        ("Boarding Time / Bus", 14.5, 5.2, "14.5m", "5.2m", 16),
        ("Safety Index Score", 44, 93, "44/100", "93/100", 100),
    ]

    for idx, (label, b_val, a_val, b_lbl, a_lbl, max_v) in enumerate(metrics):
        row_y = 2.45 + idx * 0.82
        tb_lbl = slide.shapes.add_textbox(Inches(5.75), Inches(row_y), Inches(6.6), Inches(0.28))
        p_lbl = tb_lbl.text_frame.paragraphs[0]
        p_lbl.text = f"{label}   (Before: {b_lbl}  →  After: {a_lbl})"
        p_lbl.font.name = FONT_HEADING
        p_lbl.font.size = Pt(11)
        p_lbl.font.bold = True
        p_lbl.font.color.rgb = TEXT_WHITE

        # Before Bar (Brown)
        b_w = max(0.35, 5.8 * (b_val / max_v))
        bar_b = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.75), Inches(row_y + 0.3), Inches(b_w), Inches(0.16)
        )
        bar_b.adjustments[0] = 0.5
        bar_b.fill.solid()
        bar_b.fill.fore_color.rgb = BROWN
        bar_b.line.fill.background()

        # After Bar (Orange)
        a_w = max(0.35, 5.8 * (a_val / max_v))
        bar_a = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.75), Inches(row_y + 0.5), Inches(a_w), Inches(0.16)
        )
        bar_a.adjustments[0] = 0.5
        bar_a.fill.solid()
        bar_a.fill.fore_color.rgb = ORANGE
        bar_a.line.fill.background()

    # Legend pills
    add_pill(slide, 5.75, 6.18, 1.85, 0.32, "Before (Brown)", BROWN, TEXT_WHITE, 10)
    add_pill(slide, 7.75, 6.18, 1.85, 0.32, "After (Orange)", ORANGE, BG_BLACK, 10)


def build_slide_9_showcase(prs: Presentation, poster_path: Path | None) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    apply_black_background(slide)
    add_header_chrome(
        slide,
        9,
        "Implementation & Visual Showcase",
        "From Desktop Prototype to Modern Web Application",
    )

    add_card(slide, 0.65, 1.6, 7.2, 5.05, accent_color=BROWN)
    add_card_text(
        slide,
        0.9,
        1.85,
        6.7,
        4.55,
        "Engineering Highlights",
        [
            "• Seamless Logic Migration: Ported validation, occupancy thresholds, and alert logic directly from `ips mini project 1.py`.",
            "• Zero-Friction UI: Mobile- and desktop-friendly black, blue, orange & brown dark theme for effortless outdoor readability.",
            "• Interactive SVG Campus Schematic: Real-time route filtering with animated pedestrian paths away from traffic.",
            "• Gamified Participation: Commuter points, streaks & badges turn passive waiting students into active safety scouts.",
            "• Automated Quality Assurance: 10/10 unit & Flask API integration tests verify accuracy after every change.",
        ],
        heading_color=ORANGE_LIGHT,
        heading_size=18,
        body_size=13,
    )

    add_card(slide, 8.15, 1.6, 4.53, 5.05, accent_color=ORANGE, fill_color=CARD_ELEVATED)
    if poster_path and poster_path.exists():
        # Fit poster cleanly inside right showcase card
        slide.shapes.add_picture(
            str(poster_path),
            Inches(8.62),
            Inches(1.8),
            height=Inches(4.65),
        )
    else:
        add_card_text(
            slide,
            8.45,
            2.1,
            3.9,
            4.0,
            "Project Poster Preview",
            [
                "• High-contrast dark theme",
                "• Features Live Crowd Meter",
                "• Safe-Crossing Bay Map",
                "• Staggered Boarding Waves",
                "• 1-Tap Crowd Reporter",
            ],
            heading_color=BLUE_LIGHT,
            heading_size=18,
            body_size=13,
        )


def build_slide_10_conclusion(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    apply_black_background(slide)
    add_header_chrome(
        slide,
        10,
        "Conclusion & Future Roadmap",
        "Building Safer, Smarter Campus Mobility",
    )

    add_card(slide, 0.65, 1.6, 5.85, 3.6, accent_color=BLUE)
    add_card_text(
        slide,
        0.9,
        1.85,
        5.35,
        3.1,
        "Key Takeaways",
        [
            "• Solves pedestrian–vehicle congestion without rebuilding campus roads.",
            "• Combines deterministic safety logic with intuitive student UX.",
            "• Modular Python/Flask codebase is ready for live campus pilots.",
            "• Keeps students safer, buses on schedule, and crosswalks orderly.",
        ],
        heading_color=BLUE_LIGHT,
        heading_size=18,
        body_size=13,
    )

    add_card(slide, 6.8, 1.6, 5.88, 3.6, accent_color=ORANGE)
    add_card_text(
        slide,
        7.05,
        1.85,
        5.38,
        3.1,
        "Future Enhancements",
        [
            "• IoT & Camera Integration: Auto-count waiting students at canopies.",
            "• Live Bus GPS Telemetry: Real-time ETA sync into Boarding Waves.",
            "• Push Notifications: Alert students 5 minutes before their walk slot.",
            "• University SSO & Analytics: Historical heatmaps for transport planners.",
        ],
        heading_color=ORANGE_LIGHT,
        heading_size=18,
        body_size=13,
    )

    # Bottom Thank You Banner
    add_card(slide, 0.65, 5.45, 12.03, 1.25, accent_color=BROWN, fill_color=CARD_ELEVATED, border_color=BORDER_BROWN)
    add_card_text(
        slide,
        0.95,
        5.62,
        11.4,
        0.95,
        "Thank You! Questions & Live Demo",
        [
            "Run locally:  python app.py   →   http://127.0.0.1:5000",
        ],
        heading_color=TEXT_WHITE,
        heading_size=22,
        body_size=13,
    )


def create_presentation(
    output_path: Path,
    poster_path: Path | None = None,
) -> Path:
    """Assemble and save the complete 10-slide presentation."""
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    build_slide_1_title(prs)
    build_slide_2_intro(prs)
    build_slide_3_objectives(prs)
    build_slide_4_architecture(prs)
    build_slide_5_how_engine_works(prs)
    build_slide_6_modules(prs)
    build_slide_7_where_used(prs)
    build_slide_8_benefits_impact(prs)
    build_slide_9_showcase(prs, poster_path=poster_path)
    build_slide_10_conclusion(prs)

    prs.save(str(output_path))
    return output_path


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent
    candidate_poster = next(
        (
            p
            for p in (
                base_dir / "Campus_Transit_Flow_Poster.jpg",
                base_dir / "Campus_Transit_Flow_Poster.png",
            )
            if p.exists()
        ),
        None,
    )
    out_file = base_dir / "Campus_Transit_Flow_Presentation.pptx"
    saved = create_presentation(out_file, poster_path=candidate_poster)
    print(f"Created presentation: {saved}")
