"""
A3 Print-Ready Detailed Poster Generator for Campus Transit Flow
================================================================
Generates an A3 Portrait (297 x 420 mm @ 300 DPI -> 3508 x 4961 px)
dark-mode academic & engineering poster in Black, Blue, Orange, and Brown.

Outputs:
    - Campus_Transit_Flow_Poster.png      (3508 x 4961 px @ 300 DPI)
    - Campus_Transit_Flow_Poster.jpg      (3508 x 4961 px @ 300 DPI)
    - Campus_Transit_Flow_Poster_A3.pdf   (Exact A3 print PDF @ 300 DPI)

Usage:
    python build_poster.py
"""

from __future__ import annotations

from pathlib import Path
from typing import Tuple

from PIL import Image, ImageDraw, ImageFont


# ---------------------------------------------------------------------------
# A3 Portrait @ 300 DPI (297mm x 420mm) & Palette
# ---------------------------------------------------------------------------
W, H = 3508, 4961

BG_BLACK = (7, 9, 14)
CARD_DARK = (16, 20, 30)
CARD_ELEVATED = (22, 28, 42)
CARD_DEEP = (11, 14, 22)
BORDER_SLATE = (42, 52, 74)
BORDER_BROWN = (107, 68, 42)

BLUE = (37, 99, 235)
BLUE_LIGHT = (96, 165, 250)
BLUE_DARK_FILL = (16, 27, 54)

ORANGE = (249, 115, 22)
ORANGE_LIGHT = (253, 186, 116)
ORANGE_DARK_FILL = (38, 22, 12)

BROWN = (139, 90, 43)
BROWN_LIGHT = (214, 164, 119)
BROWN_DARK_FILL = (35, 23, 18)

GREEN = (34, 197, 94)
GREEN_BG = (15, 45, 30)

TEXT_WHITE = (248, 250, 252)
TEXT_SOFT = (203, 213, 225)
TEXT_MUTED = (148, 163, 184)


# ---------------------------------------------------------------------------
# Font Loader
# ---------------------------------------------------------------------------
FONT_DIR = Path("C:/Windows/Fonts")


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    path = FONT_DIR / name
    if path.exists():
        return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


F_HERO = load_font("segoeuib.ttf", 114)
F_SUB = load_font("segoeuib.ttf", 42)
F_H2 = load_font("segoeuib.ttf", 40)
F_H3 = load_font("segoeuib.ttf", 31)
F_EYEBROW = load_font("segoeuib.ttf", 24)
F_BODY_B = load_font("segoeuib.ttf", 27)
F_BODY = load_font("segoeui.ttf", 25)
F_SMALL_B = load_font("segoeuib.ttf", 23)
F_SMALL = load_font("segoeui.ttf", 22)
F_TINY_B = load_font("segoeuib.ttf", 20)
F_TINY = load_font("segoeui.ttf", 19)
F_BIG_NUM = load_font("segoeuib.ttf", 72)


# ---------------------------------------------------------------------------
# Drawing Helpers
# ---------------------------------------------------------------------------


def draw_round_card(
    draw: ImageDraw.ImageDraw,
    box: Tuple[int, int, int, int],
    radius: int = 26,
    fill: Tuple[int, int, int] = CARD_DARK,
    outline: Tuple[int, int, int] = BORDER_SLATE,
    width: int = 3,
    accent_top: Tuple[int, int, int] | None = None,
) -> None:
    x0, y0, x1, _y1 = box
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)
    if accent_top is not None:
        draw.rounded_rectangle(
            (x0 + 26, y0 + 4, x1 - 26, y0 + 16),
            radius=6,
            fill=accent_top,
        )


def draw_pill(
    draw: ImageDraw.ImageDraw,
    xy: Tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: Tuple[int, int, int],
    text_color: Tuple[int, int, int] = TEXT_WHITE,
    pad_x: int = 26,
    pad_y: int = 11,
    outline: Tuple[int, int, int] | None = None,
) -> int:
    x, y = xy
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    w = tw + pad_x * 2
    h = th + pad_y * 2
    draw.rounded_rectangle(
        (x, y, x + w, y + h),
        radius=h // 2,
        fill=fill,
        outline=outline,
        width=2 if outline else 0,
    )
    draw.text((x + pad_x, y + pad_y - 3), text, font=font, fill=text_color)
    return x + w


def draw_wrapped(
    draw: ImageDraw.ImageDraw,
    xy: Tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: int,
    fill: Tuple[int, int, int] = TEXT_SOFT,
    line_gap: int = 9,
) -> int:
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        test = w if not cur else f"{cur} {w}"
        if draw.textlength(test, font=font) <= max_width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)

    x, y = xy
    bbox = draw.textbbox((0, 0), "Ag", font=font)
    lh = (bbox[3] - bbox[1]) + line_gap
    for idx, line in enumerate(lines):
        draw.text((x, y + idx * lh), line, font=font, fill=fill)
    return y + len(lines) * lh


def draw_dashed_line(
    draw: ImageDraw.ImageDraw,
    p1: Tuple[int, int],
    p2: Tuple[int, int],
    fill: Tuple[int, int, int],
    width: int = 8,
    dash: int = 24,
    gap: int = 16,
) -> None:
    x1, y1 = p1
    x2, y2 = p2
    dx = x2 - x1
    dy = y2 - y1
    dist = (dx * dx + dy * dy) ** 0.5
    if dist == 0:
        return
    ux, uy = dx / dist, dy / dist
    pos = 0.0
    while pos < dist:
        end = min(pos + dash, dist)
        sx, sy = int(x1 + ux * pos), int(y1 + uy * pos)
        ex, ey = int(x1 + ux * end), int(y1 + uy * end)
        draw.line((sx, sy, ex, ey), fill=fill, width=width)
        pos += dash + gap


def draw_right_arrow(draw: ImageDraw.ImageDraw, x1: int, x2: int, y: int, fill: Tuple[int, int, int]) -> None:
    draw.line((x1, y, x2 - 14, y), fill=fill, width=5)
    draw.polygon([(x2, y), (x2 - 18, y - 11), (x2 - 18, y + 11)], fill=fill)


def draw_bus_emblem(draw: ImageDraw.ImageDraw, cx: int, cy: int) -> None:
    """Draw a crisp split blue/orange bus & crosswalk emblem."""
    stripe_colors = [BLUE, ORANGE, BLUE, ORANGE, BLUE]
    for i, col in enumerate(stripe_colors):
        sx = cx - 116 + i * 50
        draw.polygon(
            [(sx, cy + 62), (sx + 30, cy + 62), (sx + 38, cy + 106), (sx - 8, cy + 106)],
            fill=col,
        )
    draw.rounded_rectangle((cx - 116, cy - 60, cx + 6, cy + 32), radius=20, fill=BLUE)
    draw.rounded_rectangle((cx - 4, cy - 60, cx + 116, cy + 32), radius=20, fill=ORANGE)
    for wx in (cx - 96, cx - 48, cx + 10, cx + 56):
        draw.rounded_rectangle((wx, cy - 44, wx + 36, cy - 10), radius=7, fill=BG_BLACK)
    for wx in (cx - 66, cx + 64):
        draw.ellipse((wx - 20, cy + 18, wx + 20, cy + 58), fill=BG_BLACK, outline=ORANGE_LIGHT, width=5)


# ---------------------------------------------------------------------------
# A3 Poster Builder
# ---------------------------------------------------------------------------


def build_a3_poster(output_png: Path, output_jpg: Path, output_pdf: Path) -> None:
    img = Image.new("RGB", (W, H), BG_BLACK)
    draw = ImageDraw.Draw(img)

    # Top tricolor strip (Brown -> Blue -> Orange)
    draw.rectangle((0, 0, 1170, 20), fill=BROWN)
    draw.rectangle((1170, 0, 2340, 20), fill=BLUE)
    draw.rectangle((2340, 0, W, 20), fill=ORANGE)

    # -----------------------------------------------------------------------
    # 1. HERO HEADER (y: 48 .. 535)
    # -----------------------------------------------------------------------
    draw_round_card(
        draw,
        (90, 52, W - 90, 535),
        radius=34,
        fill=(13, 18, 31),
        outline=BORDER_BROWN,
        width=4,
    )
    draw_bus_emblem(draw, 270, 275)

    draw.text((460, 94), "UNIVERSITY MOBILITY, PEDESTRIAN SAFETY & SMART TRANSIT INITIATIVE", font=F_EYEBROW, fill=ORANGE_LIGHT)
    draw.text((460, 132), "CAMPUS TRANSIT FLOW", font=F_HERO, fill=TEXT_WHITE)
    draw.text(
        (460, 266),
        "Smart Pedestrian Crossing, Crowd Risk Engine & Staggered Bus Boarding System",
        font=F_SUB,
        fill=BLUE_LIGHT,
    )
    draw_wrapped(
        draw,
        (460, 330),
        "An interactive Python & Flask web application solving peak-hour campus bus boarding bottlenecks "
        "by separating student foot traffic from vehicle lanes in space (color-coded canopies & crosswalks) "
        "and time (staggered boarding waves + live crowd-risk intelligence).",
        F_BODY,
        max_width=2420,
        fill=TEXT_SOFT,
    )

    px = 460
    px = draw_pill(draw, (px, 444), "Python 3.15 + Flask 3.1.3", F_SMALL_B, BLUE) + 18
    px = draw_pill(draw, (px, 444), "5 Interactive Modules", F_SMALL_B, ORANGE, text_color=BG_BLACK) + 18
    px = draw_pill(draw, (px, 444), "Interactive SVG Safe-Crossing Map", F_SMALL_B, BROWN) + 18
    px = draw_pill(draw, (px, 444), "Gamified 1-Tap Reporter", F_SMALL_B, BLUE_DARK_FILL, text_color=BLUE_LIGHT, outline=BLUE) + 18
    draw_pill(draw, (px, 444), "10/10 Automated Tests Passing", F_SMALL_B, GREEN_BG, text_color=GREEN, outline=GREEN)

    # -----------------------------------------------------------------------
    # 2. ROW 1: 3-COLUMN FOUNDATION (y: 575 .. 1345)
    # -----------------------------------------------------------------------
    col_w = 1082
    col_gap = 41
    c1x = 90
    c2x = c1x + col_w + col_gap
    c3x = c2x + col_w + col_gap

    # Col 1: Problem Statement
    draw_round_card(draw, (c1x, 575, c1x + col_w, 1345), fill=CARD_DARK, outline=BORDER_BROWN, accent_top=BROWN)
    draw.text((c1x + 40, 614), "01 · PROBLEM STATEMENT", font=F_EYEBROW, fill=ORANGE)
    draw.text((c1x + 40, 650), "Why Peak Boarding Fails", font=F_H2, fill=BROWN_LIGHT)

    problems = [
        ("Severe Curbside Overspill", "200+ students leave classes simultaneously, pushing waiting zones above 100% capacity onto active bus lanes."),
        ("Pedestrian–Vehicle Conflicts", "Students cross the campus driveway without signal windows while buses pull in and out."),
        ("Mixed-Route Queue Chaos", "Riders for all 5 bus routes cluster in one unorganized crowd, stalling bus arrivals and exits."),
        ("Blind Arrival Surge", "With no live crowding or crossing wait-time visibility, everyone rushes the curb early."),
    ]
    py = 720
    for title, desc in problems:
        draw_round_card(draw, (c1x + 36, py, c1x + col_w - 36, py + 138), radius=18, fill=CARD_ELEVATED, outline=BORDER_SLATE, width=2)
        draw.ellipse((c1x + 58, py + 24, c1x + 80, py + 46), fill=ORANGE)
        draw.text((c1x + 96, py + 16), title, font=F_BODY_B, fill=TEXT_WHITE)
        draw_wrapped(draw, (c1x + 96, py + 54), desc, F_SMALL, max_width=col_w - 150, fill=TEXT_MUTED, line_gap=6)
        py += 152

    # Col 2: Solution Objectives & Methodology
    draw_round_card(draw, (c2x, 575, c2x + col_w, 1345), fill=CARD_DARK, outline=BORDER_SLATE, accent_top=ORANGE)
    draw.text((c2x + 40, 614), "02 · SOLUTION STRATEGY", font=F_EYEBROW, fill=ORANGE)
    draw.text((c2x + 40, 650), "3-Pillar De-Congestion Model", font=F_H2, fill=ORANGE_LIGHT)

    pillars = [
        ("1. Spatial Flow Separation", BROWN, "Divides riders into 3 color-coded waiting canopies (Zone A Brown, Zone B Blue, Zone C Orange) behind guardrails, linked to 2 marked crosswalks."),
        ("2. Temporal Wave Staggering", BLUE, "Splits departures into Wave 1 (0–8m), Wave 2 (9–18m), and Wave 3 (19–30m). Later riders hold in the Academic Quad until their countdown turns active."),
        ("3. Crowdsourced Live Feedback", ORANGE, "Combines deterministic crowd risk scoring with 1-tap student pulse reports so marshals & riders react before gridlock forms."),
        ("4. Zero Road Reconstruction", GREEN, "Achieves 89% fewer near-misses purely through software coordination, zone signage, and disciplined wave timing."),
    ]
    py = 720
    for title, col, desc in pillars:
        draw_round_card(draw, (c2x + 36, py, c2x + col_w - 36, py + 138), radius=18, fill=CARD_ELEVATED, outline=col, width=2)
        draw.text((c2x + 62, py + 16), title, font=F_BODY_B, fill=ORANGE_LIGHT if col == ORANGE else (BLUE_LIGHT if col == BLUE else (BROWN_LIGHT if col == BROWN else GREEN)))
        draw_wrapped(draw, (c2x + 62, py + 54), desc, F_SMALL, max_width=col_w - 116, fill=TEXT_SOFT, line_gap=6)
        py += 152

    # Col 3: Full-Stack System Architecture
    draw_round_card(draw, (c3x, 575, c3x + col_w, 1345), fill=CARD_DARK, outline=BORDER_SLATE, accent_top=BLUE)
    draw.text((c3x + 40, 614), "03 · SYSTEM ARCHITECTURE", font=F_EYEBROW, fill=ORANGE)
    draw.text((c3x + 40, 650), "Modular Python & Flask Stack", font=F_H2, fill=BLUE_LIGHT)

    arch_layers = [
        ("Presentation Layer (templates/ & static/)", ORANGE, "HTML5 + CSS3 dark theme (Black/Blue/Orange/Brown), Vanilla JS state sync & interactive SVG campus schematic."),
        ("Flask REST API Layer (app.py)", BLUE, "GET /api/state, POST /api/assess, POST /api/preset/<sample|clear|demo>, POST /api/report, GET /api/wave-pass/<route>."),
        ("Core Engine (campus_crowd_engine.py)", BROWN, "Integrates CampusCrowdManager logic from `ips mini project 1.py` + thread-safe CampusLiveHub & wave generator."),
        ("Automated Verification (tests/test_engine.py)", GREEN, "10/10 unittest & Flask test-client assertions verifying validation, thresholds, presets, and wave APIs."),
    ]
    py = 720
    for title, col, desc in arch_layers:
        draw_round_card(draw, (c3x + 36, py, c3x + col_w - 36, py + 138), radius=18, fill=CARD_ELEVATED, outline=col, width=2)
        draw.text((c3x + 62, py + 16), title, font=F_BODY_B, fill=ORANGE_LIGHT if col == ORANGE else (BLUE_LIGHT if col == BLUE else (BROWN_LIGHT if col == BROWN else GREEN)))
        draw_wrapped(draw, (c3x + 62, py + 54), desc, F_SMALL, max_width=col_w - 116, fill=TEXT_SOFT, line_gap=6)
        py += 152

    # -----------------------------------------------------------------------
    # 3. ROW 2: CROWD ALGORITHM PIPELINE + LIVE DASHBOARD & GAMIFICATION
    # -----------------------------------------------------------------------
    # Left Card: How the Backend Engine Works (Pipeline Flowchart)
    draw_round_card(draw, (90, 1385, 1980, 2170), fill=CARD_DARK, outline=BORDER_SLATE, accent_top=BROWN)
    draw.text((135, 1425), "04 · HOW IT WORKS — BACKEND CROWD ASSESSMENT ENGINE (ips mini project 1.py INTEGRATION)", font=F_EYEBROW, fill=ORANGE)
    draw.text((135, 1462), "Step-by-Step Risk Validation, Occupancy Scoring & Conflict Detection Pipeline", font=F_H2, fill=TEXT_WHITE)

    pipe_boxes = [
        (135, "1. Observation Inputs", BLUE, [
            "• Students Waiting (opt.)",
            "• Zone Capacity (> 0)",
            "• Vehicles / Minute",
            "• Crossing Flag (Y/N)",
        ]),
        (585, "2. Strict Validation", BROWN, [
            "parse_non_negative_int()",
            "• Rejects negatives",
            "• Rejects decimals/text",
            "• Rejects capacity == 0",
        ]),
        (1035, "3. Occupancy Rules", ORANGE, [
            "occ = (students/cap)*100",
            "• < 50%: LOW CROWDING",
            "• 50–80%: MODERATE",
            "• > 80%: HIGH + ALERT",
        ]),
        (1485, "4. Conflict & Status", GREEN, [
            "If crossing & veh > 0:",
            "→ ATTENTION REQUIRED",
            "→ Wait = 18+11*v+penalties",
            "→ Marshal action list",
        ]),
    ]
    for idx, (bx, btitle, bcol, blines) in enumerate(pipe_boxes):
        draw_round_card(draw, (bx, 1542, bx + 405, 1890), radius=20, fill=CARD_ELEVATED, outline=bcol, width=3)
        draw.text((bx + 24, 1568), btitle, font=F_H3, fill=ORANGE_LIGHT if bcol == ORANGE else (BLUE_LIGHT if bcol == BLUE else (BROWN_LIGHT if bcol == BROWN else GREEN)))
        ly = 1625
        for line in blines:
            draw.text((bx + 24, ly), line, font=F_SMALL, fill=TEXT_SOFT)
            ly += 52
        if idx < 3:
            draw_right_arrow(draw, bx + 410, bx + 445, 1715, ORANGE)

    # Bottom summary strip inside Section 04
    draw_round_card(draw, (135, 1924, 1935, 2128), radius=20, fill=CARD_DEEP, outline=BORDER_BROWN, width=2)
    draw.text((168, 1948), "PRESET MODES & CROSSING WAIT FORMULA:", font=F_BODY_B, fill=ORANGE_LIGHT)
    draw_wrapped(
        draw,
        (168, 1994),
        "• Load Peak Sample Preset: Automatically loads Students=90, Capacity=100, Vehicles=6/min, Crossing=True -> triggers 90.0% Occupancy, 2 Safety Alerts, and 124s Crossing Wait.   "
        "• Clear Preset: Resets to blank student count -> OBSERVATION INCOMPLETE until new observer data arrives.",
        F_SMALL,
        max_width=1720,
        fill=TEXT_SOFT,
        line_gap=8,
    )

    # Right Card: Live Dashboard & Gamification
    draw_round_card(draw, (2020, 1385, W - 90, 2170), fill=CARD_DARK, outline=BORDER_SLATE, accent_top=BLUE)
    draw.text((2065, 1425), "05 · LIVE DASHBOARD & GAMIFIED REPORTER", font=F_EYEBROW, fill=ORANGE)
    draw.text((2065, 1462), "Real-Time Telemetry & Student Badges", font=F_H2, fill=BLUE_LIGHT)

    # Gauge + Live KPI box
    draw_round_card(draw, (2065, 1540, W - 135, 1850), radius=22, fill=CARD_ELEVATED, outline=BORDER_SLATE, width=2)
    gx, gy, gr = 2245, 1732, 125
    draw.arc((gx - gr, gy - gr, gx + gr, gy + gr), start=180, end=360, fill=(38, 48, 70), width=26)
    draw.arc((gx - gr, gy - gr, gx + gr, gy + gr), start=180, end=285, fill=BLUE, width=26)
    draw.arc((gx - gr, gy - gr, gx + gr, gy + gr), start=285, end=325, fill=ORANGE, width=26)
    draw.text((gx - 74, gy - 66), "78%", font=F_BIG_NUM, fill=TEXT_WHITE)
    draw.text((gx - 78, gy + 16), "OCCUPANCY", font=F_TINY_B, fill=ORANGE_LIGHT)

    draw.text((2435, 1564), "STATUS: MODERATE CROWDING", font=F_BODY_B, fill=ORANGE_LIGHT)
    draw.text((2435, 1610), "• Driveway Flow: Steady (4 veh/min)", font=F_SMALL, fill=TEXT_SOFT)
    draw.text((2435, 1650), "• Safe Crossing Wait: 62 seconds", font=F_SMALL, fill=TEXT_SOFT)
    draw.text((2435, 1690), "• Safety Copy: Stick to your zone lane", font=F_SMALL, fill=GREEN)
    draw_pill(draw, (2435, 1756), "Assess Situation", F_SMALL_B, BLUE)
    draw_pill(draw, (2685, 1756), "Load Peak Sample", F_SMALL_B, ORANGE, text_color=BG_BLACK)

    # 1-Tap Reports + Badges
    draw.text((2065, 1876), "1-TAP REPORTS & COMMUTER BADGE PROGRESSION", font=F_SMALL_B, fill=BROWN_LIGHT)
    r_items = [
        ("Driveway Blocked (+25 pts)", BROWN_DARK_FILL, BROWN_LIGHT),
        ("Waiting Zone Full (+25 pts)", ORANGE_DARK_FILL, ORANGE_LIGHT),
        ("Bus Arrived (+20 pts)", BLUE_DARK_FILL, BLUE_LIGHT),
        ("Crosswalk Clear (+20 pts)", GREEN_BG, GREEN),
    ]
    for idx, (rlbl, rbg, rfg) in enumerate(r_items):
        rx = 2065 + (idx % 2) * 665
        ry = 1922 + (idx // 2) * 86
        draw_round_card(draw, (rx, ry, rx + 645, ry + 72), radius=14, fill=rbg, outline=rfg, width=2)
        draw.text((rx + 24, ry + 18), rlbl, font=F_BODY_B, fill=rfg)

    draw.text(
        (2065, 2104),
        "Unlockable Badges:  [1] Flow Scout   •   [3] Crosswalk Guardian   •   [5] Peak Hour Hero   •   [8] Transit Legend",
        font=F_TINY_B,
        fill=TEXT_SOFT,
    )

    # -----------------------------------------------------------------------
    # 4. ROW 3: CENTERPIECE SCHEMATIC MAP (LEFT) + WAVES & ROUTES TABLE (RIGHT)
    # -----------------------------------------------------------------------
    # Left: Full Vector Safe-Crossing & Bus Bay Schematic
    draw_round_card(draw, (90, 2210, 2060, 3490), fill=CARD_DARK, outline=BORDER_SLATE, accent_top=ORANGE)
    draw.text((135, 2250), "06 · INTERACTIVE SAFE-CROSSING & BUS BAY ZONE MAP", font=F_EYEBROW, fill=ORANGE)
    draw.text((135, 2286), "Complete Spatial Layout: Academic Quad → Signal Crosswalks → Color Canopies → Bus Bays 1–5", font=F_H2, fill=TEXT_WHITE)

    mx0, my0, mx1, my1 = 135, 2360, 2015, 3365
    draw_round_card(draw, (mx0, my0, mx1, my1), radius=24, fill=(9, 12, 20), outline=BORDER_SLATE, width=3)

    # Academic Quad (Left)
    draw_round_card(draw, (mx0 + 36, my0 + 36, mx0 + 465, my1 - 36), radius=20, fill=(17, 22, 36), outline=BLUE, width=3)
    draw.rounded_rectangle((mx0 + 36, my0 + 36, mx0 + 465, my0 + 110), radius=18, fill=BLUE)
    draw.text((mx0 + 78, my0 + 58), "ACADEMIC QUAD (SAFE)", font=F_BODY_B, fill=TEXT_WHITE)

    draw_round_card(draw, (mx0 + 62, my0 + 138, mx0 + 439, my0 + 370), radius=16, fill=BLUE_DARK_FILL, outline=BLUE_LIGHT, width=2)
    draw.text((mx0 + 92, my0 + 168), "Wave 2 & 3 Staging Plaza", font=F_BODY_B, fill=BLUE_LIGHT)
    draw.text((mx0 + 92, my0 + 214), "Hold clear of the driveway until", font=F_SMALL, fill=TEXT_SOFT)
    draw.text((mx0 + 92, my0 + 248), "your Boarding Pass turns active", font=F_SMALL, fill=TEXT_SOFT)
    draw.ellipse((mx0 + 225, my0 + 305, mx0 + 265, my0 + 345), fill=ORANGE)

    draw_round_card(draw, (mx0 + 62, my0 + 402, mx0 + 439, my0 + 615), radius=16, fill=BROWN_DARK_FILL, outline=BROWN, width=2)
    draw.text((mx0 + 92, my0 + 446), "Protected Sidewalk Spine", font=F_BODY_B, fill=BROWN_LIGHT)
    draw.text((mx0 + 92, my0 + 492), "Guardrail-separated walkway", font=F_SMALL, fill=TEXT_MUTED)
    draw.text((mx0 + 92, my0 + 526), "feeding both crosswalk signals", font=F_SMALL, fill=TEXT_MUTED)

    draw_round_card(draw, (mx0 + 62, my0 + 648, mx0 + 439, my1 - 66), radius=16, fill=ORANGE_DARK_FILL, outline=ORANGE, width=2)
    draw.text((mx0 + 92, my0 + 696), "Main Library & Gate South", font=F_BODY_B, fill=ORANGE_LIGHT)
    draw.text((mx0 + 92, my0 + 742), "Direct safe path to South", font=F_SMALL, fill=TEXT_MUTED)
    draw.text((mx0 + 92, my0 + 776), "Signal Crosswalk & Zone C", font=F_SMALL, fill=TEXT_MUTED)

    # Vehicle Driveway (Center Vertical Corridor)
    dx0, dx1 = mx0 + 515, mx0 + 755
    draw_round_card(draw, (dx0, my0 + 28, dx1, my1 - 28), radius=16, fill=(24, 31, 46), outline=(65, 80, 105), width=2)
    draw_dashed_line(draw, ((dx0 + dx1) // 2, my0 + 115), ((dx0 + dx1) // 2, my1 - 60), fill=ORANGE, width=6, dash=26, gap=20)
    draw.text((dx0 + 54, my0 + 44), "VEHICLE", font=F_SMALL_B, fill=TEXT_WHITE)
    draw.text((dx0 + 42, my0 + 74), "DRIVEWAY", font=F_SMALL_B, fill=ORANGE_LIGHT)

    # Zebra Crosswalks
    for cy_pos in (my0 + 195, my0 + 685):
        draw.rounded_rectangle((dx0 - 16, cy_pos, dx1 + 16, cy_pos + 84), radius=10, fill=(30, 41, 59), outline=ORANGE, width=3)
        for zx in range(dx0 - 6, dx1 + 4, 28):
            draw.rectangle((zx, cy_pos + 8, zx + 14, cy_pos + 76), fill=ORANGE_LIGHT)

    # Waiting Zones A, B, C
    zx0, zx1 = mx0 + 810, mx0 + 1235
    zones = [
        (my0 + 48, my0 + 328, "ZONE A · BROWN CANOPY", "Routes: B-101, B-204", "Capacity: 40 students", BROWN, BROWN_DARK_FILL, BROWN_LIGHT),
        (my0 + 358, my0 + 648, "ZONE B · BLUE PAVILION", "Routes: B-305, B-408", "Capacity: 35 students", BLUE, BLUE_DARK_FILL, BLUE_LIGHT),
        (my0 + 678, my1 - 48, "ZONE C · ORANGE DECK", "Route: B-512", "Capacity: 25 students", ORANGE, ORANGE_DARK_FILL, ORANGE_LIGHT),
    ]
    for zy0, zy1, z_head, z_r, z_c, z_col, z_bg, z_txt in zones:
        draw_round_card(draw, (zx0, zy0, zx1, zy1), radius=18, fill=z_bg, outline=z_col, width=4)
        draw.rounded_rectangle((zx0, zy0, zx1, zy0 + 62), radius=16, fill=z_col)
        draw.text((zx0 + 28, zy0 + 16), z_head, font=F_BODY_B, fill=BG_BLACK if z_col == ORANGE else TEXT_WHITE)
        draw.text((zx0 + 28, zy0 + 92), z_r, font=F_BODY_B, fill=z_txt)
        draw.text((zx0 + 28, zy0 + 138), z_c, font=F_SMALL, fill=TEXT_SOFT)
        draw.text((zx0 + 28, zy0 + 178), "Guardrail-protected boarding island", font=F_TINY, fill=TEXT_MUTED)

    # Bus Bays 1..5
    bx0, bx1 = mx0 + 1285, mx1 - 36
    bays = [
        ("BAY 1 · B-101", "North Campus Express", BROWN, BROWN_LIGHT, True),
        ("BAY 2 · B-204", "Engineering & Hostels", BROWN, BROWN_LIGHT, False),
        ("BAY 3 · B-305", "City Metro Shuttle", BLUE, BLUE_LIGHT, False),
        ("BAY 4 · B-408", "South Gate Loop", BLUE, BLUE_LIGHT, False),
        ("BAY 5 · B-512", "Library & Sports Complex", ORANGE, ORANGE_LIGHT, False),
    ]
    for idx, (b_id, b_name, b_col, b_txt, arrived) in enumerate(bays):
        by0 = my0 + 48 + idx * 182
        by1 = by0 + 154
        draw_round_card(draw, (bx0, by0, bx1, by1), radius=16, fill=(19, 24, 35), outline=b_col, width=3)
        draw.text((bx0 + 26, by0 + 28), b_id, font=F_BODY_B, fill=b_txt)
        draw.text((bx0 + 26, by0 + 76), b_name, font=F_SMALL, fill=TEXT_MUTED)
        draw.ellipse((bx1 - 52, by0 + 56, bx1 - 20, by0 + 88), fill=GREEN if arrived else (51, 65, 85))

    # Animated Safe Walking Path Highlight (Quad -> North Crosswalk -> Zone A -> Bay 1)
    pts = [
        (mx0 + 265, my0 + 325),
        (mx0 + 482, my0 + 325),
        (mx0 + 482, my0 + 237),
        (zx0 + 14, my0 + 237),
        (zx0 + 14, my0 + 125),
        (bx0 - 8, my0 + 125),
    ]
    for i in range(len(pts) - 1):
        draw_dashed_line(draw, pts[i], pts[i + 1], fill=ORANGE, width=10, dash=24, gap=14)
    ax, ay = bx0 - 4, my0 + 125
    draw.polygon([(ax, ay), (ax - 24, ay - 15), (ax - 24, ay + 15)], fill=ORANGE)

    # Crosswalk Label Badges drawn on top of path
    for cy_pos, c_lbl in ((my0 + 195, "NORTH CROSSWALK"), (my0 + 685, "SOUTH CROSSWALK")):
        draw.rounded_rectangle((dx0 + 8, cy_pos + 18, dx1 - 8, cy_pos + 66), radius=10, fill=BG_BLACK, outline=ORANGE, width=2)
        draw.text((dx0 + 24, cy_pos + 28), c_lbl, font=F_TINY_B, fill=ORANGE_LIGHT)

    # Legend below map
    draw.ellipse((145, 3404, 173, 3432), fill=ORANGE)
    draw.text((190, 3400), "Safest Animated Walking Path (Selected Route)", font=F_SMALL_B, fill=ORANGE_LIGHT)
    draw.ellipse((810, 3404, 838, 3432), fill=GREEN)
    draw.text((855, 3400), "Bus Currently Docked at Bay", font=F_SMALL_B, fill=GREEN)
    draw.rectangle((1320, 3404, 1348, 3432), fill=(24, 31, 46), outline=BORDER_SLATE, width=2)
    draw.text((1365, 3400), "Active Vehicle Lane (No Loitering)", font=F_SMALL_B, fill=TEXT_MUTED)

    # Right: Staggered Boarding Wave Pass + 5-Route Schedule Directory
    draw_round_card(draw, (2100, 2210, W - 90, 3490), fill=CARD_DARK, outline=BORDER_BROWN, accent_top=BLUE)
    draw.text((2145, 2250), "07 · STAGGERED WAVE SCHEDULER & ROUTE DIRECTORY", font=F_EYEBROW, fill=ORANGE)
    draw.text((2145, 2286), "Digital Wave Pass & Bus Bay Table", font=F_H2, fill=BLUE_LIGHT)

    # Digital Boarding Pass Preview
    draw_round_card(draw, (2145, 2360, W - 135, 2760), radius=24, fill=(16, 32, 72), outline=ORANGE, width=3)
    draw.text((2182, 2388), "DIGITAL CAMPUS WAVE PASS", font=F_TINY_B, fill=ORANGE_LIGHT)
    draw.text((2182, 2422), "B-101 · North Campus Express", font=F_H3, fill=TEXT_WHITE)
    draw_pill(draw, (W - 345, 2394), "WAVE 1", F_SMALL_B, ORANGE, text_color=BG_BLACK)

    draw_round_card(draw, (2182, 2484, W - 172, 2616), radius=16, fill=(7, 10, 18), outline=BORDER_BROWN, width=2)
    pass_cx = (2182 + (W - 172)) // 2
    draw.text((pass_cx, 2512), "WHEN TO WALK", font=F_TINY_B, fill=ORANGE_LIGHT, anchor="mm")
    draw.text((pass_cx, 2566), "WALK NOW", font=F_H2, fill=GREEN, anchor="mm")

    draw.text((2182, 2642), "Bay: Bay 1   |   Zone: Zone A (Brown Canopy)", font=F_SMALL_B, fill=TEXT_WHITE)
    draw.text((2182, 2682), "Crosswalk: North Signal   |   Pass: CAMPUS-B101-WAVE1", font=F_SMALL, fill=TEXT_SOFT)

    # Complete 5-Route Directory Table
    draw.text((2145, 2800), "ACTIVE CAMPUS ROUTES & BOARDING ASSIGNMENTS", font=F_SMALL_B, fill=BROWN_LIGHT)
    headers = [("ROUTE", 2165), ("DESTINATION", 2305), ("BAY", 2720), ("ZONE", 2855), ("WAVE", 3165)]
    draw_round_card(draw, (2145, 2844, W - 135, 2902), radius=12, fill=CARD_DEEP, outline=BORDER_SLATE, width=2)
    for h_txt, hx in headers:
        draw.text((hx, 2860), h_txt, font=F_TINY_B, fill=ORANGE_LIGHT)

    route_rows = [
        ("B-101", "North Gate & Science Park", "Bay 1", "Zone A (Brown)", "Wave 1 (6m)", BROWN_LIGHT),
        ("B-204", "East Hostels & Engg. Block", "Bay 2", "Zone A (Brown)", "Wave 2 (11m)", BROWN_LIGHT),
        ("B-305", "Central Metro Station", "Bay 3", "Zone B (Blue)", "Wave 2 (15m)", BLUE_LIGHT),
        ("B-408", "South Gate & Medical Wing", "Bay 4", "Zone B (Blue)", "Wave 3 (21m)", BLUE_LIGHT),
        ("B-512", "Main Library & Stadium", "Bay 5", "Zone C (Orange)", "Wave 3 (26m)", ORANGE_LIGHT),
    ]
    ry = 2918
    for r_id, r_dest, r_bay, r_zone, r_wave, r_col in route_rows:
        draw_round_card(draw, (2145, ry, W - 135, ry + 94), radius=14, fill=CARD_ELEVATED, outline=BORDER_SLATE, width=2)
        draw.text((2165, ry + 28), r_id, font=F_BODY_B, fill=r_col)
        draw.text((2305, ry + 30), r_dest, font=F_SMALL, fill=TEXT_WHITE)
        draw.text((2720, ry + 30), r_bay, font=F_SMALL_B, fill=TEXT_SOFT)
        draw.text((2855, ry + 30), r_zone, font=F_SMALL, fill=r_col)
        draw.text((3165, ry + 30), r_wave, font=F_SMALL_B, fill=ORANGE_LIGHT)
        ry += 108

    # -----------------------------------------------------------------------
    # 5. ROW 4: IMPACT ANALYTICS (LEFT) + WHERE USED & FUTURE SCOPE (RIGHT)
    # -----------------------------------------------------------------------
    # Left: Before vs. After Simulation Results
    draw_round_card(draw, (90, 3530, 1960, 4340), fill=CARD_DARK, outline=BORDER_SLATE, accent_top=ORANGE)
    draw.text((135, 3570), "08 · SIMULATED IMPACT ANALYTICS (1,200 PEAK-HOUR RIDERS)", font=F_EYEBROW, fill=ORANGE)
    draw.text((135, 3606), "Measurable Before vs. After Safety & Efficiency Improvements", font=F_H2, fill=TEXT_WHITE)

    impact_rows = [
        ("Avg. Safe Crossing Wait Time", 145, 38, "145 sec", "38 sec", 160, "74% FASTER CROSSING"),
        ("Peak Waiting Zone Occupancy", 118, 64, "118%", "64%", 130, "NO CURB SPILLOVER"),
        ("Pedestrian–Vehicle Conflicts / Hr", 19, 2, "19 events", "2 events", 22, "89% FEWER NEAR-MISSES"),
        ("Average Boarding Time per Bus", 14.5, 5.2, "14.5 min", "5.2 min", 16, "64% QUICKER TURNAROUND"),
        ("Campus Commuter Safety Index", 44, 93, "44 / 100", "93 / 100", 100, "+49 SAFETY SCORE BOOST"),
    ]
    iy = 3684
    for label, bv, av, b_str, a_str, max_v, delta in impact_rows:
        draw_round_card(draw, (135, iy, 1915, iy + 114), radius=16, fill=CARD_ELEVATED, outline=BORDER_SLATE, width=2)
        draw.text((165, iy + 12), label, font=F_BODY_B, fill=BLUE_LIGHT)
        draw_pill(draw, (1500, iy + 10), delta, F_TINY_B, GREEN_BG, text_color=GREEN, pad_x=20, pad_y=6, outline=GREEN)

        draw.text((165, iy + 50), f"Before: {b_str}", font=F_TINY, fill=BROWN_LIGHT)
        bw = max(60, int(1050 * (bv / max_v)))
        draw.rounded_rectangle((380, iy + 52, 380 + 1050, iy + 70), radius=9, fill=BG_BLACK)
        draw.rounded_rectangle((380, iy + 52, 380 + bw, iy + 70), radius=9, fill=BROWN)

        draw.text((165, iy + 78), f"After:  {a_str}", font=F_TINY, fill=ORANGE_LIGHT)
        aw = max(60, int(1050 * (av / max_v)))
        draw.rounded_rectangle((380, iy + 80, 380 + 1050, iy + 98), radius=9, fill=BG_BLACK)
        draw.rounded_rectangle((380, iy + 80, 380 + aw, iy + 98), radius=9, fill=ORANGE)
        iy += 126

    # Right: Where It Can Be Used + Future Roadmap
    draw_round_card(draw, (2000, 3530, W - 90, 4340), fill=CARD_DARK, outline=BORDER_BROWN, accent_top=BROWN)
    draw.text((2045, 3570), "09 · WHERE IT CAN BE USED & FUTURE SCOPE", font=F_EYEBROW, fill=ORANGE)
    draw.text((2045, 3606), "Real-World Venues & Next-Phase Roadmap", font=F_H2, fill=BROWN_LIGHT)

    venues = [
        ("University & College Terminals", BLUE, "Manages class-dismissal surges across academic blocks, hostels & multi-bay loops."),
        ("K–12 School Dismissal & Pickup", ORANGE, "Coordinates parent vehicle lanes & school buses with staggered student release."),
        ("Tech Parks & Hospital Shuttles", BROWN, "Separates high-footfall employee walkways from continuous metro feeder driveways."),
        ("Stadiums & Transit Interchanges", BLUE, "Scales rapidly for graduation days, campus fests & event shuttle queues."),
    ]
    vy = 3684
    for idx, (vt, vc, vd) in enumerate(venues):
        vx = 2045 + (idx % 2) * 680
        vy_box = vy + (idx // 2) * 214
        draw_round_card(draw, (vx, vy_box, vx + 655, vy_box + 194), radius=18, fill=CARD_ELEVATED, outline=vc, width=2)
        draw.text((vx + 24, vy_box + 20), vt, font=F_BODY_B, fill=ORANGE_LIGHT if vc == ORANGE else (BLUE_LIGHT if vc == BLUE else BROWN_LIGHT))
        draw_wrapped(draw, (vx + 24, vy_box + 66), vd, F_SMALL, max_width=605, fill=TEXT_SOFT, line_gap=8)

    # Future Scope Card
    draw_round_card(draw, (2045, 4120, W - 135, 4305), radius=18, fill=CARD_DEEP, outline=ORANGE, width=2)
    draw.text((2075, 4140), "FUTURE SCOPE & SCALABILITY", font=F_BODY_B, fill=ORANGE_LIGHT)
    draw_wrapped(
        draw,
        (2075, 4182),
        "• IoT & Edge Camera Occupancy Counters   • Live Bus GPS Telemetry Sync   • Mobile Push Alerts (T-5 min Walk Notice)   • University SSO & Historical Peak Heatmaps",
        F_SMALL,
        max_width=1260,
        fill=TEXT_SOFT,
        line_gap=8,
    )

    # -----------------------------------------------------------------------
    # 6. ROW 5: FIVE MODULES STRIP (y: 4380 .. 4795) & A3 FOOTER (4825..4925)
    # -----------------------------------------------------------------------
    draw_round_card(draw, (90, 4376, W - 90, 4798), fill=CARD_DARK, outline=BORDER_SLATE, accent_top=BLUE)
    draw.text((135, 4412), "10 · FIVE INTEGRATED WEB MODULES SUMMARY", font=F_EYEBROW, fill=ORANGE)

    mods = [
        ("1. Live Dashboard", BLUE, "Real-time density gauge, driveway throughput, safe wait-time & observation simulator."),
        ("2. Safe-Crossing Map", ORANGE, "Route filters (B-101 to B-512) animating exact walking path & waiting canopy."),
        ("3. Wave Scheduler", BROWN, "Staggered Wave 1–3 groups with live MM:SS countdown & digital boarding pass."),
        ("4. Quick Reporter", ORANGE, "1-tap student alerts updating live metrics & awarding commuter badges."),
        ("5. Impact Analytics", BLUE, "Spatial/temporal solution overview & simulated before-vs-after benchmarks."),
    ]
    mw = 626
    gap = 27
    mx = 135
    for m_title, m_col, m_desc in mods:
        draw_round_card(draw, (mx, 4464, mx + mw, 4762), radius=18, fill=CARD_ELEVATED, outline=m_col, width=3)
        draw.text((mx + 24, 4492), m_title, font=F_H3, fill=ORANGE_LIGHT if m_col == ORANGE else (BLUE_LIGHT if m_col == BLUE else BROWN_LIGHT))
        draw_wrapped(draw, (mx + 24, 4548), m_desc, F_SMALL, max_width=mw - 48, fill=TEXT_SOFT, line_gap=9)
        mx += mw + gap

    # A3 Footer
    draw_round_card(draw, (90, 4828, W - 90, 4928), radius=18, fill=(11, 14, 22), outline=BORDER_BROWN, width=2)
    draw.text(
        (135, 4860),
        "CAMPUS TRANSIT FLOW   |   Run Locally: python app.py  →  http://127.0.0.1:5000   |   Tests: python -m unittest discover -s tests -v",
        font=F_BODY_B,
        fill=TEXT_SOFT,
    )
    draw.text((2730, 4860), "A3 Print (297×420 mm · 300 DPI)", font=F_BODY_B, fill=ORANGE_LIGHT)

    img.save(str(output_png), format="PNG", dpi=(300, 300))
    img.save(str(output_jpg), format="JPEG", quality=96, dpi=(300, 300))
    img.save(str(output_pdf), format="PDF", resolution=300.0)


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent
    png_path = base_dir / "Campus_Transit_Flow_Poster.png"
    jpg_path = base_dir / "Campus_Transit_Flow_Poster.jpg"
    pdf_path = base_dir / "Campus_Transit_Flow_Poster_A3.pdf"
    build_a3_poster(png_path, jpg_path, pdf_path)
    print(f"Generated A3 300 DPI posters ({W}x{H}): {png_path}, {jpg_path}, {pdf_path}")
