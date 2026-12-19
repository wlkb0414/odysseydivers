#!/usr/bin/env python3
"""老王＋外星人 短劇 #1（卡通動畫版）：一支氣瓶裝了多少空氣？ 1080x1920 @30fps"""
import sys, os, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 25.0
S = 2                      # supersampling for the scene
SH = 1310                  # scene height (y 330..1640)
OUT = sys.argv[1] if len(sys.argv) > 1 else "skit.mp4"
PREVIEW = sys.argv[2:]
TM = json.load(open(os.environ["TIMEMAP"])) if os.environ.get("TIMEMAP") else {"knots": [[0, 0], [DUR, DUR]], "dur": DUR}
TALK = TM.get("talk", {})
NOW = 0.0

SANS_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
SANS_R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
def F(p, s): return ImageFont.truetype(p, s, index=3)
f_title = F(SANS_B, 60); f_sub = F(SANS_B, 48); f_brand = F(SANS_R, 30)

BAND = (12, 58, 92); WHITE = (255, 255, 255); GOLD = (255, 214, 120)
SKIN = (214, 152, 104); NAVY = (30, 52, 100); BLACK = (28, 30, 38); GREYSKIN = (176, 190, 196)
CREAM = (252, 244, 228); WOOD = (190, 140, 96); WOOD_D = (160, 112, 76)
BCOL = [(255, 99, 99), (255, 190, 70), (96, 200, 120), (90, 160, 255), (190, 120, 240), (255, 130, 200)]

def srect(d, box, fill):
    x0, y0, x1, y1 = box
    if x1 >= x0 and y1 >= y0: d.rectangle([x0, y0, x1, y1], fill=fill)

def ease(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def seg(t, a, b): return ease((t - a) / (b - a))
def lerp(a, b, k): return a + (b - a) * k

# ---- camera -------------------------------------------------------------
Z = 1.0; CX = 540; CY = 655
def X(x): return ((x - CX) * Z + 540) * S
def Y(y): return ((y - CY) * Z + 655) * S
def R(r): return r * Z * S

def circ(d, x, y, r, fill=None, outline=None, w=0):
    d.ellipse([X(x) - R(r), Y(y) - R(r), X(x) + R(r), Y(y) + R(r)], fill=fill, outline=outline, width=int(w * Z * S))
def ell(d, x, y, rx, ry, fill=None, outline=None, w=0):
    d.ellipse([X(x) - R(rx), Y(y) - R(ry), X(x) + R(rx), Y(y) + R(ry)], fill=fill, outline=outline, width=int(w * Z * S))
def rrect(d, x0, y0, x1, y1, r, fill=None, outline=None, w=0):
    d.rounded_rectangle([X(x0), Y(y0), X(x1), Y(y1)], radius=R(r), fill=fill, outline=outline, width=int(w * Z * S))
def line(d, pts, w, fill):
    P = [(X(x), Y(y)) for x, y in pts]
    d.line(P, fill=fill, width=int(w * Z * S), joint="curve")
    for p in (P[0], P[-1]):
        r = w * Z * S / 2; d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=fill)
def poly(d, pts, fill): d.polygon([(X(x), Y(y)) for x, y in pts], fill=fill)
def arc(d, x, y, rx, ry, a0, a1, w, fill):
    d.arc([X(x) - R(rx), Y(y) - R(ry), X(x) + R(rx), Y(y) + R(ry)], a0, a1, fill=fill, width=int(w * Z * S))
def txt(d, x, y, s, size, fill, anchor="mm"):
    d.text((X(x), Y(y)), s, font=F(SANS_B, int(size * Z * S)), fill=fill, anchor=anchor)

# ---- characters ---------------------------------------------------------
def draw_wang(d, x, y, mood="smile", arm=None, lookx=0, talk=0.0, blink=False):
    """bust. (x, y) = head centre. arm = (hand_x, hand_y) of his raised right arm (viewer-left)"""
    rrect(d, x - 150, y + 100, x + 150, y + 420, 70, fill=NAVY)
    txt(d, x, y + 220, "奧之海", 34, (200, 225, 245))
    rrect(d, x - 28, y + 70, x + 28, y + 120, 14, fill=SKIN)
    if arm:
        line(d, [(x - 120, y + 170), ((x - 120 + arm[0]) / 2, (y + 170 + arm[1]) / 2 + 40)], 56, NAVY)
        line(d, [((x - 120 + arm[0]) / 2, (y + 170 + arm[1]) / 2 + 40), arm], 44, SKIN)
        circ(d, arm[0], arm[1], 32, fill=SKIN)
        rrect(d, arm[0] - 24, arm[1] + 24, arm[0] + 24, arm[1] + 42, 6, fill=BLACK)   # dive watch
    ell(d, x, y, 100, 108, fill=SKIN)
    ell(d, x - 100, y + 8, 14, 22, fill=SKIN); ell(d, x + 100, y + 8, 14, 22, fill=SKIN)
    d.pieslice([X(x) - R(106), Y(y) - R(116), X(x) + R(106), Y(y) + R(100)], 180, 360, fill=BLACK)
    rrect(d, x - 104, y - 40, x - 70, y + 4, 10, fill=BLACK); rrect(d, x + 70, y - 40, x + 104, y + 4, 10, fill=BLACK)
    for k in range(-2, 3):
        poly(d, [(x + k * 36 - 22, y - 100 + abs(k) * 6), (x + k * 36, y - 138 - (12 if k % 2 == 0 else 0) + abs(k) * 5), (x + k * 36 + 22, y - 100 + abs(k) * 6)], BLACK)
    line(d, [(x - 106, y - 62), (x + 106, y - 62)], 14, (70, 84, 110))          # mask strap
    rrect(d, x - 64, y - 100, x + 64, y - 42, 18, fill=(36, 170, 196))          # dive mask pushed up
    rrect(d, x - 52, y - 92, x + 52, y - 50, 12, fill=(176, 230, 244))
    line(d, [(x - 40, y - 84), (x - 14, y - 84)], 6, (235, 250, 255))
    for sx in (-1, 1):
        if blink: line(d, [(x + sx * 38 + lookx - 11, y + 14), (x + sx * 38 + lookx + 11, y + 14)], 5, BLACK)
        else: circ(d, x + sx * 38 + lookx, y + 14, 9, fill=BLACK)
        line(d, [(x + sx * 62, y - 14), (x + sx * 20, y - 22 + (6 if sx > 0 else 0))], 7, BLACK)
    if talk > 0:
        ell(d, x, y + 62, 26, 8 + 26 * talk, fill=(120, 40, 40))
    elif mood == "laugh":
        d.pieslice([X(x - 42), Y(y + 40), X(x + 42), Y(y + 100)], 0, 180, fill=(120, 40, 40))
        d.pieslice([X(x - 42), Y(y + 40), X(x + 42), Y(y + 70)], 0, 180, fill=WHITE)
    elif mood == "surprise":
        ell(d, x, y + 62, 18, 24, fill=(120, 40, 40))
    else:
        arc(d, x, y + 40, 44, 30, 20, 160, 7, (120, 50, 40))
    circ(d, x - 62, y + 44, 14, fill=(240, 140, 120)); circ(d, x + 62, y + 44, 14, fill=(240, 140, 120))

def draw_alien(d, x, y, mood="curious", eye=1.0, tilt=0, arms=None, sweat=False, talk=0.0, blink=False):
    """bust of the alien 小外. arms = ((lhx,lhy),(rhx,rhy)) hand positions"""
    rrect(d, x - 190, y + 110, x + 190, y + 440, 90, fill=BLACK)
    line(d, [(x, y + 140), (x, y + 330)], 7, (70, 78, 92))                       # half-open zipper
    poly(d, [(x - 30, y + 140), (x + 30, y + 140), (x, y + 210)], (210, 215, 225))
    rrect(d, x - 24, y + 80, x + 24, y + 130, 12, fill=GREYSKIN)
    rrect(d, x - 150, y + 235, x - 50, y + 282, 8, fill=WHITE); txt(d, x - 100, y + 260, "小外", 28, BLACK)
    if arms:
        for sx, hnd in ((-1, arms[0]), (1, arms[1])):
            sh = (x + sx * 160, y + 190); el = ((sh[0] + hnd[0]) / 2, (sh[1] + hnd[1]) / 2 + 40)
            line(d, [sh, el, hnd], 56, BLACK); circ(d, hnd[0], hnd[1], 42, fill=BLACK); circ(d, hnd[0], hnd[1], 24, fill=GREYSKIN)
    ex = tilt
    line(d, [(x + ex + 6, y - 118), (x + ex + 22, y - 176)], 7, (150, 162, 170))
    pulse = 0.5 + 0.5 * math.sin(NOW * 6)
    circ(d, x + ex + 22, y - 184, 20 + 6 * pulse, fill=(255, 236, 150)); circ(d, x + ex + 22, y - 184, 13, fill=(255, 200, 60))
    ell(d, x + ex, y, 112, 128, fill=GREYSKIN)
    ell(d, x + ex - 20, y - 70, 40, 22, fill=(196, 208, 214))
    for sx in (-1, 1):
        ey = y - 6; er = (1.0 + 0.55 * (eye - 1)) * (0.1 if blink else 1.0)
        pts = [(x + ex + sx * 18, ey - 2 * er), (x + ex + sx * 86, ey - 40 * er), (x + ex + sx * 72, ey + 30 * er), (x + ex + sx * 26, ey + 40 * er)]
        ell(d, x + ex + sx * 52, ey + 4 * er, 38 * (0.5 + 0.5 * er), 50 * er, fill=(18, 20, 28))
        circ(d, x + ex + sx * 52 - 10, ey - 20 * er, 11 * er, fill=WHITE); circ(d, x + ex + sx * 52 + 12, ey + 18 * er, 5 * er, fill=WHITE)
    if talk > 0:
        ell(d, x + ex, y + 80, 20, 6 + 24 * talk, fill=(50, 30, 40))
    elif mood == "surprise":
        ell(d, x + ex, y + 82, 20, 28, fill=(50, 30, 40))
    elif mood == "grin":
        arc(d, x + ex, y + 62, 40, 26, 20, 160, 7, (50, 30, 40))
    elif mood == "flat":
        line(d, [(x + ex - 24, y + 84), (x + ex + 24, y + 84)], 7, (50, 30, 40))
    else:
        arc(d, x + ex, y + 70, 24, 14, 20, 160, 6, (50, 30, 40))
    circ(d, x + ex - 72, y + 52, 14, fill=(160, 205, 175)); circ(d, x + ex + 72, y + 52, 14, fill=(160, 205, 175))
    if sweat:
        for k, (dx, dy) in enumerate(((130, -10), (150, 40))):
            poly(d, [(x + dx, y + dy - 26), (x + dx - 14, y + dy + 6), (x + dx + 14, y + dy + 6)], (140, 210, 250))
            circ(d, x + dx, y + dy + 6, 14, fill=(140, 210, 250))

# ---- props ----------------------------------------------------------------
def draw_tank(d, x, y, glow=0.0, scale=1.0):
    """(x, y) = centre of the tank body; height 380*scale"""
    h = 380 * scale; w = 130 * scale
    if glow > 0:
        for k in range(4):
            rrect(d, x - w / 2 - 14 * (k + 1), y - h / 2 - 14 * (k + 1), x + w / 2 + 14 * (k + 1), y + h / 2 + 14 * (k + 1), 60 * scale, outline=(255, 235, 150), w=5)
    rrect(d, x - 24 * scale, y - h / 2 - 52 * scale, x + 24 * scale, y - h / 2 + 10, 12, fill=(120, 125, 135))
    circ(d, x, y - h / 2 - 54 * scale, 24 * scale, fill=(230, 180, 60))
    rrect(d, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 56 * scale, fill=(150, 176, 204))
    rrect(d, x - w / 2 + 12 * scale, y - h / 2 + 24 * scale, x - w / 2 + 34 * scale, y + h / 2 - 34 * scale, 8, fill=(196, 216, 236))
    rrect(d, x - w / 2, y - 20 * scale, x + w / 2, y + 40 * scale, 4, fill=(40, 88, 150))
    txt(d, x, y + 10 * scale, "AIR", 40 * scale, WHITE)

def draw_balloon(d, x, y, r, col, string=True):
    if string: line(d, [(x, y + r), (x + r * 0.15, y + r * 1.5), (x - r * 0.1, y + r * 2.0)], 3, (110, 110, 120))
    ell(d, x, y, r * 0.88, r, fill=col)
    poly(d, [(x, y + r - 2), (x - r * 0.14, y + r + r * 0.18), (x + r * 0.14, y + r + r * 0.18)], col)
    ell(d, x - r * 0.3, y - r * 0.35, r * 0.14, r * 0.24, fill=tuple(min(255, c + 70) for c in col))

def draw_booth(d, x, y, sx, sy, t, fullness=1.0):
    """phone booth centred at (x,y); width 230*sx height 420*sy; filled with floating air"""
    w = 230 * sx; h = 420 * sy
    rrect(d, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 16 * sx, fill=(222, 240, 252))
    rng = np.random.default_rng(3)
    n = int(70 * fullness)
    for k in range(n):
        u = rng.random(); v = rng.random(); r = (10 + 20 * rng.random()) * min(sx, sy)
        bx = x - w / 2 + 14 * sx + (w - 28 * sx) * ((u + 0.03 * math.sin(t * 2 + k)) % 1)
        by = y - h / 2 + 14 * sy + (h - 28 * sy) * ((v - t * 0.05 * (0.5 + u)) % 1)
        circ(d, bx, by, r, fill=(170, 220, 250), outline=(120, 190, 235), w=2)
    col = (200, 40, 50)
    rrect(d, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 16 * sx, outline=col, w=14 * min(sx, sy))
    for k in (1, 2):
        line(d, [(x - w / 2, y - h / 2 + h * k / 3), (x + w / 2, y - h / 2 + h * k / 3)], 8 * min(sx, sy), col)
    line(d, [(x, y - h / 2), (x, y + h / 2)], 8 * min(sx, sy), col)
    rrect(d, x - w / 2 - 8 * sx, y - h / 2 - 38 * sy, x + w / 2 + 8 * sx, y - h / 2 + 4, 10 * sx, fill=col)
    txt(d, x, y - h / 2 - 17 * sy, "AIR", 26 * min(sx, sy), WHITE)

def background(d, t):
    srect(d, [0, 0, W * S, SH * S], CREAM)
    for k in range(0, W, 120):
        srect(d, [X(k), 0, X(k + 60), Y(900)], (248, 238, 218))
    rrect(d, 700, 120, 1020, 480, 20, fill=(90, 170, 225), outline=WOOD_D, w=14)
    rrect(d, 714, 134, 1006, 330, 10, fill=(120, 200, 245))
    circ(d, 930, 200, 38, fill=(255, 230, 120))
    for k in range(4):
        arc(d, 800 + k * 40, 400 + 8 * math.sin(t * 2 + k), 30, 12, 200, 340, 5, (240, 250, 255))
    line(d, [(860, 134), (860, 466)], 10, WOOD_D); line(d, [(714, 330), (1006, 330)], 10, WOOD_D)
    rrect(d, 60, 160, 260, 300, 12, fill=(255, 255, 255), outline=WOOD_D, w=10)
    txt(d, 160, 215, "奧之海", 46, (40, 90, 150)); txt(d, 160, 265, "ODYSSEY DIVERS", 20, (40, 90, 150))
    srect(d, [0, Y(900), W * S, SH * S], WOOD)
    srect(d, [0, Y(900), W * S, Y(918)], WOOD_D)
    for k in range(0, W, 180): srect(d, [X(k), Y(918), X(k + 5), SH * S], WOOD_D)

def balloons_layer(d, n, t, base_y, spread=1.0):
    rng = np.random.default_rng(11)
    for k in range(n):
        bx = 60 + 960 * rng.random(); by = base_y - 560 * (rng.random() ** 0.8) * spread
        r = 46 + 36 * rng.random(); by += 8 * math.sin(t * 2.5 + k)
        draw_balloon(d, bx, by, r, BCOL[k % 6])

# ---- timeline ---------------------------------------------------------------
SHOTS = [  # (start, end, caption, speaker)
    (0.0, 2.5, "這瓶子是空的吧？", "alien"),
    (2.5, 5.0, "裡面塞了兩千多公升的空氣喔！", "wang"),
    (5.0, 7.5, "兩千多公升？！", "alien"),
    (7.5, 10.5, "差不多是一整個電話亭的空氣", None),
    (10.5, 13.0, "全部壓進這一支裡面", "wang"),
    (13.0, 16.0, "那我把它吹成氣球！", "alien"),
    (16.0, 19.0, "大概 170 顆氣球", None),
    (19.0, 22.0, "但是到了 20 米，同一瓶空氣，用得快三倍喔", "wang"),
    (22.0, 25.0, "那……我要帶三瓶！", "alien"),
]

def scene(t):
    global Z, CX, CY, NOW
    NOW = t
    im = Image.new("RGB", (W * S, SH * S), CREAM); d = ImageDraw.Draw(im)
    Z, CX, CY = 1.0, 540, 655
    shot = next(i for i, s in enumerate(SHOTS) if s[0] <= t < s[1]) if t < DUR else 8
    a, b = SHOTS[shot][0], SHOTS[shot][1]; u = (t - a) / (b - a)
    ax, ay = 300, 560; wx, wy = 790, 590; tx, ty = 560, 700
    mood_a, mood_w, eye, sweat = "curious", "smile", 1.0, False
    arms_a = None; arm_w = None; tank_glow = 0.0; show_tank = True; show_chars = True
    tk = TALK.get(str(shot)); spk = SHOTS[shot][3]
    talking = bool(tk) and tk[0] <= u <= tk[1]
    ta = (0.4 + 0.6 * abs(math.sin(t * 17))) if talking and spk == "alien" else 0.0
    tw = (0.4 + 0.6 * abs(math.sin(t * 17))) if talking and spk == "wang" else 0.0
    bl_a = ((t * 0.37) % 1.0) < 0.045; bl_w = ((t * 0.29 + 0.5) % 1.0) < 0.045
    bob_a = 4 * math.sin(t * 3.1); bob_w = 4 * math.sin(t * 2.7 + 1)

    if shot == 0:
        sh = 10 * math.sin(t * 28) * (1 if u < 0.85 else 0.2)
        ax = 420 + sh * 0.5; tx = 560 + sh
        arms_a = ((tx - 62, ty - 40), (tx - 62, ty + 50)); mood_a = "flat"
        mood_w = "smile"
    elif shot == 1:
        ax = lerp(420, 300, ease(u * 3)); mood_w = "laugh"
        if u < 0.6: arm_w = (wx - 175, wy - 40 + 8 * math.sin(t * 14))       # wag finger
        else:
            arm_w = (tx + 66, ty - 40 + 18 * abs(math.sin((u - 0.6) * 22)))  # pat the tank
        arms_a = ((ax + 160, ay + 190 - 30), (ax + 170, ay + 250))
    elif shot == 2:
        Z, CX, CY = 2.1, 300 + 20, 600
        mood_a = "surprise"; eye = 1.0 + 0.8 * ease(u * 3); sweat = u > 0.5
        mood_w = "smile"; show_tank = True
    elif shot == 3:
        Z, CX, CY = 0.82, 540, 680
        mood_a = "surprise"; eye = 1.4; mood_w = "smile"; show_tank = False
    elif shot == 4:
        mood_w = "laugh"; show_tank = True; arm_w = (wx - 190, wy + 40 + 24 * math.sin(u * 14)); arms_a = None
        tank_glow = seg(u, 0.55, 0.9)
    elif shot == 5:
        mood_a = "grin"; eye = 1.25
        arms_a = ((ax + 170, ay + 90), (ax + 190, ay + 10 - 20 * ease(u * 2)))
    elif shot == 6:
        Z, CX, CY = 1.0, 540, 655; mood_a = "grin"; mood_w = "surprise"; show_tank = False
    elif shot == 7:
        mood_w = "laugh"; show_tank = False; arm_w = (wx - 70, wy - 150 - 20 * math.sin(u * 8)) if u > 0.35 else None
        mood_a = "surprise"; sweat = True
    else:
        Z, CX, CY = 1.5 if u < 0.85 else lerp(1.5, 1.0, ease((u - 0.85) / 0.15)), 320, 600
        mood_a = "surprise" if u < 0.55 else "flat"; eye = 1.2; show_tank = False

    Z *= 1 + 0.05 * u                                   # slow push-in on every shot
    if shot == 8 and 0.18 < u < 0.4: CX += 16 * math.sin(t * 80) * (1 - (u - 0.18) / 0.22)   # shake on the pop
    background(d, t)

    if shot == 3:   # booth of air
        slide = ease(u * 2.2)
        draw_booth(d, 540, lerp(100, 600, slide) + 6 * math.sin(t * 4), 1.5, 1.5, t)
        txt(d, 540, 1100, "≈ 2,400 公升", 62, (30, 100, 170))
    if shot == 4:   # compress into the tank
        k = ease(u * 1.6)
        s = 1 - 0.85 * k
        if s > 0.18:
            draw_booth(d, lerp(540, tx, k), lerp(600, ty, k), 1.5 * s, 1.5 * s, t, fullness=1 - 0.5 * k)
        for q in range(6):
            p = (u * 2.2 + q / 6) % 1
            if 0.1 < u < 0.7:
                circ(d, lerp(540, tx, p), lerp(600, ty, p) + 30 * math.sin(p * 9 + q), 12 * (1 - p) + 4, fill=(170, 220, 250))
    if shot in (6, 7) and show_chars:
        pass

    if show_chars:
        if shot == 7:
            pass
        wy_use = wy
        if shot == 7:
            wy_use = lerp(1050, 590, ease((u - 0.1) / 0.35))
        if shot == 6:
            wx_use = lerp(790, 940, ease(u * 2)); wy_use = lerp(590, 760, ease(u * 2))
        else:
            wx_use = wx
        draw_wang(d, wx_use, wy_use + bob_w, mood_w, arm_w, talk=tw, blink=bl_w)
        if show_tank and shot not in (3,):
            draw_tank(d, tx, ty, tank_glow)
        draw_alien(d, ax, ay + bob_a, mood_a, eye, arms=arms_a, sweat=sweat, talk=ta, blink=bl_a)
        if shot == 1 and u >= 0.6:   # keep hand over the tank
            circ(d, arm_w[0], arm_w[1], 32, fill=SKIN)
        if shot == 5 and arms_a:
            for k in range(7):
                draw_balloon(d, arms_a[1][0] + (k - 3) * 36, arms_a[1][1] - 120 - (k % 3) * 34, 44, BCOL[k % 6])
    else:
        pass

    # counter in front (hides busts below the counter top)
    srect(d, [0, Y(900), W * S, SH * S], WOOD) if shot not in (2, 8) else None
    if shot not in (2, 8):
        srect(d, [0, Y(900), W * S, Y(918)], WOOD_D)
        for k in range(0, W, 180): srect(d, [X(k), Y(918), X(k + 5), SH * S], WOOD_D)

    if shot == 6:
        n = int(70 * ease(u * 1.1))
        balloons_layer(d, n, t, 1250, spread=1.0 + 0.3 * u)
        cnt = int(170 * ease(u * 1.1))
        rrect(d, 300, 1030, 780, 1170, 40, fill=(255, 255, 255), outline=(200, 70, 70), w=8)
        txt(d, 540, 1100, f"氣球 × {cnt}", 78, (200, 70, 70))
    if shot == 7:
        balloons_layer(d, 70, t, 1250, spread=1.0)
        draw_wang(d, wx, lerp(1050, 590, ease((u - 0.1) / 0.35)) + bob_w, "laugh", arm_w, talk=tw, blink=bl_w) if u > 0.1 else None
        # front balloons overlap the lower part of 老王 and the alien
        rng = np.random.default_rng(5)
        for k in range(26):
            draw_balloon(d, 40 + 1000 * rng.random(), 940 + 330 * rng.random() + 8 * math.sin(t * 2 + k), 54 + 34 * rng.random(), BCOL[k % 6], string=False)
        txt(d, 540, 400, "20 米：3 大氣壓，用氣量 ×3", 44, (30, 100, 170)) if u > 0.5 else None
    if shot == 8:
        # alien with a balloon; it pops
        popped = u > 0.18
        bx, by = ax + 190, ay - 40
        if not popped:
            draw_balloon(d, bx, by, 64, BCOL[0])
            arms = ((ax + 160, ay + 200), (bx - 10, by + 120))
        else:
            k = min(1.0, (u - 0.18) / 0.35)
            for q in range(10 if u < 0.5 else 0):
                ang = q * math.pi / 5
                line(d, [(bx + math.cos(ang) * (30 + 90 * k), by + math.sin(ang) * (30 + 90 * k)),
                         (bx + math.cos(ang) * (60 + 140 * k), by + math.sin(ang) * (60 + 140 * k))], 10, (255, 120, 90))
            arms = ((ax + 160, ay + 200), (bx - 10, by + 120))
            if u < 0.62: txt(d, bx + 10, by - 150 * k - 30, "啪！", 70, (230, 80, 60))
        line(d, [(ax + 160, ay + 190), arms[1]], 56, BLACK); circ(d, arms[1][0], arms[1][1], 42, fill=BLACK); circ(d, arms[1][0], arms[1][1], 24, fill=GREYSKIN)
        if u > 0.62:
            pass
    img = im.resize((W, SH), Image.LANCZOS)
    return img, shot, u

def frame(t):
    sc, shot, u = scene(t)
    out = Image.new("RGB", (W, H), (0, 0, 0)); out.paste(sc, (0, 330))
    d = ImageDraw.Draw(out)
    d.rectangle([0, 150, W, 330], fill=BAND); d.rectangle([0, 1640, W, 1860], fill=BAND)
    d.text((W / 2, 234), "一支氣瓶，到底裝了多少空氣？", font=f_title, fill=WHITE, anchor="mm")
    d.text((W / 2, 1826), "小琉球・奧之海潛水", font=f_brand, fill=(170, 200, 220), anchor="mm")
    cap, spk = SHOTS[shot][2], SHOTS[shot][3]
    col = GOLD if spk == "alien" else WHITE
    fs = 48 if len(cap) <= 16 else 40
    al = min(1, u * 6, (1 - u) * 6 + 0.0) if True else 1
    f = F(SANS_B, fs)
    d.text((W / 2, 1722), cap, font=f, fill=col, anchor="mm")
    if shot == 8 and u > 0.62:
        k = seg(u, 0.62, 0.8)
        d.rounded_rectangle([90, 1450, 990, 1590], radius=36, fill=(255, 255, 255))
        d.text((W / 2, 1520), "下集：怎麼讓一瓶空氣潛更久？", font=F(SANS_B, 46), fill=(30, 100, 170), anchor="mm")
    return out

if PREVIEW:
    for s in PREVIEW: frame(float(s)).save(f"{OUT}_{s}.png")
    sys.exit()

def tmap(tr):
    K = TM["knots"]
    for (r0, d0), (r1, d1) in zip(K, K[1:]):
        if tr <= r1: return d0 + (d1 - d0) * (tr - r0) / (r1 - r0)
    return K[-1][1]
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i in range(int(TM["dur"] * FPS)):
    ff.stdin.write(frame(min(tmap(i / FPS), DUR - 1e-3)).tobytes())
ff.stdin.close(); ff.wait(); print("done", OUT)
