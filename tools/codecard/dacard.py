#!/usr/bin/env python3
# 📱🖼️ ═══ WP-1312 (Q2061) — رسمُ تصميم «تطبيق اليوم» (ثيم «أول بأول» الفاتح · 4:5 · 2160×2700) ═══
# التصميمُ اللي اعتمده صالح 2026-12-01 («صمم الكل بشوف» ثمّ «١ معتمد …» ثمّ «ابني»):
#   الترويسة «أول بأول» · شارةُ «تطبيق اليوم» على حافّة البطاقة · أيقونةُ التطبيق الرسميّة (متجر آبل · أو من موقعه)
#   · اسمُه · وصفُه · فايدتُه · ثمّ شريطُ الكود الفحمي (كودان ⇒ شريطان وكلٌّ بلمن هو · بلا كود ⇒ «الرابط في التغريدة»).
#   بلا أيقونة ⇒ الاسمُ كبيرًا وتحته خطٌّ ذهبيّ (فاحص — «١ معتمد»).
# ⚖️ كلُّ نصٍّ من البند كما جاء من الخادم (نصُّ التغريدة نفسُها) — لا كودَ ولا رابطَ ولا كلمةَ تُكتب هنا.
#    نصٌّ ما يدخل مكانه حتى بعد التصغير ⇐ ما يُرفع (`over`) والمنشورُ ينزل نصًّا.
import io, json, os, re, urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageFilter, features
try:   # 🔢 WP-1355: «لا عدد لما في المنشور» قبل أيِّ رسم — مرّةً لكلِّ المصانع (nocount.py · حارس check-nocount)
    import nocount
except ImportError:
    import sys as _sys_nc, os as _os_nc; _sys_nc.path.insert(0, _os_nc.path.dirname(_os_nc.path.abspath(__file__))); import nocount
nocount.install()
assert features.check("raqm"), "لا raqm ⇒ لن يتشكّل العربي"

HERE = os.path.dirname(os.path.abspath(__file__))
F7, F4, MARK = (os.path.join(HERE, "fonts", "plexfull-700.ttf"), os.path.join(HERE, "fonts", "plexfull-400.ttf"), os.path.join(HERE, "mark.png"))
GOLD, GD, WW, CH, GR, LINE = (212, 175, 55), (138, 109, 30), (251, 249, 244), (26, 26, 26), (107, 107, 107), (234, 227, 211)
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36"
K = 2
W, H = 1080 * K, 1350 * K
TOP, BOT = 215, 1195


def _f(b, s): return ImageFont.truetype(F7 if b else F4, int(s * K), layout_engine=ImageFont.Layout.RAQM)
def _tw(d, t, b, s, rtl=True): return d.textlength(t, font=_f(b, s), direction="rtl" if rtl else "ltr") / K
def _fit(d, t, b, s, mw, rtl=True, mn=18):
    while s > mn and _tw(d, t, b, s, rtl) > mw: s -= 2
    return s


def _iso(t):
    """«1.5%» وسط سطرٍ عربيّ ينقلب «%1.5» — يُعزل بـLRI/PDI (قِيس بالرسم 2026-12-01)."""
    return re.sub(r'(\d+(?:\.\d+)?\s*[%٪])', '⁦\\1⁩', str(t))


def _wrap(d, t, b, s, mw):
    out, cur = [], ""
    for w in str(t).split():
        n = (cur + " " + w).strip()
        if _tw(d, n, b, s) <= mw or not cur: cur = n
        else: out.append(cur); cur = w
    if cur: out.append(cur)
    return out


def _mask(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); return m


def _get(url, timeout=25, n=6_000_000):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r: return r.read(n)


def fetch_icon(icon, say=print):
    """{lookup} ⇐ متجرُ آبل (artworkUrl512 ⇒ 1024) · {url} ⇐ من موقعه · غيرُه/فشل ⇐ None (يُرسم بالاسم والسببُ يُقال)."""
    if not icon: return None
    try:
        url = icon.get("url")
        if icon.get("lookup"):
            res = (json.loads(_get(icon["lookup"]).decode("utf-8")).get("results") or [])
            art = res[0].get("artworkUrl512") if res else None
            if not art: say("   ⚠️ متجرُ آبل ما رجّع أيقونة"); return None
            url = art.replace("512x512bb", "1024x1024bb")
        im = Image.open(io.BytesIO(_get(url)))
        im.load()
        if min(im.size) < 128: say("   ⚠️ الأيقونةُ أصغرُ من 128 — بالاسم"); return None
        return im
    except Exception as e:
        say("   ⚠️ تعذّر تنزيلُ الأيقونة:", repr(e)[:80]); return None


def _flat(im):
    im = im.convert("RGBA"); b = Image.new("RGBA", im.size, (255, 255, 255, 255)); b.alpha_composite(im); return b.convert("RGB")


def render_da(it, icon=None):
    """البند (من /api/dayapp/card/todo) + الأيقونة ⇒ (jpg bytes, over[]) — `over` غيرُ فاضي ⇒ لا رفع."""
    over = []
    img = Image.new("RGB", (W, H), WW)
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle((90 * K, (TOP + 14) * K, 990 * K, (BOT + 14) * K), 40 * K, fill=40)
    img.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), sh.filter(ImageFilter.GaussianBlur(20 * K)))
    d = ImageDraw.Draw(img)

    def T(x, y, t, b, s, c, a="ms", rtl=True, mw=820, mn=18):
        sz = _fit(d, t, b, s, mw, rtl, mn)
        if _tw(d, t, b, sz, rtl) > mw + 1: over.append("نصٌّ أعرضُ من مكانه: " + t[:30])
        d.text((x * K, y * K), t, font=_f(b, sz), fill=c, anchor=a, direction="rtl" if rtl else "ltr")

    def R(box, r, **kw): d.rounded_rectangle(tuple(v * K for v in box), r * K, **kw)

    R((90, TOP, 990, BOT), 40, fill=(255, 255, 255), outline=GOLD, width=4 * K)
    try:
        mk = Image.open(MARK).convert("RGBA").resize((96 * K, 96 * K), Image.LANCZOS); img.paste(mk, (606 * K, 40 * K), mk)
    except Exception: pass
    T(596, 116, "أول بأول", True, 62, CH, a="rs", mw=500)
    R((370, TOP - 34, 710, TOP + 34), 34, fill=CH); T(540, TOP + 13, "تطبيق اليوم", True, 40, GOLD, mw=300)

    lines = it.get("lines") or []
    if not lines: ctop = BOT - 60 - 150 - 60
    elif len(lines) == 1: ctop = BOT - 60 - 170 - 80
    else: ctop = BOT - 60 - len(lines) * 130 - (len(lines) - 1) * 40 - 80

    def blocks_of(with_blurb=True, icon_size=220):
        bl = []
        if icon is not None: bl.append(("icon", None, icon_size + 30))
        ns = 72 if icon is not None else 120
        bl.append(("name", it.get("name") or "", ns * 1.25))
        if icon is None: bl.append(("rule", None, 40))
        if with_blurb and it.get("blurb"):
            for ln in _wrap(d, it["blurb"], False, 36, 780): bl.append(("blurb", ln, 56))
        if it.get("gets"):
            for ln in _wrap(d, _iso(it["gets"]), True, 40, 800): bl.append(("gets", ln, 62))
        if it.get("until"): bl.append(("until", it["until"], 52))
        return bl, ns

    avail = TOP + 60
    blocks, ns = blocks_of()
    if sum(h for _, _, h in blocks) > ctop - avail: blocks, ns = blocks_of(icon_size=170)            # ① أيقونةٌ أصغر
    if sum(h for _, _, h in blocks) > ctop - avail: blocks, ns = blocks_of(False, 170)              # ② بلا الوصف (الفايدةُ أهمّ)
    total = sum(h for _, _, h in blocks)
    if total > ctop - avail: over.append("المحتوى أطولُ من البطاقة")
    IS = next((h - 30 for k, _, h in blocks if k == "icon"), 0)
    y = avail + max(0, (ctop - avail - total) / 2)
    for k, v, h in blocks:
        if k == "icon":
            ic = _flat(icon).resize((IS * K, IS * K), Image.LANCZOS); ix, iy = 540 - IS // 2, int(y)
            s2 = Image.new("L", (W, H), 0); ImageDraw.Draw(s2).rounded_rectangle((ix * K, (iy + 12) * K, (ix + IS) * K, (iy + IS + 12) * K), 48 * K, fill=60)
            img.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), s2.filter(ImageFilter.GaussianBlur(16 * K)))
            img.paste(ic, (ix * K, iy * K), _mask(IS * K, IS * K, int(IS * 0.22) * K)); d = ImageDraw.Draw(img)
        elif k == "name": T(540, y + ns, v, True, ns, CH, mw=780, mn=40)
        elif k == "rule": d.line((420 * K, (y + 15) * K, 660 * K, (y + 15) * K), fill=GOLD, width=3 * K)
        elif k == "blurb": T(540, y + 42, v, False, 36, GR, mw=800, mn=26)
        elif k == "gets": T(540, y + 46, v, True, 40, GD, mw=820, mn=28)
        elif k == "until": T(540, y + 40, v, False, 32, GR, mw=780)
        y += h

    word = it.get("word") or "كود الخصم"
    if not lines:
        by = BOT - 60 - 150; T(540, by - 30, "التسجيل من الرابط", True, 44, GD, mw=500)
        R((170, by, 910, by + 150), 75, fill=CH); T(540, by + 75, "الرابط في التغريدة", True, 56, GOLD, a="mm", mw=660)
    elif len(lines) == 1:
        by = BOT - 60 - 170; T(540, by - 30, word, True, 44, GD, mw=400)
        R((170, by, 910, by + 170), 85, fill=CH); T(540, by + 85, lines[0]["code"], True, 118, GOLD, a="mm", rtl=False, mw=660, mn=60)
    else:
        bh, gap = 130, 40; by = BOT - 60 - len(lines) * bh - (len(lines) - 1) * gap
        T(540, by - 30, word, True, 44, GD, mw=400)
        for ln in lines:
            R((140, by, 940, by + bh), bh // 2, fill=CH)
            if ln.get("label"):
                T(880, by + bh // 2, ln["label"], True, 32, (245, 242, 233), a="rm", mw=260)
                T(400, by + bh // 2, ln["code"], True, 80, GOLD, a="mm", rtl=False, mw=470, mn=44)
            else:
                T(540, by + bh // 2, ln["code"], True, 80, GOLD, a="mm", rtl=False, mw=700, mn=44)
            by += bh + gap
    T(540, 1268, "نختار لك الأفضل… أول بأول", False, 32, GR)
    T(540, 1312, "awalbawal.com", False, 26, GR, rtl=False)
    out = io.BytesIO(); img.save(out, "JPEG", quality=88, optimize=True, progressive=True)
    return out.getvalue(), over
