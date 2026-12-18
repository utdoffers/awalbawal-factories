#!/usr/bin/env python3
# ✈️🖼️ ═══ WP-1603 (Q2438) — رسمُ تصميم منشور تذاكر الطيران (ثيم «أول بأول» الفاتح · 4:5 · 2160×2700) ═══
# قولُه 2026-12-18 «ما اعجبتني التغريده … ثالثا ما فيه صوره» ثمّ «خلطة» ثمّ «ابنها» — وبعد أوّل تصميم «التصميم ما يجذب»
#   ثمّ «الاثنين مع بعض» (رقم كبير فوق + تذاكر بشكل بطاقة صعود) ثمّ «اعتمده وركّبه» (قالب fd2):
#   فوق سماءٌ زرقاء متدرّجة: «أول بأول» · طيارةٌ بذيلٍ متقطّع · العنوان · **أرخصُ سعر كبير بالذهبي** · ومن وين لوين.
#   تحت لكلِّ مدينة عنوانُها ثمّ تذاكرُ صعود: شريطٌ كحليّ فيه رمزا المطارين (RUH → IST) · اسمُ الوجهة · خطٌّ مثقّب · «من X ريال».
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
GOLD, GD, WW, CH, GR, LINE = (212, 175, 55), (138, 109, 30), (251, 249, 244), (26, 26, 26), (107, 107, 107), (226, 220, 205)
SKY1, SKY2, NAVY, WHITE = (78, 160, 230), (22, 84, 168), (14, 40, 84), (255, 255, 255)
K = 2
W, H = 1080 * K, 1350 * K
BAND = 470                       # السماء
TWD, TH, GAP, HEAD = 282, 178, 27, 52   # التذكرة: عرض · طول · بين التذاكر · عنوانُ المدينة


def _f(b, s): return ImageFont.truetype(F7 if b else F4, int(s * K), layout_engine=ImageFont.Layout.RAQM)
def _tw(d, t, b, s, rtl=True): return d.textlength(t, font=_f(b, s), direction="rtl" if rtl else "ltr") / K
def _fit(d, t, b, s, mw, mn=18, rtl=True):
    while s > mn and _tw(d, t, b, s, rtl) > mw: s -= 2
    return s


def render_fd(it):
    """البند (من /api/flightday/card/todo) ⇒ (jpg bytes, over[]) — `over` غيرُ فاضي ⇒ لا رفع."""
    over = []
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

    # ① السماء: تدرّجٌ أزرق · طيارةٌ بذيلٍ متقطّع في الزاوية الفاضية
    for y in range(BAND * K):
        t = y / (BAND * K); d.line((0, y, W, y), fill=tuple(int(SKY1[i] + (SKY2[i] - SKY1[i]) * t) for i in range(3)))
    pts = [(40 + i * 5, 150 - 0.002 * (i * 5) ** 2 - i * 0.2) for i in range(30)]
    for i in range(0, len(pts) - 1, 2): d.line((pts[i][0] * K, pts[i][1] * K, pts[i + 1][0] * K, pts[i + 1][1] * K), fill=WHITE, width=3 * K)
    plane(218, 72, 30, -0.6, WHITE)
    try:
        mk = Image.open(MARK).convert("RGBA").resize((70 * K, 70 * K), Image.LANCZOS); img.paste(mk, (562 * K, 30 * K), mk)
    except Exception: pass
    T(552, 88, "أول بأول", True, 44, WHITE, a="rs", mw=400)
    hook = it.get("hook") or {}
    if not hook.get("price"): over.append("بلا رقمٍ كبير")
    T(540, 170, it.get("title") or "", True, 38, WHITE, mw=860, mn=26)
    T(540, 330, hook.get("price") or "", True, 128, GOLD, mw=900, mn=80)
    T(540, 395, hook.get("route") or "", False, 34, (235, 243, 252), mw=900, mn=24)

    # ② التذاكر: لكلِّ مدينة عنوانُها ثمّ تذاكرُها من اليمين
    groups = [g for g in (it.get("groups") or []) if g.get("rows")]
    if not groups: over.append("بلا مدن")
    if any(len(g["rows"]) > 3 for g in groups): over.append("أكثرُ من ثلاث تذاكر لمدينة")
    need = sum(HEAD + TH + 22 for g in groups) - (22 if groups else 0)   # ما بعد آخر مدينة فراغ
    room = 1250 - (BAND + 26)
    if need > room: over.append("التذاكرُ أطولُ من الصورة")
    y = BAND + 26 + max(0, (room - need) / 2)
    for g in groups:
        T(960, y + 36, g.get("city") or "", True, 36, NAVY, a="rs", mw=500)
        d.line((120 * K, (y + 24) * K, (950 - _tw(d, g.get("city") or "", True, 36) - 16) * K, (y + 24) * K), fill=LINE, width=2 * K)
        y += HEAD
        for i, r in enumerate(g["rows"][:3]):
            x1 = 960 - i * (TWD + GAP); x0 = x1 - TWD; mx = (x0 + x1) / 2
            sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle((x0 * K, (y + 6) * K, x1 * K, (y + TH + 6) * K), 22 * K, fill=55)
            img.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), sh.filter(ImageFilter.GaussianBlur(10 * K))); d = ImageDraw.Draw(img)
            d.rounded_rectangle((x0 * K, y * K, x1 * K, (y + TH) * K), 22 * K, fill=WHITE)
            d.rounded_rectangle((x0 * K, y * K, x1 * K, (y + 46) * K), 22 * K, fill=NAVY); d.rectangle((x0 * K, (y + 24) * K, x1 * K, (y + 46) * K), fill=NAVY)
            T(x1 - 20, y + 33, g.get("code") or "", True, 24, WHITE, a="rs", mw=80, rtl=False)
            T(x0 + 20, y + 33, r.get("code") or "", True, 24, GOLD, a="ls", mw=80, rtl=False)
            for k in range(-36, 42, 12): d.line(((mx + k) * K, (y + 24) * K, (mx + k + 6) * K, (y + 24) * K), fill=(160, 180, 210), width=2 * K)
            plane(mx - 48, y + 24, 9, math.pi, WHITE)
            T(mx, y + 96, r.get("dest") or "", True, 40, CH, mw=TWD - 30, mn=26)
            dy = y + 118
            for xx in range(int(x0 + 18), int(x1 - 18), 14): d.line((xx * K, dy * K, (xx + 7) * K, dy * K), fill=LINE, width=2 * K)
            for cx in (x0, x1): d.ellipse(((cx - 11) * K, (dy - 11) * K, (cx + 11) * K, (dy + 11) * K), fill=WW)
            T(mx, y + 160, r.get("price") or "", True, 34, GD, mw=TWD - 30, mn=24)
        y += TH + 22
    T(540, 1286, it.get("foot") or "", False, 28, GR, mw=900, mn=20)
    d.text((540 * K, 1326 * K), "awalbawal.com", font=_f(False, 24), fill=GR, anchor="ms")
    out = io.BytesIO(); img.save(out, "JPEG", quality=88, optimize=True, progressive=True)
    return out.getvalue(), over
