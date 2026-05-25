#!/usr/bin/env python3
"""
Max and the Big Machines
A print-ready illustrated children's book generated entirely from geometric
shapes with reportlab. No external image assets are used.

Output: max_and_the_big_machines.pdf
Format: US Letter (8.5 x 11"), portrait, 16 pages (saddle-stitch friendly:
        front cover + title + 12 story pages + colophon + back cover).
Style:  thick black outlines, bright fills, white backgrounds, ink-light.
"""

import math
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, black, white, Color
from reportlab.lib.pagesizes import letter

# ----------------------------------------------------------------------------
# Page + palette
# ----------------------------------------------------------------------------
PAGE_W, PAGE_H = letter            # 612 x 792 pts
CX = PAGE_W / 2.0

FONT_BODY = "Helvetica-Bold"
FONT_DISP = "Helvetica-Bold"

INK        = HexColor("#222222")   # outlines (soft black, ink-light)
NAVY       = HexColor("#1F2A44")   # reader text
SKY        = HexColor("#FFFFFF")   # white backgrounds
ROAD       = HexColor("#E6E7EC")
ROADLINE   = HexColor("#F4C430")
CURB       = HexColor("#D6D8DE")

RED        = HexColor("#E63B2E")
RED_DK     = HexColor("#B5271C")
YELLOW     = HexColor("#F4C430")
ORANGE     = HexColor("#F08A24")
GRAY       = HexColor("#9AA0A6")
GRAY_DK    = HexColor("#5F6368")
GRAY_LT    = HexColor("#D9DCE1")
GREEN      = HexColor("#3FA34D")
GREEN_DK   = HexColor("#2E7D32")
CREAM      = HexColor("#FFFDF5")
PINK       = HexColor("#F58BB0")
MINT       = HexColor("#7FD1AE")
SKYBLUE    = HexColor("#5BB7E8")
BLUE       = HexColor("#2D5BA3")
BROWN      = HexColor("#6B4226")
SKIN       = HexColor("#F3C8A0")
SKIN_DK    = HexColor("#D9A878")
TIRE       = HexColor("#3A3A3A")
HUB        = HexColor("#C9CDD3")
DIRT       = HexColor("#B07B43")
DIRT_DK    = HexColor("#8A5E30")
WATER      = HexColor("#7FC9F2")
SHADOW     = HexColor("#ECEDF1")

OUT = "max_and_the_big_machines.pdf"


# ----------------------------------------------------------------------------
# Low-level drawing helpers
# ----------------------------------------------------------------------------
def setup(c):
    c.setLineJoin(1)   # round joins
    c.setLineCap(1)    # round caps


def shape_style(c, fill, lw=4, stroke=INK):
    c.setFillColor(fill)
    c.setStrokeColor(stroke)
    c.setLineWidth(lw)


def rrect(c, x, y, w, h, r, fill, lw=4, stroke=INK):
    shape_style(c, fill, lw, stroke)
    c.roundRect(x, y, w, h, r, stroke=1, fill=1)


def rect(c, x, y, w, h, fill, lw=4, stroke=INK):
    shape_style(c, fill, lw, stroke)
    c.rect(x, y, w, h, stroke=1, fill=1)


def circ(c, x, y, r, fill, lw=4, stroke=INK):
    shape_style(c, fill, lw, stroke)
    c.circle(x, y, r, stroke=1, fill=1)


def ellip(c, cx, cy, rx, ry, fill, lw=4, stroke=INK):
    shape_style(c, fill, lw, stroke)
    c.ellipse(cx - rx, cy - ry, cx + rx, cy + ry, stroke=1, fill=1)


def poly(c, pts, fill, lw=4, stroke=INK, close=True):
    shape_style(c, fill, lw, stroke)
    p = c.beginPath()
    p.moveTo(*pts[0])
    for pt in pts[1:]:
        p.lineTo(*pt)
    if close:
        p.close()
    c.drawPath(p, stroke=1, fill=1)


def stroke_curve(c, pts, lw=4, stroke=INK):
    """pts = [start, (c1,c2,end), ...] sequence of cubic beziers."""
    c.setStrokeColor(stroke)
    c.setLineWidth(lw)
    p = c.beginPath()
    p.moveTo(*pts[0])
    for seg in pts[1:]:
        (c1, c2, end) = seg
        p.curveTo(c1[0], c1[1], c2[0], c2[1], end[0], end[1])
    c.drawPath(p, stroke=1, fill=0)


def line(c, x1, y1, x2, y2, lw=4, stroke=INK):
    c.setStrokeColor(stroke)
    c.setLineWidth(lw)
    c.line(x1, y1, x2, y2)


def wheels(c, centers, r):
    for (x, y) in centers:
        circ(c, x, y, r, TIRE, lw=3)
        circ(c, x, y, r * 0.45, HUB, lw=2)


# ----------------------------------------------------------------------------
# Cartoon face (eyes, brows, mouth) — gives vehicles personality
# ----------------------------------------------------------------------------
def face(c, cx, cy, s=1.0, mood="happy", look=(0, 0)):
    eye_dx = 17 * s
    eye_r = 13 * s
    pr = eye_r * 0.46
    lx, ly = look
    for sign in (-1, 1):
        ex = cx + sign * eye_dx
        circ(c, ex, cy, eye_r, white, lw=2.4)
        circ(c, ex + lx * pr * 0.9, cy + ly * pr * 0.9, pr, INK, lw=0, stroke=INK)

    # brows
    bw = 13 * s
    by = cy + eye_r + 5 * s
    if mood in ("mad", "worried"):
        for sign in (-1, 1):
            ex = cx + sign * eye_dx
            line(c, ex - bw * 0.5, by + sign * 0 + (3 * s if mood == "mad" else -2 * s),
                 ex + bw * 0.5, by - (4 * s if mood == "mad" else -5 * s),
                 lw=3.2 * s)
            # mirror inner-down for mad
        if mood == "mad":
            line(c, cx - eye_dx - bw * 0.5, by - 4 * s, cx - eye_dx + bw * 0.5, by + 3 * s, lw=3.2 * s)
            line(c, cx + eye_dx + bw * 0.5, by - 4 * s, cx + eye_dx - bw * 0.5, by + 3 * s, lw=3.2 * s)
    elif mood in ("surprised", "joy", "grin"):
        for sign in (-1, 1):
            ex = cx + sign * eye_dx
            stroke_curve(c, [(ex - bw * 0.5, by - 1 * s),
                             ((ex - bw * 0.2, by + 4 * s), (ex + bw * 0.2, by + 4 * s),
                              (ex + bw * 0.5, by - 1 * s))], lw=3 * s)

    # mouth
    mouth(c, cx, cy - 20 * s, 34 * s, mood, s)


def mouth(c, cx, cy, w, mood, s=1.0):
    lw = max(2.5, 3.4 * s)
    if mood in ("happy",):
        stroke_curve(c, [(cx - w / 2, cy + 4 * s),
                         ((cx - w / 4, cy - 9 * s), (cx + w / 4, cy - 9 * s),
                          (cx + w / 2, cy + 4 * s))], lw=lw)
    elif mood in ("grin", "joy"):
        # open happy mouth
        shape_style(c, RED_DK, lw, INK)
        p = c.beginPath()
        p.moveTo(cx - w / 2, cy + 5 * s)
        p.curveTo(cx - w / 4, cy - 16 * s, cx + w / 4, cy - 16 * s, cx + w / 2, cy + 5 * s)
        p.close()
        c.drawPath(p, stroke=1, fill=1)
        # tongue
        ellip(c, cx, cy - 9 * s, w * 0.22, 5 * s, PINK, lw=1.6)
    elif mood in ("worried", "sad"):
        stroke_curve(c, [(cx - w / 2, cy - 6 * s),
                         ((cx - w / 4, cy + 6 * s), (cx + w / 4, cy + 6 * s),
                          (cx + w / 2, cy - 6 * s))], lw=lw)
    elif mood == "surprised":
        ellip(c, cx, cy - 3 * s, 9 * s, 11 * s, RED_DK, lw=2.4)
    elif mood == "confused":
        stroke_curve(c, [(cx - w / 2, cy - 4 * s),
                         ((cx - w / 6, cy + 6 * s), (cx + w / 6, cy - 8 * s),
                          (cx + w / 2, cy + 3 * s))], lw=lw)
    elif mood == "mad":
        line(c, cx - w / 2, cy - 2 * s, cx + w / 2, cy - 2 * s, lw=lw)
    else:
        stroke_curve(c, [(cx - w / 2, cy + 2 * s),
                         ((cx - w / 4, cy - 7 * s), (cx + w / 4, cy - 7 * s),
                          (cx + w / 2, cy + 2 * s))], lw=lw)


# ----------------------------------------------------------------------------
# Decorations: sparkles, motion lines, sweat, splats
# ----------------------------------------------------------------------------
def sparkle(c, x, y, r, color=YELLOW):
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i
        rr = r if i % 2 == 0 else r * 0.4
        pts.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
    poly(c, pts, color, lw=2.2)


def motion_lines(c, x, y, length, n=3, gap=10, lw=3.5, color=INK):
    for i in range(n):
        yy = y + i * gap
        line(c, x, yy, x + length, yy, lw=lw, stroke=color)


def sweat(c, x, y, s=1.0, color=SKYBLUE):
    poly(c, [(x, y + 12 * s), (x - 6 * s, y - 2 * s), (x + 6 * s, y - 2 * s)], color, lw=2)
    circ(c, x, y - 4 * s, 6 * s, color, lw=2)


def dirt_pile(c, x, y, w, h):
    shape_style(c, DIRT, 4, INK)
    p = c.beginPath()
    p.moveTo(x - w / 2, y)
    p.curveTo(x - w / 3, y + h, x - w / 6, y + h, x, y + h * 0.9)
    p.curveTo(x + w / 6, y + h, x + w / 3, y + h * 0.6, x + w / 2, y)
    p.close()
    c.drawPath(p, stroke=1, fill=1)
    for (dx, dy) in [(-w * 0.2, h * 0.4), (w * 0.18, h * 0.3), (0, h * 0.6)]:
        circ(c, x + dx, y + dy, 5, DIRT_DK, lw=1.6)


# ----------------------------------------------------------------------------
# Wobbly display lettering for the HUGE sound words
# ----------------------------------------------------------------------------
def _stroked_text_at(c, ch, font, size, fill, stroke, lw):
    c.setLineWidth(lw)
    c.setFillColor(fill)
    c.setStrokeColor(stroke)
    to = c.beginText(0, 0)
    to.setFont(font, size)
    to.setTextRenderMode(2)  # fill then stroke -> outlined letters
    to.textOut(ch)
    c.drawText(to)


def wobbly_text(c, text, cx, cy, size, fill, stroke=INK, lw=None,
                amp=9, font=FONT_DISP, spacing=1.0):
    if lw is None:
        lw = max(2.2, size * 0.035)
    widths = [c.stringWidth(ch if ch != " " else " ", font, size) for ch in text]
    gap = size * 0.04 * spacing
    total = sum(widths) + gap * (len(text) - 1)
    x = cx - total / 2.0
    for i, ch in enumerate(text):
        w = widths[i]
        if ch == " ":
            x += w + gap
            continue
        ang = amp * (1 if i % 2 == 0 else -1) * (0.7 + 0.3 * ((i % 3) / 2.0))
        bob = (size * 0.05) * (1 if i % 2 == 0 else -1)
        c.saveState()
        c.translate(x + w / 2.0, cy + bob)
        c.rotate(ang)
        c.translate(-w / 2.0, 0)
        _stroked_text_at(c, ch, font, size, fill, stroke, lw)
        c.restoreState()
        x += w + gap


def reader_text(c, text, y=86, size=30, color=NAVY):
    c.setFillColor(color)
    c.setFont(FONT_BODY, size)
    c.drawCentredString(CX, y, text)


def speech_bubble(c, x, y, text, size=22, tail=(0, -1), maxw=None):
    c.setFont(FONT_BODY, size)
    tw = c.stringWidth(text, FONT_BODY, size)
    padx, pady = 16, 12
    w = tw + padx * 2
    h = size + pady * 2
    rrect(c, x - w / 2, y - h / 2, w, h, 12, white, lw=3)
    # tail
    tx = x + tail[0] * w * 0.2
    ty = y - h / 2
    poly(c, [(tx - 8, ty + 2), (tx + 8, ty + 2), (tx + tail[0] * 18, ty - 16 * (1 if tail[1] < 0 else -1))],
         white, lw=3)
    # cover seam
    rect(c, x - w / 2 + 3, y - h / 2 + 3, w - 6, 6, white, lw=0, stroke=white)
    c.setFillColor(NAVY)
    c.setFont(FONT_BODY, size)
    c.drawCentredString(x, y - size * 0.34, text)


# ----------------------------------------------------------------------------
# Background helpers
# ----------------------------------------------------------------------------
def page_bg(c):
    c.setFillColor(SKY)
    c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)


def trim_border(c):
    c.setStrokeColor(GRAY_LT)
    c.setLineWidth(1.2)
    c.rect(22, 22, PAGE_W - 44, PAGE_H - 44, stroke=1, fill=0)


def road(c, y, h=120):
    rect(c, 0, y, PAGE_W, h, ROAD, lw=0, stroke=ROAD)
    line(c, 0, y + h, PAGE_W, y + h, lw=3, stroke=GRAY_LT)
    line(c, 0, y, PAGE_W, y, lw=3, stroke=GRAY_LT)
    # dashed center line
    c.setStrokeColor(ROADLINE)
    c.setLineWidth(6)
    c.setDash(26, 22)
    c.line(0, y + h / 2, PAGE_W, y + h / 2)
    c.setDash()


def ground_shadow(c, cx, y, w):
    ellip(c, cx, y, w / 2, w * 0.09, SHADOW, lw=0, stroke=SHADOW)


# ----------------------------------------------------------------------------
# Character: Max
# ----------------------------------------------------------------------------
def draw_max(c, x, y, s=1.0, mood="joy", arms="up"):
    """x,y = feet center. Draws a small boy."""
    # body
    rrect(c, x - 26 * s, y + 26 * s, 52 * s, 70 * s, 18 * s, SKYBLUE, lw=3.5)
    # legs
    rrect(c, x - 20 * s, y - 2 * s, 16 * s, 34 * s, 7 * s, NAVY, lw=3)
    rrect(c, x + 4 * s, y - 2 * s, 16 * s, 34 * s, 7 * s, NAVY, lw=3)
    # shoes
    rrect(c, x - 24 * s, y - 8 * s, 22 * s, 12 * s, 5 * s, RED, lw=2.6)
    rrect(c, x + 2 * s, y - 8 * s, 22 * s, 12 * s, 5 * s, RED, lw=2.6)
    # arms
    if arms == "up":
        rrect(c, x - 40 * s, y + 60 * s, 16 * s, 44 * s, 8 * s, SKYBLUE, lw=3)
        rrect(c, x + 24 * s, y + 60 * s, 16 * s, 44 * s, 8 * s, SKYBLUE, lw=3)
        circ(c, x - 32 * s, y + 108 * s, 9 * s, SKIN, lw=2.6)
        circ(c, x + 32 * s, y + 108 * s, 9 * s, SKIN, lw=2.6)
    else:
        rrect(c, x - 40 * s, y + 40 * s, 16 * s, 44 * s, 8 * s, SKYBLUE, lw=3)
        rrect(c, x + 24 * s, y + 40 * s, 16 * s, 44 * s, 8 * s, SKYBLUE, lw=3)
        circ(c, x - 34 * s, y + 42 * s, 9 * s, SKIN, lw=2.6)
        circ(c, x + 34 * s, y + 42 * s, 9 * s, SKIN, lw=2.6)
    # head
    hy = y + 128 * s
    circ(c, x, hy, 34 * s, SKIN, lw=3.5)
    # hair (brown cap)
    shape_style(c, BROWN, 3, INK)
    p = c.beginPath()
    p.moveTo(x - 34 * s, hy + 6 * s)
    p.curveTo(x - 36 * s, hy + 40 * s, x + 36 * s, hy + 40 * s, x + 34 * s, hy + 6 * s)
    p.curveTo(x + 22 * s, hy + 20 * s, x + 10 * s, hy + 14 * s, x + 2 * s, hy + 22 * s)
    p.curveTo(x - 8 * s, hy + 14 * s, x - 22 * s, hy + 20 * s, x - 34 * s, hy + 6 * s)
    p.close()
    c.drawPath(p, stroke=1, fill=1)
    # eyes (brown)
    eye_dx = 12 * s
    for sign in (-1, 1):
        ex = x + sign * eye_dx
        circ(c, ex, hy - 2 * s, 8.5 * s, white, lw=2)
        circ(c, ex, hy - 2 * s, 4 * s, BROWN, lw=0, stroke=BROWN)
        circ(c, ex, hy - 2 * s, 1.7 * s, INK, lw=0, stroke=INK)
    if mood in ("joy", "grin", "wide"):
        for sign in (-1, 1):
            ex = x + sign * eye_dx
            stroke_curve(c, [(ex - 9 * s, hy + 12 * s),
                             ((ex - 3 * s, hy + 17 * s), (ex + 3 * s, hy + 17 * s),
                              (ex + 9 * s, hy + 12 * s))], lw=2.4)
    # cheeks
    circ(c, x - 22 * s, hy - 12 * s, 6 * s, PINK, lw=0, stroke=PINK)
    circ(c, x + 22 * s, hy - 12 * s, 6 * s, PINK, lw=0, stroke=PINK)
    # mouth
    if mood == "wide":
        ellip(c, x, hy - 16 * s, 9 * s, 11 * s, RED_DK, lw=2.4)
    else:
        shape_style(c, RED_DK, 2.6, INK)
        p = c.beginPath()
        p.moveTo(x - 16 * s, hy - 12 * s)
        p.curveTo(x - 8 * s, hy - 26 * s, x + 8 * s, hy - 26 * s, x + 16 * s, hy - 12 * s)
        p.close()
        c.drawPath(p, stroke=1, fill=1)


# ----------------------------------------------------------------------------
# Vehicles  (each drawn in a LOCAL frame: ground at y=0, facing right)
# Returns nominal (width, height) used for scaling.
# ----------------------------------------------------------------------------
def fire_truck(c, mood="happy", look=(0, 0)):
    wr = 27
    wheels(c, [(72, wr), (236, wr)], wr)
    # body
    rrect(c, 12, wr - 4, 210, 66, 12, RED, lw=4)
    # cab
    rrect(c, 196, wr - 4, 92, 104, 14, RED, lw=4)
    # windshield / face
    rrect(c, 210, 70, 64, 40, 8, SKYBLUE, lw=3)
    face(c, 242, 88, 0.85, mood, look)
    # ladder
    rrect(c, 28, 86, 150, 16, 4, GRAY_LT, lw=3)
    for i in range(6):
        line(c, 40 + i * 24, 86, 40 + i * 24, 102, lw=2.4, stroke=GRAY_DK)
    # light bar
    rrect(c, 214, 112, 56, 14, 5, YELLOW, lw=2.6)
    circ(c, 226, 119, 7, RED, lw=2)
    circ(c, 258, 119, 7, BLUE, lw=2)
    # emblem
    circ(c, 110, 30, 18, white, lw=3)
    c.setFillColor(RED_DK); c.setFont(FONT_BODY, 18)
    c.drawCentredString(110, 24, "1")
    return (300, 130)


def fire_hose_spray(c, x0, y0, angle=20, length=170):
    """Draw an arc of water from a nozzle at (x0,y0)."""
    a = math.radians(angle)
    end = (x0 + length * math.cos(a), y0 + length * math.sin(a) - length * 0.25)
    mid1 = (x0 + length * 0.35, y0 + length * 0.55)
    mid2 = (x0 + length * 0.7, y0 + length * 0.4)
    c.setStrokeColor(WATER); c.setLineWidth(10)
    p = c.beginPath(); p.moveTo(x0, y0)
    p.curveTo(mid1[0], mid1[1], mid2[0], mid2[1], end[0], end[1])
    c.drawPath(p, stroke=1, fill=0)
    for (dx, dy, r) in [(0, 0, 6), (18, 10, 5), (-14, 16, 5)]:
        circ(c, end[0] + dx, end[1] + dy, r, WATER, lw=1.6)


def dump_truck(c, mood="worried", look=(0, 0), tipped=True):
    wr = 28
    wheels(c, [(70, wr), (150, wr), (250, wr)], wr)
    # chassis
    rrect(c, 30, wr - 2, 250, 22, 6, GRAY_DK, lw=3.5)
    # cab (front right)
    rrect(c, 214, wr + 14, 78, 84, 12, ORANGE, lw=4)
    rrect(c, 226, wr + 56, 52, 34, 7, SKYBLUE, lw=3)
    face(c, 252, wr + 73, 0.78, mood, look)
    # tilted bed
    if tipped:
        c.saveState()
        c.translate(60, wr + 20)
        c.rotate(16)
        rrect(c, 0, 0, 170, 70, 8, YELLOW, lw=4)
        c.restoreState()
    else:
        rrect(c, 36, wr + 18, 170, 60, 8, YELLOW, lw=4)
    return (300, 140)


def cement_mixer(c, mood="confused", look=(0, 0), spin=0):
    wr = 28
    wheels(c, [(70, wr), (150, wr), (236, wr)], wr)
    rrect(c, 30, wr - 2, 250, 20, 6, GRAY_DK, lw=3.5)
    # cab
    rrect(c, 214, wr + 12, 80, 84, 12, GRAY, lw=4)
    rrect(c, 226, wr + 54, 54, 32, 7, SKYBLUE, lw=3)
    face(c, 253, wr + 70, 0.78, mood, look)
    # drum
    cxx, cyy = 120, wr + 60
    ellip(c, cxx, cyy, 78, 56, GRAY_LT, lw=4)
    # spiral stripes
    c.setStrokeColor(GRAY_DK); c.setLineWidth(4)
    for k in range(-2, 3):
        off = k * 22 + spin
        p = c.beginPath()
        p.moveTo(cxx - 70, cyy + off * 0.4)
        p.curveTo(cxx - 20, cyy + off, cxx + 20, cyy - off, cxx + 70, cyy - off * 0.4)
        c.drawPath(p, stroke=1, fill=0)
    ellip(c, cxx, cyy, 78, 56, None if False else Color(0, 0, 0, 0), lw=4)  # re-outline
    # funnel
    poly(c, [(40, wr + 70), (40, wr + 110), (70, wr + 92)], GRAY, lw=3)
    return (300, 150)


def garbage_truck(c, mood="grin", look=(0, 0)):
    wr = 28
    wheels(c, [(74, wr), (236, wr)], wr)
    rrect(c, 24, wr - 2, 264, 24, 6, GRAY_DK, lw=3.5)
    # big body
    rrect(c, 20, wr + 16, 200, 86, 10, GREEN, lw=4)
    # cab (front right)
    rrect(c, 214, wr + 16, 78, 84, 12, GREEN_DK, lw=4)
    rrect(c, 226, wr + 56, 54, 32, 7, SKYBLUE, lw=3)
    face(c, 253, wr + 72, 0.78, mood, look)
    # rear chompy loader (left)
    poly(c, [(6, wr + 24), (52, wr + 24), (52, wr + 96), (6, wr + 110)], GREEN_DK, lw=4)
    # mouth opening with teeth
    rect(c, 6, wr + 50, 40, 26, INK, lw=2, stroke=INK)
    for i in range(4):
        poly(c, [(10 + i * 11, wr + 76), (15 + i * 11, wr + 62), (20 + i * 11, wr + 76)], white, lw=1.6)
    # detail band
    rect(c, 30, wr + 40, 180, 8, GREEN_DK, lw=0, stroke=GREEN_DK)
    return (300, 150)


def cone(c, x, y, s=1.0, eaten=False):
    poly(c, [(x - 16 * s, y), (x + 16 * s, y), (x + 9 * s, y + 34 * s), (x - 9 * s, y + 34 * s)],
         ORANGE, lw=3)
    rect(c, x - 20 * s, y - 6 * s, 40 * s, 8 * s, ORANGE, lw=2.6)
    rect(c, x - 11 * s, y + 14 * s, 22 * s, 7 * s, white, lw=0, stroke=white)


def ambulance(c, mood="worried", look=(0, 0)):
    wr = 26
    wheels(c, [(78, wr), (224, wr)], wr)
    rrect(c, 20, wr - 2, 268, 96, 12, CREAM, lw=4)
    # cab window + body window
    rrect(c, 214, wr + 50, 64, 34, 7, SKYBLUE, lw=3)
    rect(c, 40, wr + 50, 120, 34, CREAM, lw=3)
    face(c, 244, wr + 67, 0.74, mood, look)
    # red cross
    rect(c, 96, wr + 22, 14, 38, RED, lw=2, stroke=RED)
    rect(c, 84, wr + 34, 38, 14, RED, lw=2, stroke=RED)
    # red stripe
    rect(c, 20, wr + 14, 268, 10, RED, lw=0, stroke=RED)
    # light bar
    rrect(c, 120, wr + 92, 60, 14, 5, white, lw=2.6)
    circ(c, 134, wr + 99, 6, RED, lw=1.6)
    circ(c, 166, wr + 99, 6, BLUE, lw=1.6)
    return (300, 140)


def ice_cream_truck(c, mood="happy", look=(0, 0)):
    wr = 24
    wheels(c, [(74, wr), (214, wr)], wr)
    rrect(c, 24, wr - 2, 252, 92, 12, CREAM, lw=4)
    # serving window
    rrect(c, 40, wr + 40, 100, 40, 6, SKYBLUE, lw=3)
    rect(c, 40, wr + 36, 100, 8, PINK, lw=2)
    # cab window + face
    rrect(c, 210, wr + 44, 56, 34, 7, SKYBLUE, lw=3)
    face(c, 238, wr + 61, 0.72, mood, look)
    # sprinkle stripe
    for i in range(14):
        cc = [PINK, MINT, YELLOW, SKYBLUE][i % 4]
        line(c, 30 + i * 17, wr + 86, 36 + i * 17, wr + 92, lw=3, stroke=cc)
    # giant cone on roof
    bx, by = 150, wr + 94
    poly(c, [(bx - 26, by), (bx + 26, by), (bx, by - 46)], ORANGE, lw=3)
    # waffle lines
    c.setStrokeColor(DIRT_DK); c.setLineWidth(1.4)
    for k in range(-2, 3):
        c.line(bx + k * 10, by, bx + k * 6, by - 30)
    circ(c, bx - 10, by + 16, 16, PINK, lw=3)
    circ(c, bx + 10, by + 16, 16, MINT, lw=3)
    circ(c, bx, by + 28, 16, CREAM, lw=3)
    circ(c, bx, by + 44, 5, RED, lw=2)  # cherry
    return (300, 150)


def mail_truck(c, mood="happy", look=(0, 0)):
    wr = 24
    wheels(c, [(70, wr), (190, wr)], wr)
    rrect(c, 24, wr - 2, 220, 84, 10, white, lw=4)
    rrect(c, 178, wr + 40, 56, 32, 7, SKYBLUE, lw=3)
    face(c, 206, wr + 56, 0.7, mood, look)
    rect(c, 24, wr + 30, 150, 14, BLUE, lw=0, stroke=BLUE)
    # envelope logo
    rect(c, 64, wr + 46, 44, 30, CREAM, lw=2.6)
    poly(c, [(64, wr + 76), (86, wr + 58), (108, wr + 76)], CREAM, lw=2.4, stroke=INK)
    return (270, 130)


def placed(c, fn, x, y, scale=1.0, rot=0, **kw):
    c.saveState()
    c.translate(x, y)
    if rot:
        c.rotate(rot)
    if scale != 1.0:
        c.scale(scale, scale)
    fn(c, **kw)
    c.restoreState()


# ----------------------------------------------------------------------------
# Window helper (Max watching from inside)
# ----------------------------------------------------------------------------
def window_frame(c, x, y, w, h, wall=CREAM):
    rect(c, x - 18, y - 18, w + 36, h + 36, wall, lw=4)        # wall
    rect(c, x, y, w, h, SKYBLUE, lw=4)                          # glass (sky)
    return (x, y, w, h)


def window_bars(c, x, y, w, h):
    line(c, x + w / 2, y, x + w / 2, y + h, lw=6, stroke=CREAM)
    line(c, x, y + h / 2, x + w, y + h / 2, lw=6, stroke=CREAM)
    rect(c, x, y, w, h, Color(0, 0, 0, 0), lw=4)


# ----------------------------------------------------------------------------
# PAGES
# ----------------------------------------------------------------------------
def page_cover(c):
    page_bg(c)
    # ---- Title ----
    wobbly_text(c, "MAX", CX, PAGE_H - 70, 66, YELLOW, INK, amp=8)
    c.setFillColor(NAVY); c.setFont(FONT_BODY, 25)
    c.drawCentredString(CX, PAGE_H - 104, "and the BIG MACHINES")

    # ---- House wall + roof, with Max at the window (upper third) ----
    wallx, wally, wallw, wallh = 150, 432, 312, 176
    # roof
    poly(c, [(wallx - 24, wally + wallh), (CX, wally + wallh + 48),
             (wallx + wallw + 24, wally + wallh)], RED, lw=4)
    rrect(c, wallx, wally, wallw, wallh, 10, CREAM, lw=4)
    # window glass
    gx, gy, gw, gh = wallx + 44, wally + 26, wallw - 88, wallh - 52
    rect(c, gx, gy, gw, gh, SKYBLUE, lw=4)
    window_bars(c, gx, gy, gw, gh)
    # Max pressed to the glass, pure joy
    draw_max(c, gx + gw / 2, gy - 2, 0.52, mood="wide", arms="up")
    for (sx, sy, r) in [(wallx - 14, wally + wallh - 6, 11),
                        (wallx + wallw + 14, wally + wallh - 26, 12),
                        (wallx + wallw + 16, wally + 30, 9)]:
        sparkle(c, sx, sy, r)

    # ---- Street with the six big machines (outside) ----
    road(c, 168, 138)
    # back row (smaller, higher)
    placed(c, dump_truck, 30, 286, 0.42, mood="happy", tipped=False)
    placed(c, cement_mixer, 230, 286, 0.42, mood="happy")
    placed(c, ambulance, 412, 288, 0.42, mood="happy")
    # front row (bigger, on the road)
    placed(c, fire_truck, 6, 182, 0.52, mood="grin", look=(0.3, 0))
    placed(c, garbage_truck, 214, 182, 0.52, mood="grin")
    placed(c, ice_cream_truck, 412, 182, 0.52, mood="happy")

    reader_text(c, "A story about the best day ever.", y=64, size=22)
    trim_border(c)
    c.showPage()


def page_title(c):
    page_bg(c)
    c.setFillColor(NAVY); c.setFont(FONT_BODY, 46)
    c.drawCentredString(CX, PAGE_H - 230, "Max")
    c.setFont(FONT_BODY, 30)
    c.drawCentredString(CX, PAGE_H - 270, "and the Big Machines")
    placed(c, fire_truck, CX - 150, PAGE_H / 2 - 70, 1.0, mood="happy")
    c.setFillColor(GRAY_DK); c.setFont("Helvetica", 14)
    c.drawCentredString(CX, 150, "Written and illustrated with shapes, circles, and a lot of HONKS.")
    c.drawCentredString(CX, 128, "For everyone who has ever loved a big machine.")
    trim_border(c)
    c.showPage()


def scene_intro(c):
    # 1. Max wakes up, looks outside, eyes WIDE
    page_bg(c)
    road(c, 150, 110)
    # house interior on right, window showing street
    wx, wy, ww, wh = 96, 300, 230, 250
    rrect(c, 70, 280, 470, 300, 16, CREAM, lw=4)
    rect(c, wx, wy, ww, wh, SKYBLUE, lw=4)
    # tiny vehicles approaching far away
    placed(c, fire_truck, wx + 8, wy + 30, 0.22, mood="happy")
    placed(c, dump_truck, wx + 70, wy + 24, 0.2, mood="happy", tipped=False)
    placed(c, garbage_truck, wx + 130, wy + 28, 0.2, mood="happy")
    window_bars(c, wx, wy, ww, wh)
    # Max peeking, big wide eyes
    draw_max(c, 430, 300, 0.85, mood="wide", arms="up")
    wobbly_text(c, "?!", 430, 540, 96, YELLOW, INK, amp=6)
    for (sx, sy) in [(360, 540), (500, 520), (470, 470)]:
        sparkle(c, sx, sy, 10)
    reader_text(c, "Max looks outside.")
    trim_border(c)
    c.showPage()


def scene_firetruck(c):
    # 2. A REAL fire truck! WHOOOSH!
    page_bg(c)
    road(c, 150, 120)
    ground_shadow(c, 270, 168, 300)
    placed(c, fire_truck, 80, 178, 1.18, mood="grin", look=(0.4, -0.2))
    # spray from nozzle near top of ladder
    fire_hose_spray(c, 410, 320, angle=22, length=170)
    wobbly_text(c, "WHOOOSH!", CX, 560, 80, WATER, INK, amp=11)
    reader_text(c, "A real fire truck!")
    trim_border(c)
    c.showPage()


def scene_dumptruck(c):
    # 3. dump truck dumps on the sidewalk. Uh oh.
    page_bg(c)
    road(c, 150, 120)
    ground_shadow(c, 300, 168, 300)
    placed(c, dump_truck, 120, 178, 1.15, mood="worried", look=(-0.4, -0.3))
    dirt_pile(c, 180, 168, 150, 90)
    motion_lines(c, 150, 330, 40, n=3, gap=12)
    wobbly_text(c, "WHUMP!", CX - 10, 560, 82, DIRT, INK, amp=10)
    speech_bubble(c, 470, 470, "Uh oh.", size=24, tail=(-1, -1))
    reader_text(c, "Right on the sidewalk!")
    trim_border(c)
    c.showPage()


def scene_cementmixer(c):
    # 4. cement mixer gets stuck. WHIRRRR.
    page_bg(c)
    road(c, 150, 120)
    ground_shadow(c, 300, 168, 320)
    placed(c, cement_mixer, 110, 178, 1.18, mood="confused", look=(0, -0.3))
    # stuck: wheels in a hole
    ellip(c, 190, 188, 46, 16, GRAY_DK, lw=3)
    for (sx, sy) in [(150, 380), (470, 360)]:
        motion_lines(c, sx, sy, 34, n=3, gap=11)
    sweat(c, 430, 470, 1.2)
    wobbly_text(c, "WHIRRRR", CX, 565, 76, GRAY_DK, INK, amp=9)
    reader_text(c, "The mixer got stuck.")
    trim_border(c)
    c.showPage()


def scene_garbagetruck(c):
    # 5. garbage truck eats three cones. CRUNCH.
    page_bg(c)
    road(c, 150, 120)
    ground_shadow(c, 320, 168, 320)
    placed(c, garbage_truck, 150, 178, 1.16, mood="grin", look=(-0.4, 0))
    # three cones lined up toward the chomper, one half-eaten
    cone(c, 120, 176, 1.1)
    cone(c, 88, 176, 1.0)
    cone(c, 60, 176, 0.9)
    motion_lines(c, 470, 360, 36, n=3, gap=12)
    wobbly_text(c, "CRUNCH", CX + 20, 590, 70, GREEN_DK, INK, amp=10)
    wobbly_text(c, "CRUNCH!", CX + 30, 520, 60, GREEN, INK, amp=10)
    reader_text(c, "Crunch crunch crunch!")
    trim_border(c)
    c.showPage()


def scene_ambulance(c):
    # 6. ambulance can't get through. Move it!
    page_bg(c)
    road(c, 150, 120)
    ground_shadow(c, 300, 168, 300)
    # dump truck blocking on the left, ambulance behind/right
    placed(c, dump_truck, 18, 178, 0.78, mood="confused", tipped=False)
    placed(c, ambulance, 250, 178, 1.0, mood="mad", look=(-0.5, 0))
    # siren waves
    for r in (18, 30, 42):
        c.setStrokeColor(RED); c.setLineWidth(3)
        c.arc(250 - r, 470 - r, 250 + r, 470 + r, 110, 140)
    wobbly_text(c, "WEE WOO", CX, 580, 70, RED, INK, amp=11)
    speech_bubble(c, 360, 500, "Move it!", size=24, tail=(-1, -1))
    reader_text(c, "Everybody, move it!")
    trim_border(c)
    c.showPage()


def scene_icecream(c):
    # 7. ice cream truck shows up. ...Why?  "Hello."
    page_bg(c)
    road(c, 150, 120)
    ground_shadow(c, 290, 168, 300)
    placed(c, ice_cream_truck, 120, 178, 1.16, mood="happy", look=(-0.3, 0))
    # a confused fire truck peeking from the right edge
    placed(c, fire_truck, 470, 178, 0.62, mood="confused", look=(-0.6, 0))
    speech_bubble(c, 210, 470, "Hello.", size=24, tail=(0, -1))
    speech_bubble(c, 470, 430, "...Why?", size=22, tail=(-1, -1))
    wobbly_text(c, "DING DING", CX, 600, 52, PINK, INK, amp=9)
    reader_text(c, "Everyone is confused.")
    trim_border(c)
    c.showPage()


def scene_window(c):
    # 8. Max at the window, big grin. Best day.
    page_bg(c)
    wx, wy, ww, wh = 150, 300, 312, 280
    rrect(c, wx - 30, wy - 30, ww + 60, wh + 90, 16, CREAM, lw=4)
    rect(c, wx, wy, ww, wh, SKYBLUE, lw=4)
    # chaos visible through the glass (tiny)
    placed(c, fire_truck, wx + 6, wy + 150, 0.26, mood="grin")
    placed(c, dump_truck, wx + 110, wy + 150, 0.26, mood="worried", tipped=True)
    placed(c, garbage_truck, wx + 200, wy + 150, 0.24, mood="grin")
    placed(c, cement_mixer, wx + 10, wy + 24, 0.24, mood="confused")
    placed(c, ambulance, wx + 110, wy + 28, 0.24, mood="mad")
    placed(c, ice_cream_truck, wx + 205, wy + 24, 0.24, mood="happy")
    window_bars(c, wx, wy, ww, wh)
    draw_max(c, wx + ww / 2, wy + 4, 0.8, mood="wide", arms="up")
    for (sx, sy, r) in [(wx - 18, wy + wh, 13), (wx + ww + 16, wy + wh - 30, 12),
                        (wx + ww + 20, wy + 40, 10), (wx - 22, wy + 60, 10)]:
        sparkle(c, sx, sy, r)
    reader_text(c, "The best day ever?")
    trim_border(c)
    c.showPage()


def scene_outside(c):
    # 9. Max goes outside.
    page_bg(c)
    road(c, 150, 120)
    # door on the right
    rrect(c, 420, 270, 150, 250, 12, CREAM, lw=4)
    rrect(c, 440, 280, 110, 230, 8, ORANGE, lw=4)
    circ(c, 458, 392, 6, YELLOW, lw=2)
    # Max stepping out, smaller, looking left toward the street
    draw_max(c, 330, 178, 0.9, mood="joy", arms="down")
    # vehicles waiting (peeking from left edge)
    placed(c, fire_truck, -120, 178, 0.9, mood="happy", look=(0.6, 0))
    wobbly_text(c, "creak...", CX - 40, 600, 46, GRAY_DK, INK, amp=7)
    reader_text(c, "Max goes outside.")
    trim_border(c)
    c.showPage()


def scene_driverlooks(c):
    # 10. The driver looks at Max. Looks at the horn.
    page_bg(c)
    road(c, 150, 120)
    ground_shadow(c, 300, 168, 320)
    placed(c, fire_truck, 120, 178, 1.18, mood="happy", look=(-0.6, -0.2))
    draw_max(c, 150, 178, 0.62, mood="joy", arms="up")
    # a big horn highlighted with an arrow
    circ(c, 330, 330, 16, YELLOW, lw=3)
    circ(c, 330, 330, 6, ORANGE, lw=2)
    line(c, 250, 420, 320, 350, lw=4, stroke=NAVY)
    poly(c, [(320, 350), (332, 360), (314, 366)], NAVY, lw=2, stroke=NAVY)
    speech_bubble(c, 440, 500, "Go on...", size=22, tail=(-1, -1))
    wobbly_text(c, "?", CX + 80, 600, 70, YELLOW, INK, amp=5)
    reader_text(c, "The driver just winks.")
    trim_border(c)
    c.showPage()


def scene_honk(c):
    # 11. Max honks every single horn.
    page_bg(c)
    road(c, 150, 120)
    ground_shadow(c, 300, 168, 360)
    placed(c, fire_truck, 60, 178, 0.78, mood="grin", look=(0.3, 0))
    placed(c, garbage_truck, 300, 178, 0.74, mood="grin", look=(-0.3, 0))
    draw_max(c, 250, 178, 0.78, mood="wide", arms="up")
    for (sx, sy, r) in [(120, 470, 13), (430, 480, 13), (200, 540, 11), (360, 540, 11)]:
        sparkle(c, sx, sy, r, color=RED)
    wobbly_text(c, "HOOONK!", CX, 600, 78, RED, INK, amp=12)
    wobbly_text(c, "HONK HONK", CX, 520, 46, ORANGE, INK, amp=9)
    reader_text(c, "Max honks every horn!")
    trim_border(c)
    c.showPage()


def scene_end(c):
    # 12. Best. Day. Ever. The End.
    page_bg(c)
    road(c, 150, 120)
    ground_shadow(c, 300, 168, 420)
    placed(c, fire_truck, -40, 178, 0.66, mood="happy")
    placed(c, dump_truck, 200, 178, 0.6, mood="happy", tipped=False)
    placed(c, ice_cream_truck, 410, 178, 0.6, mood="happy")
    draw_max(c, 250, 178, 0.85, mood="wide", arms="up")
    for (sx, sy, r) in [(90, 520, 13), (520, 520, 13), (250, 600, 14), (160, 560, 10), (420, 560, 10)]:
        sparkle(c, sx, sy, r)
    c.setFillColor(NAVY); c.setFont(FONT_BODY, 40)
    c.drawCentredString(CX, 660, "Best. Day. Ever.")
    reader_text(c, "The End.", size=30)
    trim_border(c)
    c.showPage()


def page_colophon(c):
    page_bg(c)
    placed(c, ice_cream_truck, CX - 150, PAGE_H / 2 - 40, 1.0, mood="happy")
    speech_bubble(c, CX + 120, PAGE_H / 2 + 120, "Hello.", size=22, tail=(0, -1))
    c.setFillColor(GRAY_DK); c.setFont("Helvetica", 13)
    c.drawCentredString(CX, 200, "Every machine in this book was drawn from circles,")
    c.drawCentredString(CX, 182, "rectangles, and triangles. No photos. No clip art.")
    c.drawCentredString(CX, 158, "Just shapes, and a boy who could not believe his luck.")
    trim_border(c)
    c.showPage()


def page_back(c):
    page_bg(c)
    c.setFillColor(RED)
    wobbly_text(c, "HONK!", CX, PAGE_H - 150, 70, YELLOW, INK, amp=10)
    placed(c, garbage_truck, CX - 150, PAGE_H / 2 - 30, 1.0, mood="grin")
    c.setFillColor(NAVY); c.setFont(FONT_BODY, 20)
    c.drawCentredString(CX, 220, "Some days are just unbelievably good.")
    c.setFillColor(GRAY_DK); c.setFont("Helvetica", 12)
    c.drawCentredString(CX, 150, "Max and the Big Machines")
    # tiny barcode-ish block (decorative)
    rrect(c, CX - 70, 90, 140, 40, 6, white, lw=2)
    c.setFillColor(INK)
    for i in range(28):
        if i % 3 != 0:
            c.rect(CX - 60 + i * 4, 98, 2, 24, stroke=0, fill=1)
    trim_border(c)
    c.showPage()


# ----------------------------------------------------------------------------
def build():
    c = canvas.Canvas(OUT, pagesize=(PAGE_W, PAGE_H))
    setup(c)
    page_cover(c)
    page_title(c)
    scene_intro(c)
    scene_firetruck(c)
    scene_dumptruck(c)
    scene_cementmixer(c)
    scene_garbagetruck(c)
    scene_ambulance(c)
    scene_icecream(c)
    scene_window(c)
    scene_outside(c)
    scene_driverlooks(c)
    scene_honk(c)
    scene_end(c)
    page_colophon(c)
    page_back(c)
    c.save()
    print("wrote", OUT)


if __name__ == "__main__":
    build()
