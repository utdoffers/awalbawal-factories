#!/usr/bin/env python3
# ✈️🖼️ WP-1757 — رسمُ بطاقة منشور السفر اليومي (4:5 · 2160×2700 · قالب td1) لمّا ما له صورُ باقات.
#   air  = عرضُ شركة طيران (نسبة · وجهات · آخر يوم) · drop = سعرٌ نزل · list = وجهاتُ الليلة بأسعارها.
# ⚖️ كلُّ نصٍّ من البند كما جاء من الخادم (lib/tdcard.js). ما دخل مكانه ⇐ `over` ⇐ ما يُرفع والمنشورُ ينزل نصًّا.
import io, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, features
try:
    import nocount
except ImportError:
    import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import nocount
nocount.install()
assert features.check("raqm"), "لا raqm ⇒ لن يتشكّل العربي"

HERE = os.path.dirname(os.path.abspath(__file__))
F7, F4, MARK = (os.path.join(HERE, "fonts", "plexfull-700.ttf"), os.path.join(HERE, "fonts", "plexfull-400.ttf"), os.path.join(HERE, "mark.png"))
GOLD, GD, WW, CH, GR, LINE, WHITE = (232, 196, 84), (138, 109, 30), (251, 249, 244), (26, 26, 26), (107, 107, 107), (226, 220, 205), (255, 255, 255)
PAL = {"air": ((92, 74, 176), (34, 24, 92)), "drop": ((238, 112, 92), (150, 30, 46)), "list": ((78, 160, 230), (22, 84, 168))}
K = 2
W, H = 1080 * K, 1350 * K


def _f(b, s): return ImageFont.truetype(F7 if b else F4, max(8, int(s * K)), layout_engine=ImageFont.Layout.RAQM)


def render_td(it):
    """البند (من /api/travelday/card/todo) ⇒ (jpg bytes, over[])"""
    over, kind = [], it.get("kind") or "list"
    c1, c2 = PAL.get(kind, PAL["list"])
    # بلا وجهاتٍ تحت ⇒ اللونُ ينزل لتحت والكلامُ يتوسّطه (ما يبقى نصفٌ فاضي)
    band = 420 if kind == "list" else 750 if it.get("chips") else 960 if it.get("until") else 1200
    dy = max(0, (band - 750) // 2)
    img = Image.new("RGB", (W, H), WW); d = ImageDraw.Draw(img)

    def tw(t, b, s): return d.textlength(t, font=_f(b, s), direction="rtl") / K

    def T(x, y, t, b, s, c, a="ms", mw=920, mn=22):
        while s > mn and tw(t, b, s) > mw: s -= 2
        if tw(t, b, s) > mw + 1: over.append("نصٌّ أعرضُ من مكانه: " + t[:30])
        d.text((x * K, y * K), t, font=_f(b, s), fill=c, anchor=a, direction="rtl")

    def box(x0, y0, x1, y1, r, fill, shadow=False):
        nonlocal d
        if shadow:
            m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle((x0 * K, (y0 + 6) * K, x1 * K, (y1 + 6) * K), r * K, fill=45)
            img.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), m.filter(ImageFilter.GaussianBlur(10 * K))); d = ImageDraw.Draw(img)
        d.rounded_rectangle((x0 * K, y0 * K, x1 * K, y1 * K), r * K, fill=fill)

    def plane(cx, cy, s, ang, col):
        P = [(1.0, 0), (.9, -.09), (-0.2, -0.12), (-0.5, -0.9), (-0.3, -0.9), (.3, -.12), (.9, -.09), (1.0, 0), (.9, .09), (.3, .12), (-0.3, 0.9), (-0.5, 0.9),
             (-0.2, 0.12), (-0.85, 0.08), (-1.05, 0.35), (-0.93, 0.35), (-.72, 0), (-0.93, -0.35), (-1.05, -0.35), (-0.85, -0.08), (-0.2, -0.12)]
        ca, sa = math.cos(ang), math.sin(ang)
        d.polygon([((cx + s * (x * ca - y * sa)) * K, (cy + s * (x * sa + y * ca)) * K) for x, y in P], fill=col)

    for y in range(band * K):
        t = y / (band * K); d.line((0, y, W, y), fill=tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)))
    # مسارُ طيارةٍ منقّط خلف الكلام
    pale = tuple(int(c + (255 - c) * .32) for c in c1)
    for i in range(0, 34, 2):
        a, b = [(40 + j * 7, 236 - j * 3.1 - 0.035 * j * j) for j in (i, i + 1)]
        d.line((a[0] * K, a[1] * K, b[0] * K, b[1] * K), fill=pale, width=4 * K)
    plane(318, 84, 46, -0.55, WHITE)
    try:
        mk = Image.open(MARK).convert("RGBA").resize((64 * K, 64 * K), Image.LANCZOS); img.paste(mk, (956 * K, 36 * K), mk); d = ImageDraw.Draw(img)
    except Exception: pass
    T(944, 82, "أول بأول", True, 40, WHITE, a="rs", mw=360)

    if kind == "list":
        T(540, 250, it.get("title") or "", True, 76, WHITE, mn=40)
        if it.get("sub"): T(540, 330, it["sub"], False, 42, GOLD, mn=26)
        rows = it.get("rows") or []
        if not 2 <= len(rows) <= 4: over.append("عددُ الوجهات ما يصلح")
        top, bot, gap = band + 36, 1180 if it.get("note") else 1230, 22
        h = min(220, (bot - top - gap * (len(rows) - 1)) / max(1, len(rows)))
        y = top + (bot - top - h * len(rows) - gap * (len(rows) - 1)) / 2
        for r in rows:
            box(60, y, 1020, y + h, 26, WHITE, shadow=True)
            d.rounded_rectangle((1002 * K, y * K, 1020 * K, (y + h) * K), 9 * K, fill=c2)
            cap, ls = r.get("cap") or "", r.get("lines") or []
            if cap:
                T(970, y + h * .44, r["name"], True, 46, CH, a="rs", mw=360, mn=28); T(970, y + h * .78, cap, False, 30, GR, a="rs", mw=360)
            else: T(970, y + h * .5 + 18, r["name"], True, 52, CH, a="rs", mw=360, mn=28)
            for i, t in enumerate(ls):
                yy = y + h * .5 + 14 if len(ls) == 1 else y + h * (.42 if i == 0 else .76)
                T(90, yy, t, i == 0, 36 if i == 0 else 30, GD if i == 0 else CH, a="ls", mw=490, mn=22)
            y += h + gap
        if it.get("note"): T(540, 1228, it["note"], False, 28, GR)
    else:
        T(540, 232 + dy, it.get("title") or "", True, 68, WHITE, mn=40)
        T(540, 326 + dy, it.get("pre") or "", False, 48, (236, 234, 250), mn=30)
        big = it.get("big") or ""
        if not big: over.append("بلا رقمٍ كبير")
        T(540, 570 + dy, big, True, 290 if len(big) <= 4 else 150, GOLD, mw=940, mn=80)
        T(540, 668 + dy, it.get("sub") or "", True, 46, WHITE, mn=28)
        chips, y = it.get("chips") or [], band + 40
        if len(chips) > 6: over.append("وجهاتٌ أكثر من المكان")
        if chips:
            T(1020, y + 36, "من وجهات العرض", True, 36, CH, a="rs"); y += 60
            lines = [chips[i:i + 3] for i in range(0, len(chips), 3)]
            for ln in lines:
                w = 304; x = 540 + (len(ln) * w + (len(ln) - 1) * 24) / 2
                for c in ln:
                    box(x - w, y, x, y + 84, 42, WHITE, shadow=True); T(x - w / 2, y + 55, c, True, 36, c2, mw=w - 40); x -= w + 24
                y += 104
        else: y += 60
        if it.get("until"):
            box(60, y + 14, 1020, y + 114, 24, c2); T(540, y + 80, it["until"], True, 46, GOLD, mn=30); y += 114
        if it.get("cond"): T(540, y + 50, it["cond"], False, 30, GR); y += 50
        if y > 1240 and (chips or it.get("until") or it.get("cond")): over.append("الكلامُ أطولُ من الصورة")
    T(540, 1282, it.get("foot") or "", False, 28, GR)
    d.text((540 * K, 1324 * K), "awalbawal.com", font=_f(False, 24), fill=GR, anchor="ms")
    out = io.BytesIO(); img.save(out, "JPEG", quality=88, optimize=True, progressive=True)
    return out.getvalue(), over
