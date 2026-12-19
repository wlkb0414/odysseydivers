#!/usr/bin/env python3
"""上升篇：上升時為什麼不能憋氣。Same glow-line style as the Boyle's law video."""
import sys, os, json, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

DUR = 24.5
OUT = sys.argv[1] if len(sys.argv) > 1 else "ascent.mp4"
PREVIEW = sys.argv[2:]

SUBS = [
    (0.3, 3.0, "上次說下潛，那上升的時候呢？"),
    (3.0, 5.2, "我們把氣球從 30 米帶上來"),
    (5.2, 8.4, "越往上，壓力越小，空氣就越膨脹"),
    (8.4, 11.4, "最後這 10 米，體積直接變兩倍"),
    (11.4, 13.6, "肺裡的空氣，也一樣"),
    (13.6, 16.4, "如果憋氣上升，肺就會被撐過頭"),
    (16.4, 19.2, "所以上升時，要一直呼吸、不要憋氣"),
    (19.2, 22.0, "慢慢上，在 5 米停留 3 分鐘"),
    (22.0, 24.5, "安全上升，才能下次再潛"),
]
# depth, atm, volume label (relative to the balloon at 30 m)
DEPTHS = [(30, 4, "1"), (20, 3, "4/3"), (10, 2, "2"), (0, 1, "4")]
KEYS = [(0, 30), (5.4, 30), (6.8, 20), (7.3, 20), (8.6, 10), (8.9, 10), (10.4, 0)]
ARRIVE = {30: 2.6, 20: 6.8, 10: 8.6, 0: 10.4}
R30 = 70

def bdepth(t):
    for (t0, m0), (t1, m1) in zip(KEYS, KEYS[1:]):
        if t <= t1: return m0 + (m1 - m0) * ease((t - t0) / (t1 - t0))
    return KEYS[-1][1]
def radius(m): return R30 * ((4 / (1 + m / 10)) ** (1 / 3))

def lobe(cx, cy, w, h, s, side):
    """lung lobe outline as polygon; s = inflation scale"""
    pts = []
    for k in range(61):
        a = 2 * math.pi * k / 60
        x = math.cos(a); y = math.sin(a)
        # flatter inner edge, rounder top
        if x * side < 0: x *= 0.55
        if y < 0: y *= 1.05
        pts.append((cx + x * w * s, cy + y * h * s))
    return pts

def draw_lungs(g, f, t):
    pl = seg(t, 11.8, 13.0)                       # draw-in
    fade = 1 - seg(t, 19.2, 19.8)
    if pl <= 0 or fade <= 0: return
    hold = seg(t, 13.8, 15.4) * (1 - seg(t, 16.6, 17.6))   # breath-hold overexpansion
    breathe = 0.04 * math.sin(t * 3.2) * seg(t, 16.8, 17.6)
    s = 1.0 + 0.32 * hold + breathe
    col = sc(lerp(AQUA, CORAL, hold), fade)
    gc = sc(GOLD, fade)
    # trachea + bronchi
    partial_line(g, [(690, 560), (690, 760), (610, 830)], pl, gc, 6)
    partial_line(g, [(690, 760), (770, 830)], pl, gc, 6)
    # rib-cage limit (fixed, grey dashed)
    for side, cx in ((-1, 580), (1, 800)):
        pts = lobe(cx, 980, 150 * 1.12, 230 * 1.12, 1.0, side)
        for i in range(0, len(pts) - 1, 2):
            g.line([pts[i], pts[i + 1]], fill=sc(GREY, 0.55 * pl * fade), width=3)
    # lobes
    for side, cx in ((-1, 580), (1, 800)):
        pts = lobe(cx, 980, 150, 230, s, side)
        tp = partial_line(g, pts, pl, col, 7)
        if pl < 1: tip_dot(g, tp)
    la = seg(t, 12.6, 13.2) * fade
    text(f, (580, 980), "肺", F(SANS_B, 60), WHITE, la, "mm")
    text(f, (800, 980), "肺", F(SANS_B, 60), WHITE, la, "mm")
    text(f, (930, 1290), "胸腔", f_lab, GREY, la * 0.9, "mm")
    if hold > 0.3:
        pulse = 0.75 + 0.25 * math.sin(t * 7)
        a = min(1, (hold - 0.3) / 0.4) * fade
        text(f, (690, 500), "憋氣 ×", F(SANS_B, 56), CORAL, a * pulse, "mm")
        text(f, (690, 1330), "空氣膨脹，肺被撐過頭", f_lab, CORAL, a, "mm")
    # breathing: bubbles out through the airway
    ba = seg(t, 17.0, 17.6) * fade
    if ba > 0:
        for k in range(8):
            u = ((t - 17.0) * 0.6 + k / 8) % 1.0
            y = 760 - u * 320; x = 690 + 18 * math.sin(u * 9 + k)
            r = 6 + 10 * u
            g.ellipse([x - r, y - r, x + r, y + r], outline=sc(WHITE, ba * (1 - u)), width=3)
        text(f, (690, 1330), "一直呼吸 ✓", F(SANS_B, 52), AQUA, ba * (1 - seg(t, 19.0, 19.4)), "mm")

def frame(t):
    glow = Image.new("RGB", (W, H), (0, 0, 0)); g = ImageDraw.Draw(glow)
    flat = Image.new("RGB", (W, H), (0, 0, 0)); f = ImageDraw.Draw(flat)

    # depth axis
    pa = seg(t, 0.2, 2.4)
    tip = partial_line(g, [(AX, ydep(0)), (AX, ydep(30) + 40)], pa, GOLD, 6)
    if 0 < pa < 1: tip_dot(g, tip)
    for i, m in enumerate((0, 10, 20, 30)):
        a = seg(t, 0.4 + i * 0.5, 0.9 + i * 0.5)
        if a > 0:
            g.line([(AX - 18, ydep(m)), (AX + 18, ydep(m))], fill=sc(GOLD, a), width=5)
            text(f, (AX - 34, ydep(m)), f"{m} m", f_tick, GREY, a, "rm")
    text(f, (AX, ydep(0) - 70), "水深", f_lab, GREY, seg(t, 0.2, 0.8), "mm")
    # highlight last 10 m
    hl = seg(t, 10.0, 10.8) * (0.6 + 0.4 * math.sin((t - 10) * 5) ** 2) * (1 - 0.6 * seg(t, 11.6, 12.4)) * (1 - seg(t, 19.0, 19.5))
    if hl > 0:
        g.line([(AX, ydep(0)), (AX, ydep(10))], fill=sc(AQUA, hl), width=14)
    # growth factor per 10 m
    for i, (s, m0, m1) in enumerate([("×4/3", 30, 20), ("×1.5", 20, 10), ("×2", 10, 0)]):
        a = seg(t, 9.4 + i * 0.35, 9.9 + i * 0.35) * (1 - seg(t, 19.0, 19.5))
        if a > 0:
            big = i == 2
            text(f, (AX - 34, (ydep(m0) + ydep(m1)) / 2), s, F(SANS_B, 56) if big else f_delta, CORAL if big else GREY, a, "rm")

    # balloons (fade out for the lung scene)
    ba = 1 - seg(t, 11.4, 12.0)
    if ba > 0:
        m_now = bdepth(t)
        for m, atm, v in DEPTHS:
            if t >= ARRIVE[m]:
                a = seg(t, ARRIVE[m], ARRIVE[m] + 0.5) * ba
                if m_now < m - 0.01:
                    draw_balloon(g, BX, ydep(m), radius(m), sc(AQUA, 0.35 * ba), 3, face=False)
                text(f, (650, ydep(m) - 26), f"{atm} 大氣壓", f_lab, WHITE, a)
                text(f, (650, ydep(m) + 26), f"體積 {v}", f_lab, CORAL if m == 0 else AQUA, a)
        if t >= 2.6:
            p = seg(t, 2.6, 3.6)
            r = radius(m_now)
            col = lerp(AQUA, CORAL, seg(t, 10.0, 10.6))
            tp = draw_balloon(g, BX, ydep(m_now), r, sc(col, ba), 6, p)
            if p < 1: tip_dot(g, tp)

    draw_lungs(g, f, t)

    # safety stop: balloon waits at 5 m with a 3-minute clock
    sa = seg(t, 19.6, 20.2) * (1 - 0.75 * seg(t, 22.0, 22.6))
    if sa > 0:
        y5 = ydep(5)
        g.line([(AX - 18, y5), (AX + 18, y5)], fill=sc(AQUA, sa), width=6)
        text(f, (AX - 34, y5), "5 m", f_tick, AQUA, sa, "rm")
        g.line([(AX + 30, y5), (BX - 90, y5)], fill=sc(AQUA, 0.5 * sa), width=2)
        draw_balloon(g, BX, y5, R30 * 1.25, sc(AQUA, sa), 6)
        cx, cy, cr = 760, y5, 70
        prog = seg(t, 20.0, 21.8)
        g.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], outline=sc(GREY, 0.6 * sa), width=4)
        if prog > 0:
            g.arc([cx - cr, cy - cr, cx + cr, cy + cr], -90, -90 + 360 * prog, fill=sc(GOLD, sa), width=8)
        rem = 180 * (1 - prog); text(f, (cx, cy), f"{int(rem // 60)}:{int(rem % 60):02d}", F(SANS_B, 44), WHITE, sa, "mm")
        text(f, (cx, cy + cr + 40), "安全停留", f_lab, AQUA, sa, "mm")

    # composite
    gnp = np.asarray(glow, np.float32)
    blur = np.asarray(glow.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR), np.float32)
    dim = 1 - 0.7 * seg(t, 22.0, 22.6)
    img = BG + bokeh_layer(t) * 0.5 + (blur * 2.2 + gnp + np.asarray(flat, np.float32)) * dim
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    ea = seg(t, 22.2, 22.9)
    if ea > 0:
        tl = Image.new("RGB", (W, H), (0, 0, 0)); td = ImageDraw.Draw(tl)
        td.text((W / 2, 900), "安全上升", font=F(SANS_B, 96), fill=sc(GOLD, ea), anchor="mm")
        td.text((W / 2, 1030), "才能下次再潛", font=F(SANS_B, 64), fill=sc(AQUA, ea), anchor="mm")
        tn = np.asarray(tl, np.float32)
        sm = np.asarray(tl.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR), np.float32)
        out = Image.fromarray(np.clip(np.asarray(out, np.float32) + tn + sm * 2, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(out)
    d.rectangle([0, TOP0, W, TOP1], fill=BAND); d.rectangle([0, BOT0, W, BOT1], fill=BAND)
    d.rectangle([0, 0, W, TOP0], fill=(0, 0, 0)); d.rectangle([0, BOT1, W, H], fill=(0, 0, 0))
    d.text((W / 2, (TOP0 + TOP1) / 2 - 6), "上升時，為什麼不能憋氣？", font=f_title, fill=WHITE, anchor="mm")
    d.text((W / 2, BOT1 - 34), "小琉球・奧之海潛水", font=f_brand, fill=(170, 200, 220), anchor="mm")
    for a_, b_, s in SUBS:
        if a_ <= t < b_:
            al = min(1, (t - a_) / 0.2, (b_ - t) / 0.2)
            d.text((W / 2, BOT0 + 82), s, font=f_sub, fill=lerp(BAND, WHITE, al), anchor="mm")
    return out

if PREVIEW:
    for s in PREVIEW: frame(float(s)).save(f"{OUT}_{s}.png")
    sys.exit()

TM = json.load(open(os.environ["TIMEMAP"])) if os.environ.get("TIMEMAP") else {"knots": [[0, 0], [DUR, DUR]], "dur": DUR}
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
