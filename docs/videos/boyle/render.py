#!/usr/bin/env python3
"""Boyle's law explainer, 1080x1920 @30fps, glow-line style. Pipes raw frames to ffmpeg."""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 23.5
OUT = sys.argv[1] if len(sys.argv) > 1 else "boyle.mp4"
PREVIEW = sys.argv[2:]  # optional list of seconds to dump as PNG instead

SANS_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
SANS_R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
SERIF_I = "/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf"
SERIF = "/usr/share/fonts/truetype/freefont/FreeSerif.ttf"
def F(path, size, idx=3):
    return ImageFont.truetype(path, size, index=idx) if path.endswith("ttc") else ImageFont.truetype(path, size)

f_title = F(SANS_B, 64); f_sub = F(SANS_B, 46); f_lab = F(SANS_R, 46)
f_tick = F(SANS_R, 42); f_brand = F(SANS_R, 30); f_delta = F(SANS_B, 40)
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
bubbles = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(8, 40), rng.uniform(10, 28), rng.uniform(0.3, 1.0)) for _ in range(45)]

def bokeh_layer(t):
    im = Image.new("RGB", (W // 4, H // 4), (0, 0, 0)); d = ImageDraw.Draw(im)
    for x, y, r, c, sp in bubbles:
        yy = (y - t * sp * 25) % H  # slow rising bubbles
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

SUBS = [
    (0.3, 3.0, "下潛時，哪一段的壓力變化最大？"),
    (3.0, 5.2, "我們帶一顆氣球往下潛"),
    (5.2, 8.4, "到 10 米，壓力變 2 倍，體積剩一半"),
    (8.4, 11.4, "20 米剩 1/3，30 米剩 1/4"),
    (11.4, 14.4, "壓力 × 體積 不變，這就是波以耳定律"),
    (14.4, 16.4, "耳朵裡的空氣，也會這樣被壓扁"),
    (16.4, 19.2, "而變化最大的，就在最淺的這 10 米"),
    (19.2, 21.4, "所以下潛要早平衡、常平衡"),
    (21.4, 23.5, "那上升的時候呢？下集見"),
]
DEPTHS = [(0, 1, "1"), (10, 2, "1/2"), (20, 3, "1/3"), (30, 4, "1/4")]
# when the balloon arrives at each depth
ARRIVE = [3.6, 7.0, 9.4, 10.8]

def balloon_state(t):
    """current balloon depth (m) during descent"""
    if t < ARRIVE[0]: return 0.0
    keys = [(ARRIVE[0], 0), (5.4, 0), (ARRIVE[1], 10), (8.6, 10), (ARRIVE[2], 20), (9.8, 20), (ARRIVE[3], 30)]
    for (t0, m0), (t1, m1) in zip(keys, keys[1:]):
        if t <= t1: return m0 + (m1 - m0) * ease((t - t0) / (t1 - t0)) if t1 > t0 else m1
    return 30.0

def radius(m): return R0 / ((1 + m / 10) ** (1 / 3))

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

def draw_ear(g, f, t, pe):
    # pressure push (inward bulge) and relief by equalizing
    push = seg(t, 15.6, 16.6) * (1 - seg(t, 19.4, 20.6))
    ai = seg(t, 15.6, 16.2) * (1 - 0.5 * seg(t, 19.4, 20.6))
    pulse = 0.75 + 0.25 * math.sin(t * 7)
    lw = 5
    # outer ear canal with flared opening (water side on the left)
    top = qbez((340, 640), (380, 740), (430, 760)) + [(650, 760)]
    bot = qbez((350, 980), (385, 880), (430, 860)) + [(650, 860)]
    for pts in (top, bot):
        tp = partial_line(g, pts, pe, GOLD, lw)
        if pe < 1: tip_dot(g, tp)
    # middle ear chamber + eustachian tube
    pm = seg(t, 15.0, 16.0)
    upper = [(650, 745), (680, 700), (780, 685), (860, 715), (880, 790), (870, 880), (820, 915), (800, 925), (740, 1250)]
    lower = [(650, 875), (690, 905), (760, 922), (695, 1245)]
    for pts in (upper, lower):
        tp = partial_line(g, pts, pm, GOLD, lw)
        if 0 < pm < 1: tip_dot(g, tp)
    # cochlea spiral (decorative)
    if pm > 0:
        sp = [(950 + (6 + k * 1.1) * math.cos(k * 0.35), 800 + (6 + k * 1.1) * math.sin(k * 0.35)) for k in range(0, 46)]
        partial_line(g, sp[::-1], pm, sc(GOLD, 0.7), 4)
        g.line([(880, 790), (912, 795)], fill=sc(GOLD, 0.7 * pm), width=4)
    # ossicles
    if pm > 0.6:
        oa = (pm - 0.6) / 0.4
        bx = 655 + 45 * push
        g.line([(bx, 812), (720, 770), (770, 790), (812, 785)], fill=sc(GOLD, 0.8 * oa), width=5)
        g.ellipse([800, 773, 826, 799], outline=sc(GOLD, 0.8 * oa), width=4)
    # eardrum: bulges inward with pressure, turns coral
    dcol = lerp(AQUA, CORAL, push)
    if pe > 0.5:
        da = (pe - 0.5) / 0.5
        g.line(qbez((650, 745), (650 + 90 * push, 810), (650, 875)), fill=sc(dcol, da), width=8)
    # water pressure arrows in the canal
    if ai > 0:
        for k, y in enumerate((785, 810, 835)):
            x0 = 440 + 10 * math.sin(t * 5 + k); x1 = x0 + 120 + 40 * push
            c = sc(AQUA, ai * pulse)
            g.line([(x0, y), (x1, y)], fill=c, width=5)
            g.polygon([(x1 + 18, y), (x1 - 4, y - 11), (x1 - 4, y + 11)], fill=c)
        text(f, (480, 940), "水壓", f_lab, AQUA, ai)
    # air flows up the eustachian tube and fills the middle ear
    af = seg(t, 19.2, 20.8)
    if 0 < af and t < 21.6:
        for k in range(10):
            u = ((t - 19.2) * 0.55 + k / 10) % 1.0
            if u > af: continue
            if u < 0.7:
                q = u / 0.7; x = 717 + (780 - 717) * q; y = 1245 + (920 - 1245) * q
            else:
                q = (u - 0.7) / 0.3; ang = k * 2.4
                x = 780 + 60 * q * math.cos(ang); y = 860 - 90 * q * abs(math.sin(ang))
            g.ellipse([x - 7, y - 7, x + 7, y + 7], fill=sc(WHITE, 0.9 * (1 - seg(t, 21.0, 21.6))))
        text(f, (800, 1300), "空氣從這裡補進來", f_lab, WHITE, seg(t, 19.6, 20.2) * (1 - seg(t, 21.2, 21.6)), "mm")
    # labels
    la = seg(t, 15.4, 16.0)
    text(f, (520, 712), "外耳道", f_lab, GREY, la, "mm")
    text(f, (660, 640), "耳膜", f_lab, lerp(GREY, CORAL, push), la, "mm")
    text(f, (790, 735), "中耳", f_lab, GREY, la, "mm")
    text(f, (900, 1100), "耳咽管", f_lab, GREY, la, "mm")
    text(f, (960, 900), "內耳", f_lab, GREY, la * 0.8, "mm")
    if push > 0.5:
        text(f, (560, 1060), "耳膜被往內推", f_lab, CORAL, (push - 0.5) * 2 * pulse, "mm")

# ---- Reels safe zone (top 14% / bottom 65% / right side for buttons) ----
SRC0, SRC1 = 330, 1600            # rows of the original drawing that hold the scene
SS = 1.00                          # scene scale
DX, DY = int((W - W * SS) / 2), 465
def safe_fit(arr):
    """shrink the scene layer and place it inside the safe zone; returns float32 full frame"""
    crop = Image.fromarray(arr[SRC0:SRC1])
    sw, sh = int(W * SS), int((SRC1 - SRC0) * SS)
    small = np.asarray(crop if SS == 1 else crop.resize((sw, sh), Image.LANCZOS), np.float32)
    out = np.zeros((H, W, 3), np.float32); out[DY:DY + sh, DX:DX + sw] = small
    return out
BAND_TOP0, BAND_TOP1 = 250, 462    # title + subtitle band
def fit_font(d, s, font, path, size, maxw):
    while d.textlength(s, font=font) > maxw and size > 30:
        size -= 2; font = F(path, size)
    return font

def frame(t):
    glow = Image.new("RGB", (W, H), (0, 0, 0)); g = ImageDraw.Draw(glow)   # glowing elements
    flat = Image.new("RGB", (W, H), (0, 0, 0)); f = ImageDraw.Draw(flat)   # crisp text, no glow

    # 1) depth axis draws down 0.2–2.4s
    pa = seg(t, 0.2, 2.4)
    hl = seg(t, 16.4, 17.2) * (0.6 + 0.4 * math.sin((t - 16.4) * 5) ** 2) * (1 - 0.5 * seg(t, 21.4, 22.0))
    tip = partial_line(g, [(AX, ydep(0)), (AX, ydep(30) + 40)], pa, GOLD, 6)
    if 0 < pa < 1: tip_dot(g, tip)
    if hl > 0:  # highlight 0-10 m segment
        g.line([(AX, ydep(0)), (AX, ydep(10))], fill=tuple(int(c * hl) for c in AQUA), width=14)
    for i, (m, atm, v) in enumerate(DEPTHS):
        a = seg(t, 0.4 + i * 0.5, 0.9 + i * 0.5)
        if a > 0:
            g.line([(AX - 18, ydep(m)), (AX + 18, ydep(m))], fill=tuple(int(c * a) for c in GOLD), width=5)
            text(f, (AX - 34, ydep(m)), f"{m} m", f_tick, GREY, a, "rm")
    text(f, (AX, ydep(0) - 70), "水深", f_lab, GREY, seg(t, 0.2, 0.8), "mm")

    ba = 1 - seg(t, 14.2, 14.8)   # balloons fade out for the ear scene
    # 2) ghost balloons + labels at each reached depth
    for i, (m, atm, v) in enumerate(DEPTHS):
        if t >= ARRIVE[i] and ba > 0:
            a = seg(t, ARRIVE[i], ARRIVE[i] + 0.5)
            r = radius(m)
            ghost = 0.35 if balloon_state(t) != m or (i < 3 and t > ARRIVE[i] + 0.3 and balloon_state(t) > m) else 1.0
            if balloon_state(t) > m + 0.01:
                draw_balloon(g, BX, ydep(m), r, tuple(int(c * 0.35 * ba) for c in AQUA), 3, face=False)
            text(f, (650, ydep(m) - 26), f"{atm} 大氣壓", f_lab, WHITE, a * ba)
            text(f, (650, ydep(m) + 26), f"體積 {v}", f_lab, AQUA, a * ba)

    # 3) moving balloon
    if t >= 2.6 and ba > 0:
        m = balloon_state(t); r = radius(m)
        p = seg(t, 2.6, 3.6)
        tp = draw_balloon(g, BX, ydep(m), r, tuple(int(c * ba) for c in AQUA), 6, p)
        if p < 1: tip_dot(g, tp)

    # 3b) ear cross-section
    pe = seg(t, 14.6, 15.8)
    if pe > 0:
        draw_ear(g, f, t, pe)

    # 4) volume drop per 10 m (left of axis) appears with highlight scene
    drops = [("−1/2", 0, 10), ("−1/6", 10, 20), ("−1/12", 20, 30)]
    for i, (s, m0, m1) in enumerate(drops):
        a = seg(t, 16.6 + i * 0.35, 17.1 + i * 0.35)
        if a > 0:
            col = AQUA if i == 0 else GREY
            fnt = F(SANS_B, 52) if i == 0 else f_delta
            text(f, (AX + 40, (ydep(m0) + ydep(m1)) / 2), "", fnt, col, a)
            text(f, (AX - 34, (ydep(m0) + ydep(m1)) / 2), s, fnt, col, a, "rm")

    # 5) formula P × V = 定值 (11.4s) – drawn left to right
    pf = seg(t, 11.5, 12.6)
    fo = 1 - seg(t, 19.2, 19.6)
    if pf > 0 and fo > 0:
        y = 1448; x0 = 300
        parts = [("P", f_math_i), (" × ", f_math), ("V", f_math_i), (" = ", f_math), ("定值", f_cjk_math)]
        widths = [g.textlength(s, font=fn) for s, fn in parts]; total = sum(widths); x = (W - total) / 2
        shown = total * pf; acc = 0
        for (s, fn), w_ in zip(parts, widths):
            if acc >= shown: break
            a = min(1, (shown - acc) / w_)
            text(g, (x, y), s, fn, GOLD, a * fo, "lm"); x += w_; acc += w_
        # underline sweep
        g.line([((W - total) / 2, y + 30), ((W - total) / 2 + total * pf, y + 30)], fill=tuple(int(c * fo) for c in GOLD), width=3)
        text(f, (W / 2, y + 58), "波以耳定律", f_lab, GREY, seg(t, 12.8, 13.6) * (1 - seg(t, 19.2, 19.6)), "mm")
    ea = seg(t, 19.4, 20.0)
    if ea > 0:
        text(g, (W / 2, 1460), "早平衡・常平衡", F(SANS_B, 72), AQUA, ea, "mm")

    # glow composite
    gnp = np.asarray(glow, np.float32)
    small = glow.resize((W // 4, H // 4), Image.BILINEAR)
    blur = np.asarray(small.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR), np.float32)
    dim = 1 - 0.75 * seg(t, 21.4, 22.0)
    content = np.clip((blur * 2.2 + gnp + np.asarray(flat, np.float32)) * dim, 0, 255).astype(np.uint8)
    img = BG + bokeh_layer(t) * 0.5 + safe_fit(content)
    img = np.clip(img, 0, 255).astype(np.uint8)
    out = Image.fromarray(img); d = ImageDraw.Draw(out)

    # bands
    d.rectangle([0, BAND_TOP0, W, BAND_TOP1], fill=BAND)
    d.line([(W / 2 - 300, 362), (W / 2 + 300, 362)], fill=(40, 95, 130), width=2)
    d.text((W / 2, 306), "下潛時，耳朵為什麼要平衡？", font=f_title, fill=WHITE, anchor="mm")
    d.text((W / 2, 1780), "小琉球・奧之海潛水", font=f_brand, fill=(150, 180, 200), anchor="mm")
    ta = seg(t, 21.6, 22.3)
    if ta > 0:
        tl = Image.new("RGB", (W, H), (0, 0, 0)); td = ImageDraw.Draw(tl)
        td.text((W / 2, 880), "那上升的時候呢？", font=F(SANS_B, 88), fill=tuple(int(c * ta) for c in GOLD), anchor="mm")
        tn = np.asarray(tl, np.float32)
        sm = np.asarray(tl.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR), np.float32)
        out = Image.fromarray(np.clip(np.asarray(out, np.float32) + tn + sm * 2, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(out)
    for a_, b_, s in SUBS:
        if a_ <= t < b_:
            al = min(1, (t - a_) / 0.2, (b_ - t) / 0.2)
            c = tuple(int(BAND[k] + (WHITE[k] - BAND[k]) * al) for k in range(3))
            d.text((W / 2, 412), s, font=fit_font(d, s, f_sub, SANS_B, 46, 860), fill=c, anchor="mm")
    return out

if PREVIEW:
    for s in PREVIEW:
        frame(float(s)).save(f"{OUT}_{s}.png")
    sys.exit()

ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
import json, os
TM = json.load(open(os.environ["TIMEMAP"])) if os.environ.get("TIMEMAP") else {"knots": [[0, 0], [DUR, DUR]], "dur": DUR}
def tmap(tr):
    K = TM["knots"]
    for (r0, d0), (r1, d1) in zip(K, K[1:]):
        if tr <= r1: return d0 + (d1 - d0) * (tr - r0) / (r1 - r0)
    return K[-1][1]
for i in range(int(TM["dur"] * FPS)):
    ff.stdin.write(frame(min(tmap(i / FPS), DUR - 1e-3)).tobytes())
ff.stdin.close(); ff.wait()
print("done", OUT)
