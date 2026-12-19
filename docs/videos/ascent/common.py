#!/usr/bin/env python3
"""Boyle's law explainer, 1080x1920 @30fps, glow-line style. Pipes raw frames to ffmpeg."""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 23.5

SANS_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
SANS_R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
SERIF_I = "/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf"
SERIF = "/usr/share/fonts/truetype/freefont/FreeSerif.ttf"
def F(path, size, idx=3):
    return ImageFont.truetype(path, size, index=idx) if path.endswith("ttc") else ImageFont.truetype(path, size)

f_title = F(SANS_B, 64); f_sub = F(SANS_B, 46); f_lab = F(SANS_R, 38)
f_tick = F(SANS_R, 34); f_brand = F(SANS_R, 30); f_delta = F(SANS_B, 40)
f_math_i = F(SERIF_I, 64); f_math = F(SERIF, 64); f_cjk_math = F(SANS_B, 56)

BAND = (12, 58, 92)        # deep ocean blue bands
BG = np.array([6, 12, 20], np.float32)
GOLD = (255, 205, 110); AQUA = (110, 230, 255); WHITE = (240, 244, 248); GREY = (170, 180, 190)

TOP0, TOP1 = 150, 330      # title band
BOT0, BOT1 = 1640, 1860    # subtitle band
AX = 230                   # depth axis x
def ydep(m): return 470 + m * 28
BX = 470                   # balloon x
R0 = 112

def ease(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def seg(t, a, b): return ease((t - a) / (b - a))

# static background with soft bokeh bubbles
rng = np.random.default_rng(7)
bg = Image.new("RGB", (W, H), tuple(int(c) for c in BG))
bok = Image.new("RGB", (W, H), (0, 0, 0)); bd = ImageDraw.Draw(bok)
bubbles = [(rng.uniform(0, W), rng.uniform(TOP1, BOT0), rng.uniform(8, 40), rng.uniform(10, 28), rng.uniform(0.3, 1.0)) for _ in range(45)]

def bokeh_layer(t):
    im = Image.new("RGB", (W // 4, H // 4), (0, 0, 0)); d = ImageDraw.Draw(im)
    for x, y, r, c, sp in bubbles:
        yy = (y - t * sp * 25 - TOP1) % (BOT0 - TOP1) + TOP1  # slow rising bubbles
        d.ellipse([(x - r) / 4, (yy - r) / 4, (x + r) / 4, (yy + r) / 4], fill=(int(c * 0.6), int(c * 1.1), int(c * 1.5)))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR), np.float32)

def partial_line(d, pts, p, col, w):
    """draw polyline up to fraction p; return tip point"""
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; tot = sum(L); left = tot * p; tip = pts[0]
    for i, l in enumerate(L):
        if left <= 0: break
        k = min(1, left / l); a, b = pts[i], pts[i + 1]
        tip = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
        d.line([a, tip], fill=col, width=w); left -= l
    return tip

def partial_circle(d, cx, cy, r, p, col, w):
    if p <= 0: return None
    d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * p, fill=col, width=w)
    a = math.radians(-90 + 360 * p); return (cx + r * math.cos(a), cy + r * math.sin(a))

def text(d, xy, s, font, col, alpha=1.0, anchor="la"):
    if alpha <= 0: return
    c = tuple(int(v * alpha) for v in col)  # drawn on black glow-layer -> additive fade
    d.text(xy, s, font=font, fill=c, anchor=anchor)

def tip_dot(d, p, r=9):
    if p: d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(255, 250, 230))

def draw_balloon(d, cx, cy, r, col, w, p=1.0, face=True):
    tip = partial_circle(d, cx, cy, r, p, col, w)
    if p >= 1:
        d.polygon([(cx, cy + r), (cx - 12, cy + r + 18), (cx + 12, cy + r + 18)], outline=col, width=max(2, w - 1))
        d.line([(cx, cy + r + 18), (cx + 10, cy + r + 50)], fill=col, width=2)
        if face:
            e = max(5, r * 0.07)
            for sx in (-1, 1):
                d.ellipse([cx + sx * r * 0.3 - e, cy - r * 0.15 - e, cx + sx * r * 0.3 + e, cy - r * 0.15 + e], fill=col)
            d.arc([cx - r * 0.25, cy - r * 0.05, cx + r * 0.25, cy + r * 0.35], 20, 160, fill=col, width=3)
    return tip

CORAL = (255, 115, 95)
def sc(col, a): return tuple(int(c * a) for c in col)
def lerp(c1, c2, k): return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))
def qbez(p0, p1, p2, n=24):
    return [((1-u)**2*p0[0] + 2*(1-u)*u*p1[0] + u*u*p2[0], (1-u)**2*p0[1] + 2*(1-u)*u*p1[1] + u*u*p2[1]) for u in (i/n for i in range(n+1))]

