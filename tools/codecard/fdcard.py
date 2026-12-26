#!/usr/bin/env python3
# ✈️🖼️ ═══ WP-1603 (Q2438) ⇐ WP-1693 (Q2554 · Q2555 · Q2556) — رسمُ تصميم منشور تذاكر الطيران (4:5 · 2160×2700) ═══
# قولُه 2026-12-18 «ما اعجبتني التغريده … ثالثا ما فيه صوره» ثمّ «الاثنين مع بعض» (رقم كبير فوق + تذاكر صعود) ثمّ «اعتمده وركّبه» (fd2).
# 🔄 WP-1693 «كل يوم تنزل بنفس الشكل» ثمّ «ابني بشكل جذري» (قالب fd3):
#   · لونُ السماء من زاوية اليوم (الخلطة أزرق · وجهة اليوم بنفسجي · تحت سقف كحلي · بحر فيروزي · طبيعة أخضر · نزل سعرها أحمر).
#   · رأسُ التصميم «مكس a b» (Q2555): `style` «price» رقمٌ كبير بالذهبي في الوسط · «art» رسمةُ الزاوية يسار والكلام يمين —
#     وصورةُ الوجهة الحقيقيّة لو موجودة في `places/<مفتاحها>.jpg` (المصدرُ «كل الخيارات مرونه» — تنضاف بكلمته وما وُجد يرجع للرسمة).
#   · أربعُ مدن (الرياض · جدة · الدمام · القصيم — Q2556) · لين ٤ تذاكر بالمدينة · مقاسُ التذكرة يتحسب من عددها ليبقى 4:5.
#   · الشهرُ على شريط التذكرة («بالشهر بس») · و«بدل X» مكانه في «نزل سعرها».
# ⚖️ كلُّ نصٍّ من البند كما جاء من الخادم (نصُّ التغريدة نفسُها) — لا رابطَ ولا اسمَ Kiwi يُكتب هنا (Q2438 «خلهم يفتحون»).
#    نصٌّ ما يدخل مكانه حتى بعد التصغير ⇐ ما يُرفع (`over`) والمنشورُ ينزل نصًّا — ما يوقفه.
import io, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, features
try:   # 🔢 WP-1355: «لا عدد لما في المنشور» قبل أيِّ رسم (nocount.py)
    import nocount
except ImportError:
    import sys as _sys_nc, os as _os_nc; _sys_nc.path.insert(0, _os_nc.path.dirname(_os_nc.path.abspath(__file__))); import nocount
nocount.install()
assert features.check("raqm"), "لا raqm ⇒ لن يتشكّل العربي"

HERE = os.path.dirname(os.path.abspath(__file__))
F7, F4, MARK = (os.path.join(HERE, "fonts", "plexfull-700.ttf"), os.path.join(HERE, "fonts", "plexfull-400.ttf"), os.path.join(HERE, "mark.png"))
PLACES = os.path.join(HERE, "places")
GOLD, GD, WW, CH, GR, LINE = (212, 175, 55), (138, 109, 30), (251, 249, 244), (26, 26, 26), (107, 107, 107), (226, 220, 205)
WHITE = (255, 255, 255)
# 🎨 لونُ كلِّ زاوية: (فوق · تحت) — والتحتُ لونُ شريط التذكرة وعناوين المدن
PAL = {
    "mix": ((78, 160, 230), (22, 84, 168)),
    "region": ((150, 112, 222), (66, 40, 138)),
    "cap": ((66, 88, 140), (16, 30, 66)),
    "sea": ((38, 196, 204), (8, 104, 146)),
    "nature": ((104, 182, 122), (24, 96, 62)),
    "alt": ((236, 150, 84), (142, 66, 20)),   # 🛬 WP-1867: المطار الأرخص
    "drop": ((238, 112, 92), (150, 30, 46)),
}
K = 2
W, H = 1080 * K, 1350 * K
BAND = 420                     # السماء
TOP, BOTTOM = BAND + 20, 1250  # مكانُ المدن
HEAD, VG, SPAN_L, SPAN_R, GAP = 44, 14, 120, 960, 24


def _f(b, s): return ImageFont.truetype(F7 if b else F4, max(8, int(s * K)), layout_engine=ImageFont.Layout.RAQM)
def _tw(d, t, b, s, rtl=True): return d.textlength(t, font=_f(b, s), direction="rtl" if rtl else "ltr") / K
def _fit(d, t, b, s, mw, mn=18, rtl=True):
    while s > mn and _tw(d, t, b, s, rtl) > mw: s -= 2
    return s


def _photo(key):
    """صورةُ الوجهة الحقيقيّة لو انضافت (places/<مفتاح>.jpg) ⇒ Image أو None."""
    if not key: return None
    for ext in (".jpg", ".jpeg", ".png"):
        p = os.path.join(PLACES, str(key) + ext)
        if os.path.isfile(p):
            try: return Image.open(p).convert("RGB")
            except Exception: return None
    return None


def render_fd(it):
    """البند (من /api/flightday/card/todo) ⇒ (jpg bytes, over[]) — `over` غيرُ فاضي ⇒ لا رفع."""
    over = []
    angle = it.get("angle") or "mix"
    sky1, sky2 = PAL.get(angle, PAL["mix"])
    NAVY = sky2
    style = it.get("style") or "price"
    img = Image.new("RGB", (W, H), WW)
    d = ImageDraw.Draw(img)

    def T(x, y, t, b, s, c, a="ms", mw=820, mn=18, rtl=True):
        sz = _fit(d, t, b, s, mw, mn, rtl)
        if _tw(d, t, b, sz, rtl) > mw + 1: over.append("نصٌّ أعرضُ من مكانه: " + t[:30])
        d.text((x * K, y * K), t, font=_f(b, sz), fill=c, anchor=a, direction="rtl" if rtl else "ltr")

    def plane(cx, cy, s, ang, col):
        P = [(1.0, 0), (-0.2, 0.12), (-0.3, 0.9), (-0.5, 0.9), (-0.45, 0.12), (-0.85, 0.1), (-0.95, 0.35), (-1.05, 0.35), (-1.0, 0),
             (-1.05, -0.35), (-0.95, -0.35), (-0.85, -0.1), (-0.45, -0.12), (-0.5, -0.9), (-0.3, -0.9), (-0.2, -0.12)]
        ca, sa = math.cos(ang), math.sin(ang)
        d.polygon([((cx + s * (x * ca - y * sa)) * K, (cy + s * (x * sa + y * ca)) * K) for x, y in P], fill=col)

    def P(pts): return [(x * K, y * K) for x, y in pts]

    def art(theme, x0, x1, base):
        """رسمةُ الزاوية بالأبيض الشفّاف بين x0 و x1 فوق خطّ `base`."""
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
        wa, wb = (255, 255, 255, 210), (255, 255, 255, 120)
        mx = (x0 + x1) / 2
        if theme == "sea":
            o.ellipse(((mx + 60) * K, (base - 250) * K, (mx + 150) * K, (base - 160) * K), fill=GOLD + (255,))
            for i, yy in enumerate((base - 70, base - 40, base - 10)):
                pts = [(x0 + t, yy + 10 * math.sin((t + i * 40) / 28)) for t in range(0, int(x1 - x0), 6)]
                o.line(P(pts), fill=wa if i == 0 else wb, width=6 * K)
            o.polygon(P([(mx - 70, base - 60), (mx - 58, base - 60), (mx - 40, base - 220), (mx - 50, base - 222)]), fill=wa)
            cx_, cy_ = mx - 45, base - 222   # سعفُ النخلة: ورقةٌ مقوّسة تنزل من الرأس لكلِّ جهة
            for a0 in (-2.9, -2.3, -1.75, -1.35, -0.8, -0.2):
                L_ = 95; tx, ty = cx_ + L_ * math.cos(a0), cy_ + L_ * math.sin(a0) + 38
                nx, ny = -math.sin(a0), math.cos(a0)
                mx_, my_ = (cx_ + tx) / 2, (cy_ + ty) / 2 - 22
                o.polygon(P([(cx_, cy_), (mx_ + 12 * nx, my_ + 12 * ny), (tx, ty), (mx_ - 12 * nx, my_ - 12 * ny)]), fill=(255, 255, 255, 230))
        elif theme == "nature":
            o.polygon(P([(x0, base), (x0 + 150, base - 220), (x0 + 300, base)]), fill=wb)
            o.polygon(P([(x0 + 120, base), (x0 + 290, base - 280), (x1, base)]), fill=wa)
            o.polygon(P([(x0 + 290, base - 280), (x0 + 250, base - 214), (x0 + 330, base - 214)]), fill=(255, 255, 255, 255))
            for tx in (x0 + 40, x0 + 90, x1 - 70):
                o.polygon(P([(tx, base - 110), (tx - 28, base), (tx + 28, base)]), fill=(255, 255, 255, 235))
        elif theme == "drop":
            for i, h in enumerate((220, 170, 120, 80)):
                bx = x0 + 30 + i * 80
                o.rounded_rectangle(((bx) * K, (base - h) * K, (bx + 54) * K, base * K), 8 * K, fill=wb)
            o.line(P([(x0 + 40, base - 260), (x1 - 60, base - 70)]), fill=wa, width=14 * K)
            o.polygon(P([(x1 - 30, base - 52), (x1 - 100, base - 60), (x1 - 52, base - 118)]), fill=wa)
        else:   # الخلطة · وجهة اليوم · تحت سقف: مدينةٌ وطيارة
            xs = [(0, 120), (50, 190), (110, 150), (165, 240), (230, 130), (285, 200), (345, 110)]
            for i, (dx, h) in enumerate(xs):
                bx = x0 + dx * (x1 - x0 - 60) / 360
                o.rectangle((bx * K, (base - h) * K, (bx + 52) * K, base * K), fill=wa if i % 2 else wb)
                for wy in range(int(base - h + 18), int(base - 14), 30):
                    o.rectangle(((bx + 12) * K, wy * K, (bx + 22) * K, (wy + 12) * K), fill=sky2 + (180,))
                    o.rectangle(((bx + 30) * K, wy * K, (bx + 40) * K, (wy + 12) * K), fill=sky2 + (180,))
        img.paste(ov, (0, 0), ov)

    # ① السماء: لونُ الزاوية — وصورةُ الوجهة لو موجودة (رأسُ «art»)
    pic = _photo((it.get("art") or {}).get("key")) if style == "art" else None
    if pic is not None:
        sw, sh = pic.size; tr = W / (BAND * K)
        if sw / sh > tr: nw = int(sh * tr); pic = pic.crop(((sw - nw) // 2, 0, (sw - nw) // 2 + nw, sh))
        else: nh = int(sw / tr); pic = pic.crop((0, (sh - nh) // 2, sw, (sh - nh) // 2 + nh))
        img.paste(pic.resize((W, BAND * K), Image.LANCZOS), (0, 0))
        sh_ = Image.new("L", (W, BAND * K), 0); sd = ImageDraw.Draw(sh_)
        for y in range(BAND * K): sd.line((0, y, W, y), fill=int(70 + 120 * y / (BAND * K)))
        img.paste(Image.new("RGB", (W, BAND * K), sky2), (0, 0), sh_)
    else:
        for y in range(BAND * K):
            t = y / (BAND * K); d.line((0, y, W, y), fill=tuple(int(sky1[i] + (sky2[i] - sky1[i]) * t) for i in range(3)))
    d = ImageDraw.Draw(img)
    try:
        mk = Image.open(MARK).convert("RGBA").resize((64 * K, 64 * K), Image.LANCZOS); img.paste(mk, (956 * K, 26 * K), mk)
    except Exception: pass
    d = ImageDraw.Draw(img)
    T(944, 72, "أول بأول", True, 40, WHITE, a="rs", mw=360)
    hook = it.get("hook") or {}
    if not hook.get("price"): over.append("بلا رقمٍ كبير")
    if style == "art" and pic is None:
        art(angle, 50, 470, BAND - 20)
        T(1040, 170, it.get("title") or "", True, 38, WHITE, a="rs", mw=540, mn=24)
        T(1040, 296, hook.get("price") or "", True, 100, GOLD, a="rs", mw=540, mn=60)
        T(1040, 356, hook.get("route") or "", False, 28, (240, 246, 252), a="rs", mw=540, mn=18)
    else:
        if pic is None:
            pts = [(40 + i * 5, 140 - 0.002 * (i * 5) ** 2 - i * 0.2) for i in range(30)]
            for i in range(0, len(pts) - 1, 2): d.line((pts[i][0] * K, pts[i][1] * K, pts[i + 1][0] * K, pts[i + 1][1] * K), fill=WHITE, width=3 * K)
            plane(218, 64, 30, -0.6, WHITE)
        T(540, 168, it.get("title") or "", True, 38, WHITE, mw=860, mn=24)
        T(540, 306, hook.get("price") or "", True, 120, GOLD, mw=900, mn=70)
        T(540, 368, hook.get("route") or "", False, 32, (240, 246, 252), mw=900, mn=20)

    # ② التذاكر: لكلِّ مدينة عنوانُها ثمّ تذاكرُها من اليمين — المقاسُ من عدد المدن والتذاكر
    groups = [g for g in (it.get("groups") or []) if g.get("rows")]
    if not groups: over.append("بلا مدن")
    if len(groups) > 4: over.append("أكثرُ من أربع مدن")
    if any(len(g["rows"]) > 4 for g in groups): over.append("أكثرُ من أربع تذاكر لمدينة")
    n = max(1, len(groups))
    TH = min(178, int((BOTTOM - TOP - n * (HEAD + VG) + VG) / n))
    if TH < 120: over.append("التذاكرُ أطولُ من الصورة")
    need = n * (HEAD + TH + VG) - VG
    y = TOP + max(0, (BOTTOM - TOP - need) / 2)
    sc = TH / 178
    for g in groups:
        T(SPAN_R, y + 32, g.get("city") or "", True, 32, NAVY, a="rs", mw=640)
        d.line((SPAN_L * K, (y + 20) * K, (SPAN_R - _tw(d, g.get("city") or "", True, _fit(d, g.get("city") or "", True, 32, 640)) - 16) * K, (y + 20) * K), fill=LINE, width=2 * K)
        y += HEAD
        rows = g["rows"][:4]
        k = max(3, len(rows))
        TW = (SPAN_R - SPAN_L - (k - 1) * GAP) / k
        for i, r in enumerate(rows):
            x1 = SPAN_R - i * (TW + GAP); x0 = x1 - TW; mx = (x0 + x1) / 2
            sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle((x0 * K, (y + 6) * K, x1 * K, (y + TH + 6) * K), 20 * K, fill=55)
            img.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), sh.filter(ImageFilter.GaussianBlur(10 * K))); d = ImageDraw.Draw(img)
            SB = 44
            d.rounded_rectangle((x0 * K, y * K, x1 * K, (y + TH) * K), 20 * K, fill=WHITE)
            d.rounded_rectangle((x0 * K, y * K, x1 * K, (y + SB) * K), 20 * K, fill=NAVY); d.rectangle((x0 * K, (y + 22) * K, x1 * K, (y + SB) * K), fill=NAVY)
            T(x1 - 16, y + 31, g.get("code") or "", True, 22, WHITE, a="rs", mw=70, rtl=False)
            T(x0 + 16, y + 31, r.get("code") or "", True, 22, GOLD, a="ls", mw=70, rtl=False)
            mid = r.get("was") or r.get("month") or ""
            if mid: T(mx, y + 30, mid, True, 19, (255, 236, 190) if r.get("was") else WHITE, mw=max(40, TW - 150), mn=12)
            else:
                for kk in range(-30, 36, 12): d.line(((mx + kk) * K, (y + 22) * K, (mx + kk + 6) * K, (y + 22) * K), fill=(170, 190, 220), width=2 * K)
            sub = r.get("sub") or ""   # 🗓️ WP-1867: سعرُ الموسم الجاي سطرٌ ثالث ⇒ الاسمُ والسعرُ يطلعون شوي
            T(mx, y + SB + (TH - SB) * (0.27 if sub else 0.40), r.get("dest") or "", True, int((32 if sub else 40) * min(1, sc + 0.1)), CH, mw=TW - 24, mn=20)
            dy = y + SB + (TH - SB) * (0.37 if sub else 0.56)
            for xx in range(int(x0 + 16), int(x1 - 16), 14): d.line((xx * K, dy * K, (xx + 7) * K, dy * K), fill=LINE, width=2 * K)
            for cx in (x0, x1): d.ellipse(((cx - 10) * K, (dy - 10) * K, (cx + 10) * K, (dy + 10) * K), fill=WW)
            T(mx, y + (SB + (TH - SB) * 0.63 if sub else TH - 16 * sc - 4), r.get("price") or "", True, int((28 if sub else 34) * min(1, sc + 0.1)), GD, mw=TW - 24, mn=18)
            if sub: T(mx, y + TH - 11 * sc, sub, True, int(23 * min(1, sc + 0.1)), NAVY, mw=TW - 24, mn=16)
        y += TH + VG
    T(540, 1286, it.get("foot") or "", False, 28, GR, mw=900, mn=20)
    d.text((540 * K, 1326 * K), "awalbawal.com", font=_f(False, 24), fill=GR, anchor="ms")
    out = io.BytesIO(); img.save(out, "JPEG", quality=88, optimize=True, progressive=True)
    return out.getvalue(), over
