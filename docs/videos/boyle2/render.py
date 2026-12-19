#!/usr/bin/env python3
"""Boyle's law part 2 (ascent / never hold your breath), 1080x1920 @30fps.
Same glow-line style as ../boyle/render.py. Times are in real seconds and follow
timeline.json (start/end of each voiceover line). Pipes raw frames to ffmpeg.
  python3 render.py out.mp4            # silent video
  python3 render.py prev 5 12.3        # dump stills prev_5.png, prev_12.3.png
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SEG = json.load(open(os.path.join(HERE, "timeline.json")))   # [[start, end], ...] per line
S = [a for a, b in SEG]; E = [b for a, b in SEG]
W, H, FPS = 1080, 1920, 30
DUR = E[-1] + 1.6
OUT = sys.argv[1] if len(sys.argv) > 1 else "boyle2.mp4"
PREVIEW = sys.argv[2:]

SANS_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
SANS_R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
def F(path, size, idx=3):   # index 3 = Traditional Chinese
    return ImageFont.truetype(path, size, index=idx)

f_title = F(SANS_B, 64); f_sub = F(SANS_B, 46); f_lab = F(SANS_R, 46)
f_tick = F(SANS_R, 42); f_brand = F(SANS_R, 30); f_delta = F(SANS_B, 44); f_big = F(SANS_B, 72)

BAND = (12, 58, 92)
BG = np.array([6, 12, 20], np.float32)
GOLD = (255, 205, 110); AQUA = (110, 230, 255); WHITE = (240, 244, 248); GREY = (170, 180, 190); CORAL = (255, 115, 95)

TOP0, TOP1 = 150, 330
BOT0, BOT1 = 1640, 1860
AX = 230
def ydep(m): return 470 + m * 28
BX = 470
R0 = 112

def ease(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def seg(t, a, b): return ease((t - a) / (b - a))
def sc(col, a): return tuple(int(c * max(0, min(1, a))) for c in col)
def lerp(c1, c2, k): return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

rng = np.random.default_rng(7)
bubbles = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(8, 40), rng.uniform(10, 28), rng.uniform(0.3, 1.0)) for _ in range(45)]
def bokeh_layer(t):
    im = Image.new("RGB", (W // 4, H // 4), (0, 0, 0)); d = ImageDraw.Draw(im)
    for x, y, r, c, sp in bubbles:
        yy = (y - t * sp * 25) % H
        d.ellipse([(x - r) / 4, (yy - r) / 4, (x + r) / 4, (yy + r) / 4], fill=(int(c * 0.6), int(c * 1.1), int(c * 1.5)))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR), np.float32)

def partial_line(d, pts, p, col, w):
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; left = sum(L) * p; tip = pts[0]
    for i, l in enumerate(L):
        if left <= 0: break
        k = min(1, left / l) if l else 1; a, b = pts[i], pts[i + 1]
        tip = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
        d.line([a, tip], fill=col, width=w); left -= l
    return tip

def text(d, xy, s, font, col, alpha=1.0, anchor="la"):
    if alpha <= 0: return
    d.text(xy, s, font=font, fill=sc(col, alpha), anchor=anchor)

def tip_dot(d, p, r=9):
    if p: d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(255, 250, 230))

SUBS = [
    "上集說：下潛時，空氣會被壓扁",
    "那上升呢？把氣球從 30 米帶上來",
    "壓力變小，空氣就膨脹回來",
    "30 米 → 20 米，只大了 1/3",
    "20 米 → 10 米，大了一半",
    "最後 10 米到水面，直接變 2 倍！",
    "越接近水面，膨脹得越快",
    "如果憋著氣上升，肺裡的空氣也會膨脹",
    "肺撐不住就可能受傷：肺部過度擴張",
    "所以上升時，絕對不要憋氣",
    "保持正常呼吸，慢慢上升",
    "奧之海潛水，我們水裡見",
]
# (depth m, atm, volume label, change label vs previous stop)
STOPS = [(30, 4, "1/4", None), (20, 3, "1/3", "+1/3"), (10, 2, "1/2", "+1/2"), (0, 1, "1", "×2")]
# ascent legs, timed to lines 3/4/5
LEGS = [(S[3] + 0.1, S[3] + 1.7, 30, 20), (S[4] + 0.05, S[4] + 1.25, 20, 10), (S[5] + 0.1, S[5] + 1.6, 10, 0)]
ARRIVE = [1.2] + [b for a, b, m0, m1 in LEGS]

def depth_at(t):
    m = 30.0
    for a, b, m0, m1 in LEGS:
        if t >= a: m = m0 + (m1 - m0) * ease((t - a) / (b - a))
    return m

def radius(m): return R0 / ((1 + m / 10) ** (1 / 3))

def draw_balloon(d, cx, cy, r, col, w, p=1.0, face=True):
    if p <= 0: return None
    d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * p, fill=col, width=w)
    a = math.radians(-90 + 360 * p); tip = (cx + r * math.cos(a), cy + r * math.sin(a))
    if p >= 1:
        d.polygon([(cx, cy + r), (cx - 12, cy + r + 18), (cx + 12, cy + r + 18)], outline=col, width=max(2, w - 1))
        d.line([(cx, cy + r + 18), (cx + 10, cy + r + 50)], fill=col, width=2)
        if face:
            e = max(5, r * 0.07)
            for sx in (-1, 1):
                d.ellipse([cx + sx * r * 0.3 - e, cy - r * 0.15 - e, cx + sx * r * 0.3 + e, cy - r * 0.15 + e], fill=col)
            d.arc([cx - r * 0.25, cy - r * 0.05, cx + r * 0.25, cy + r * 0.35], 20, 160, fill=col, width=3)
    return tip

# ---------------- lungs ----------------
LX = 540; MOUTH = 640; FORK = 830
LOBES = [(-1, 385, 1080), (1, 695, 1080)]   # side, cx, cy
def lobe_pts(side, cx, cy, s):
    """bean-shaped lobe: flat-ish inner edge facing the trachea; s = scale"""
    pts = []
    for k in range(73):
        a = math.radians(-90 + k * 5)
        rx, ry = 135, 250
        x = math.cos(a) * rx; y = math.sin(a) * ry
        if x * side < 0: x *= 0.55      # inner side flatter (side=-1: inner side is +x)
        if y < 0: x *= 0.82 + 0.18 * (1 + y / ry)  # narrower apex
        pts.append((cx + x * s * -side, cy + y * s))
    return pts

def lung_scale(t):
    grow = seg(t, S[7] + 1.0, E[7] + 0.4)       # holding breath while rising: swell
    relax = seg(t, S[9] + 0.2, S[9] + 1.4)      # breathe out: back to normal
    breathe = 0.035 * math.sin((t - S[9]) * 2.6) * seg(t, S[10] - 0.6, S[10] + 0.2)
    shake = 0.012 * math.sin(t * 40) * seg(t, S[8], S[8] + 0.4) * (1 - relax)
    return 1 + 0.22 * grow * (1 - relax) + breathe + shake, grow * (1 - relax)

def draw_lungs(g, f, t):
    pl = seg(t, S[7] - 0.3, S[7] + 1.0)
    fade = 1 - seg(t, S[11] - 0.2, S[11] + 0.4) * 0.6
    s, stress = lung_scale(t)
    col = sc(lerp(AQUA, CORAL, stress), fade)
    # trachea + bronchi
    for side in (-1, 1):
        tube = [(LX + side * 22, MOUTH), (LX + side * 22, FORK), (LX + side * 95, FORK + 70), (LX + side * 120, FORK + 170)]
        tp = partial_line(g, tube, pl, sc(GOLD, fade), 5)
        if 0 < pl < 1: tip_dot(g, tp)
        for side_, cx, cy in LOBES:
            if side_ != side: continue
            pts = lobe_pts(side, cx, cy, s)
            tp = partial_line(g, pts, pl, col, 6)
            if 0 < pl < 1: tip_dot(g, tp)
            if pl >= 1:   # small branches inside
                bx, by = LX + side * 120, FORK + 170
                for dx, dy in ((40, 80), (-10, 120), (70, 10)):
                    g.line([(bx, by), (bx + side * dx * s, by + dy * s)], fill=sc(col, 0.6), width=3)
    lab = seg(t, S[7] + 0.6, S[7] + 1.2) * fade
    text(f, (LX, 1250), "肺", f_lab, GREY, lab, "mm")
    # breath-hold: airway closed
    hold = seg(t, S[7] + 0.4, S[7] + 0.9) * (1 - seg(t, S[9], S[9] + 0.4))
    if hold > 0:
        g.line([(LX - 60, MOUTH - 6), (LX + 60, MOUTH - 6)], fill=sc(CORAL, hold), width=12)
        text(f, (LX + 80, MOUTH - 8), "憋氣：氣道關閉", f_lab, CORAL, hold, "lm")
    # rising depth counter while holding breath
    rc = seg(t, S[7] + 1.0, S[7] + 1.4) * (1 - seg(t, S[9], S[9] + 0.4))
    if rc > 0:
        dm = 10 * (1 - seg(t, S[7] + 1.0, E[7] + 0.4))
        text(f, (LX, 420), f"上升中 ▲  {dm:4.1f} m", f_delta, AQUA, rc, "mm")
    # expansion arrows pushing outward
    if stress > 0.05:
        pulse = 0.7 + 0.3 * math.sin(t * 8)
        for side, cx, cy in LOBES:
            for ang in (-40, 0, 40):
                a = math.radians(ang); ox = side
                x0 = cx + ox * 150 * s * math.cos(a); y0 = cy + 250 * s * math.sin(a) * 0.8
                x1 = x0 + ox * 55 * math.cos(a); y1 = y0 + 55 * math.sin(a) * 0.8
                c = sc(CORAL, stress * pulse)
                g.line([(x0, y0), (x1, y1)], fill=c, width=5)
                g.ellipse([x1 - 7, y1 - 7, x1 + 7, y1 + 7], fill=c)
    # warning
    wa = seg(t, S[8] + 0.2, S[8] + 0.8) * (1 - seg(t, S[9], S[9] + 0.4))
    if wa > 0:
        pulse = 0.75 + 0.25 * math.sin(t * 9)
        for side, cx, cy in LOBES:   # little tears on the outer edge
            x = cx + side * 132 * s; y = cy - 60
            zig = [(x, y), (x + side * 18, y + 16), (x - side * 4, y + 30), (x + side * 16, y + 48)]
            g.line(zig, fill=sc(CORAL, wa * pulse), width=4)
        text(g, (LX, 1440), "肺部過度擴張", F(SANS_B, 60), CORAL, wa * pulse, "mm")
    # breathing out: bubbles from the mouth
    bo = seg(t, S[9], S[9] + 0.4) * (1 - seg(t, S[11] - 0.2, S[11] + 0.4))
    if bo > 0:
        for k in range(8):
            u = ((t - S[9]) * 0.45 + k / 8) % 1.0
            x = LX + 18 * math.sin(u * 9 + k); y = MOUTH - 20 - u * 220; r = 6 + 10 * u
            g.ellipse([x - r, y - r, x + r, y + r], outline=sc(WHITE, bo * (1 - u)), width=3)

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
    glow = Image.new("RGB", (W, H), (0, 0, 0)); g = ImageDraw.Draw(glow)
    flat = Image.new("RGB", (W, H), (0, 0, 0)); f = ImageDraw.Draw(flat)
    ba = 1 - seg(t, S[7] - 0.6, S[7])   # balloon scene fades out before the lungs

    if ba > 0:
        # depth axis
        pa = seg(t, 0.1, 1.6)
        tip = partial_line(g, [(AX, ydep(0)), (AX, ydep(30) + 40)], pa, sc(GOLD, ba), 6)
        if 0 < pa < 1: tip_dot(g, tip)
        hl = seg(t, S[6], S[6] + 0.6) * (0.6 + 0.4 * math.sin((t - S[6]) * 5) ** 2)
        if hl > 0:
            g.line([(AX, ydep(0)), (AX, ydep(10))], fill=sc(CORAL, hl * ba), width=14)
        for i, m in enumerate((0, 10, 20, 30)):
            a = seg(t, 0.3 + i * 0.25, 0.7 + i * 0.25) * ba
            g.line([(AX - 18, ydep(m)), (AX + 18, ydep(m))], fill=sc(GOLD, a), width=5)
            text(f, (AX - 34, ydep(m)), f"{m} m", f_tick, GREY, a, "rm")
        text(f, (AX, ydep(0) - 70), "水深", f_lab, GREY, seg(t, 0.2, 0.8) * ba, "mm")
        # recap: faint ghost of the descent path
        rec = seg(t, 0.6, 1.2) * (1 - seg(t, S[1], S[1] + 0.6))
        text(f, (BX + 250, ydep(30) + 110), "（上集：一路被壓到 1/4）", f_lab, GREY, rec * ba, "mm")

        m_now = depth_at(t)
        # stops: ghost balloons + labels
        for i, (m, atm, v, dl) in enumerate(STOPS):
            if t < ARRIVE[i]: continue
            a = seg(t, ARRIVE[i], ARRIVE[i] + 0.5) * ba
            if m_now < m - 0.01:
                draw_balloon(g, BX, ydep(m), radius(m), sc(AQUA, 0.35 * ba), 3, face=False)
            hot = (i == 3)
            text(f, (680, ydep(m) - 26), f"{atm} 大氣壓", f_lab, WHITE, a)
            text(f, (680, ydep(m) + 26), f"體積 {v}", f_lab, CORAL if hot else AQUA, a)
            if dl:
                fnt = F(SANS_B, 60) if hot else f_delta
                text(f, (AX - 34, (ydep(m) + ydep(m + 10)) / 2), dl, fnt, CORAL if hot else AQUA, a, "rm")
        # moving balloon
        p = seg(t, 0.8, 1.8)
        r = radius(m_now)
        bcol = lerp(AQUA, CORAL, seg(t, LEGS[2][0], LEGS[2][1]) * 0.6)
        tp = draw_balloon(g, BX, ydep(m_now), r, sc(bcol, ba), 6, p)
        if 0 < p < 1: tip_dot(g, tp)
        # "going up?" arrow
        ua = seg(t, S[1], S[1] + 0.5) * (1 - seg(t, S[3], S[3] + 0.3))
        if ua > 0:
            bob = 10 * math.sin(t * 4)
            x = BX + 170; y0 = ydep(30) + 40 + bob; y1 = ydep(30) - 120 + bob
            g.line([(x, y0), (x, y1)], fill=sc(GOLD, ua * ba), width=6)
            g.polygon([(x, y1 - 26), (x - 18, y1 + 4), (x + 18, y1 + 4)], fill=sc(GOLD, ua * ba))
        # pressure easing off: inward arrows shrink and fade around the balloon
        pr = seg(t, S[2], S[2] + 0.4) * (1 - seg(t, E[2] - 0.6, E[2]))
        if pr > 0:
            k = seg(t, S[2] + 0.3, E[2] - 0.4)
            cy = ydep(30); rr = radius(30)
            for j in range(8):
                a = j * math.pi / 4
                L = 60 * (1 - 0.7 * k)
                ox, oy = math.cos(a), math.sin(a)
                x0, y0 = BX + ox * (rr + 30 + L), cy + oy * (rr + 30 + L)
                x1, y1 = BX + ox * (rr + 30), cy + oy * (rr + 30)
                c = sc(AQUA, pr * (1 - 0.6 * k) * ba)
                g.line([(x0, y0), (x1, y1)], fill=c, width=5)
                g.polygon([(x1 - ox * 4 + oy * 0, y1), (x1 + ox * 16 - oy * 10, y1 + oy * 16 + ox * 10), (x1 + ox * 16 + oy * 10, y1 + oy * 16 - ox * 10)], fill=c)
            text(f, (BX + 250, ydep(30) + 130), "水壓變小", f_lab, AQUA, pr * ba, "mm")
        # "the shallower, the faster"
        fa = seg(t, S[6] + 0.3, S[6] + 0.9) * ba
        text(g, (W / 2, 1440), "越淺，膨脹越快", f_big, CORAL, fa, "mm")

    if t > S[7] - 0.4:
        draw_lungs(g, f, t)

    na = seg(t, S[9] + 0.3, S[9] + 0.9) * (1 - seg(t, S[10], S[10] + 0.3))
    text(g, (W / 2, 1440), "絕對不要憋氣", f_big, CORAL, na, "mm")
    ra = seg(t, S[10] + 0.1, S[10] + 0.6) * (1 - seg(t, S[11], S[11] + 0.4))
    text(g, (W / 2, 1440), "正常呼吸・慢慢上升", f_big, AQUA, ra, "mm")

    gnp = np.asarray(glow, np.float32)
    blur = np.asarray(glow.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR), np.float32)
    dim = 1 - 0.75 * seg(t, S[11] - 0.2, S[11] + 0.4)
    content = np.clip((blur * 2.2 + gnp + np.asarray(flat, np.float32)) * dim, 0, 255).astype(np.uint8)
    img = BG + bokeh_layer(t) * 0.5 + safe_fit(content)
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(out)

    d.rectangle([0, BAND_TOP0, W, BAND_TOP1], fill=BAND)
    d.line([(W / 2 - 300, 362), (W / 2 + 300, 362)], fill=(40, 95, 130), width=2)
    d.text((W / 2, 306), "上升時，為什麼不能憋氣？", font=f_title, fill=WHITE, anchor="mm")
    d.text((W / 2, 1780), "小琉球・奧之海潛水", font=f_brand, fill=(150, 180, 200), anchor="mm")
    ta = seg(t, S[11] + 0.1, S[11] + 0.8)
    if ta > 0:
        tl = Image.new("RGB", (W, H), (0, 0, 0)); td = ImageDraw.Draw(tl)
        td.text((W / 2, 880), "我們水裡見", font=F(SANS_B, 96), fill=sc(GOLD, ta), anchor="mm")
        td.text((W / 2, 1010), "慢慢上・正常呼吸", font=F(SANS_B, 54), fill=sc(AQUA, ta), anchor="mm")
        tn = np.asarray(tl, np.float32)
        sm = np.asarray(tl.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR), np.float32)
        out = Image.fromarray(np.clip(np.asarray(out, np.float32) + tn + sm * 2, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(out)
    for (a_, b_), s in zip(SEG, SUBS):
        b_ += 0.3
        if a_ - 0.15 <= t < b_:
            al = min(1, (t - a_ + 0.15) / 0.2, (b_ - t) / 0.2)
            d.text((W / 2, 412), s, font=fit_font(d, s, f_sub, SANS_B, 46, 860), fill=lerp(BAND, WHITE, al), anchor="mm")
    return out

if PREVIEW:
    for s in PREVIEW:
        frame(float(s)).save(f"{OUT}_{s}.png")
    sys.exit()

ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)):
    ff.stdin.write(frame(i / FPS).tobytes())
ff.stdin.close(); ff.wait()
print("done", OUT, DUR)
