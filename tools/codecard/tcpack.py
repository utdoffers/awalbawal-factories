#!/usr/bin/env python3
# 🧡🖼️ ═══ WP-980 — صورةُ تجميعة حملات ترينديول: أقوى ٤ منتجات في صورةٍ واحدة 4:5 (قالب tp1) ═══
#   قولُه 2026-11-07 «ابني» بعد التصميم التجريبي بأرقام 6/11 (نايكي 116 بدل 525 · نيو بالانس 244 بدل 847 كانت مدفونة).
#   المصنعُ نفسُه (ty-cards.yml): tyrun.py يأخذ `pack` من /api/tycamp/cards/todo ⇐ هنا HTML بكروم ⇐ JPEG 2160×2700
#   ⇐ /api/tycamp/cards/upload (cid=pack · ببصمة اليوم وحدها). المقاسُ ثابت 1080×1350 ×2 (قراره 5/11: مقاسُ إكس 4:5 من أوّل مرّة).
#   كلُّ ما يُرسم يأتي من الخادم (الماركة · المنتج · الأسعار · الكود · كم ماركة باقية). أرقامٌ إنجليزيّة (قراره 16/10).
import base64, html, io, os, re
try:   # 🔢 WP-1355: «لا عدد لما في المنشور» قبل أيِّ رسم — مرّةً لكلِّ المصانع (nocount.py · حارس check-nocount)
    import nocount
except ImportError:
    import sys as _sys_nc, os as _os_nc; _sys_nc.path.insert(0, _os_nc.path.dirname(_os_nc.path.abspath(__file__))); import nocount
nocount.install()

HERE = os.path.dirname(os.path.abspath(__file__))
F400 = "file://" + os.path.join(HERE, "fonts", "plexfull-400.ttf")
F700 = "file://" + os.path.join(HERE, "fonts", "plexfull-700.ttf")
E = lambda s: html.escape(str(s if s is not None else ""))

# 🏷️ WP-1196 (قرارُه 20/11 «١» · Q1915): اسمُ المنتج بلا «#» ولا «@» في أوّل كلماته — نفسُ نمط lib/nametag.js (plainName) حرفًا
_NM_RE = re.compile(r"(^|[\s(\[{«\"'“‘،,؛;:—–\-|/·•▪️➖+*])[#@＃﹟]+(?=[^\W_]|\d)")
def plain_name(s):
    s = str(s if s is not None else "")
    return re.sub(r"\s{2,}", " ", _NM_RE.sub(r"\1", s)).strip() if re.search(r"[#@＃﹟]", s) else s
NM = lambda s: E(plain_name(s))
W, H = 1080, 1350
MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]

CSS = """
@font-face{font-family:Plex;src:url('%s');font-weight:400}
@font-face{font-family:Plex;src:url('%s');font-weight:700}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1350px;overflow:hidden}
body{background:#f3f2ef;font-family:Plex,sans-serif;color:#1c1c1c;padding:38px 40px 26px}
.top{display:flex;justify-content:space-between;align-items:center}
.logo{font-size:30px;font-weight:700} .logo b{color:#f27a1a;margin-left:8px}
.pill{background:#1c1c1c;color:#fff;border-radius:40px;padding:12px 28px;font-weight:700;font-size:24px} .pill b{color:#f27a1a}
h1{font-weight:700;font-size:76px;line-height:1.15;margin-top:20px;white-space:nowrap} h1 em{color:#f27a1a;font-style:normal}
.sub{font-size:25px;color:#666;margin-top:4px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-top:24px}
.card{background:#fff;border-radius:26px;padding:16px 22px 14px;position:relative;border:3px solid #fff;height:454px;display:flex;flex-direction:column}
.card.hl{border-color:#f27a1a}
.off{position:absolute;top:16px;left:16px;background:#e0302e;color:#fff;font-weight:700;font-size:26px;border-radius:30px;padding:4px 16px;direction:ltr}
.tag{position:absolute;top:16px;right:16px;background:#fde3cc;color:#c4560a;font-weight:700;font-size:21px;border-radius:30px;padding:4px 14px}
/* 🖼️ WP-1367 (D-646 · قوله 5/12 «١»): الصورةُ تاخذ كلَّ الطول الفاضي في بطاقتها (كانت 165 من 454 — قِيس 4/12 و5/12: المقلاة والسيارة صغيرة)
   والشارتان فوقها في الزاويتين · وصورتُها مقصوصةٌ على المنتج (tyimg.trim) */
.pic{flex:1 1 0;min-height:0;display:flex;justify-content:center;align-items:center;margin-top:12px}
.pic img{width:100%%;height:100%%;object-fit:contain;border-radius:12px;mix-blend-mode:multiply}
.brand{flex-shrink:0;line-height:1.25;font-weight:700;font-size:28px;margin-top:4px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.name{font-size:19px;line-height:1.4;flex-shrink:0;color:#777;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
/* 🖼️ WP-1367: السعرُ والكودُ صفٌّ واحد (كانا صفّين ⇒ الصورة 162 من 454 = 36%% من البطاقة) — الكودُ مكتوبٌ «الكود X» (لا «كود» وحدها: «59 كود» يقراها حارسُ العدد عددًا فيشيل السعر) (قراره 4/11 «الاكواد مو مكتوب انها كود؟») */
.price{flex-shrink:0;background:#f3f3f1;border-radius:16px;display:flex;align-items:center;gap:10px;padding:3px 14px;margin-top:4px;white-space:nowrap}
.now{font-weight:700;font-size:38px;color:#1f9a3c} .now small{font-size:20px}
.was{font-size:22px;color:#9a9a9a;text-decoration:line-through;font-weight:700}
.code{margin-inline-start:auto;display:flex;align-items:center;font-size:19px;color:#555}
.code b{background:#f27a1a;color:#fff;border-radius:12px;padding:3px 12px;font-size:21px;letter-spacing:.5px}
.code b span{direction:ltr;unicode-bidi:isolate}
.code i{font-style:normal;background:#eaf6ed;color:#1f7a34;border-radius:12px;padding:3px 12px;font-weight:700}
.bar{background:#1c1c1c;color:#fff;border-radius:26px;margin-top:22px;padding:18px 30px;display:flex;justify-content:space-between;align-items:center;font-size:24px;font-weight:700}
.bar b{color:#f27a1a}
.foot{display:flex;justify-content:space-between;color:#8a8a8a;font-size:19px;margin-top:12px}
/* 🖼️ WP-1055: منتجان ⇒ صفٌّ واحد بطاقاته بطول الشبكة كلها (13/11: نصُّ الصورة فاضي تحت) · ثلاثة ⇒ الأقوى بعرض الصفّ */
.n2 .card{height:930px} .n2 .pic{margin-top:56px}   /* 🖼️ WP-1367: الطولُ من flex — بلا سقف 560/440 */
.n2 .brand{font-size:42px;margin-top:22px} .n2 .name{font-size:25px;white-space:normal;max-height:76px}
.n2 .price{padding:10px 18px;margin-top:14px} .n2 .now{font-size:54px} .n2 .was{font-size:30px} .n2 .code b{font-size:26px}
.n3 .card.wide{grid-column:1 / span 2}
""" % (F400, F700)


def num(x):
    x = float(x)
    if x >= 1000: return "{:,.0f}".format(x)
    return ("%.2f" % x).rstrip("0").rstrip(".")


def day_ar(d):
    try:
        y, m, dd = [int(v) for v in str(d).split("-")]
        return "%d %s %d" % (dd, MONTHS[m - 1], y)
    except Exception:
        return str(d)


def img_uri(im):
    """PIL ⇒ data URI مقصوصةً على المنتج — 🖼️ WP-1367: المرجعُ الواحد tyimg (كان قصًّا بلون الزاوية يخلّي الحوافّ والنصّ ⇒ صورٌ صغيرة)."""
    import tyimg
    return tyimg.uri(im)


def pack_html(it, pics):
    items = it.get("items") or []
    best = max(range(len(items)), key=lambda i: items[i].get("off") or 0) if items else -1
    n = len(items)
    if n == 3 and best > 0:   # الأقوى أوّلًا بعرض الصفّ
        order = [best] + [i for i in range(n) if i != best]
        items = [items[i] for i in order]; pics = [pics[i] if i < len(pics) else "" for i in order]; best = 0
    lay = "n2" if n <= 2 else "n3" if n == 3 else "n4"
    cells = []
    for i, p in enumerate(items):
        hl = (" hl" if i == best else "") + (" wide" if lay == "n3" and i == 0 else "")
        tag = '<div class="tag">الأقوى خصم</div>' if i == best else ""
        code = ('<b>الكود <span>%s</span></b>' % E(p.get("code"))) if p.get("code") else '<i>🛒 الخصم في السلة</i>'   # 🖼️ WP-1367: في صفّ السعر
        cells.append('<div class="card%s" data-card>%s<div class="off">-%s%%</div><div class="pic"><img src="%s" data-p="%s"></div>'
                     '<div class="brand">%s</div><div class="name">%s</div>'
                     '<div class="price"><span class="now">%s<small> ريال</small></span><span class="was">%s</span><span class="code">%s</span></div></div>'
                     % (hl, tag, E(p.get("off")), pics[i] if i < len(pics) else "", E(p.get("brand")), E(p.get("brand")), NM(p.get("title")),
                        E(num(p.get("now"))), E(num(p.get("was"))), code))
    more = int(it.get("more") or 0)
    mtxt = "ماركة ثانية" if more == 1 else "ماركات ثانية"   # ✍️ WP-1055 · 🔢 WP-1355: بلا عدد (Q1945) — كان «%d ماركات ثانية»
    bar = ('<span>➕ %s بأكوادها <b>في النص</b> ⬇️</span><span>الروابط في النص</span>' % mtxt) if more else '<span>الروابط والأكواد <b>في النص</b> ⬇️</span><span></span>'
    import re
    hl = re.sub(r"(\d+%)", r'<span dir="ltr">\1</span>', E(it.get("hl")))   # «78%» لا «%78» داخل العربي
    return ('<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>%s</style></head><body class="%s">'
            '<div class="top"><div class="logo"><b>✓</b>العروض أول بأول</div><div class="pill">ترينديول · <b>اليوم بس</b></div></div>'
            '<h1>%s <em>%s</em></h1><div class="sub">%s</div><div class="grid">%s</div>'
            '<div class="bar">%s</div>'
            '<div class="foot"><span>الأسعار من ترينديول %s · تتغير بأي لحظة</span><span dir="ltr">@awalbawal_sa</span></div>'
            '</body></html>') % (CSS, lay, E(it.get("hd") or "ماركات معروفة"), hl, E(it.get("sub")), "".join(cells), bar, E(day_ar(it.get("date"))))


def render_pack(it, fetch, scale=2):
    """⇒ (jpg, مشكلة أو None). المشكلة = ما يمنع الرفع: صورةُ منتجٍ ما نزلت · نصٌّ يطلع برّا · الصفحةُ أطول من 4:5."""
    from playwright.sync_api import sync_playwright
    from PIL import Image
    items = it.get("items") or []
    pics = [img_uri(fetch(p.get("img"))) for p in items]
    if any(not u for u in pics):
        return None, "صورةُ منتجٍ ما نزلت (%d من %d)" % (sum(1 for u in pics if not u), len(pics))
    path = os.path.join(HERE, "_tcpack.html")
    open(path, "w", encoding="utf-8").write(pack_html(it, pics))
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=scale)
        pg.goto("file://" + path, wait_until="networkidle", timeout=60000)
        pg.wait_for_timeout(800)
        # ✂️ العنوانُ يصغر حتى 72% ليدخل سطرًا واحدًا (درسُ WP-973: «1199 على 996 ⇒ انقصّ الرقم») — وإن ما دخل يمسكه الفحص تحت
        pg.evaluate("""() => { const h = document.querySelector('h1'); let f = 76;
          while (h.scrollWidth > h.clientWidth + 2 && f > 55) { f -= 2; h.style.fontSize = f + 'px'; }
          /* ✂️ WP-1226: الماركةُ واسمُ المنتج يصغر خطّهما لين يدخلون كاملين — لا «…» (حتى 70% من حجمهما) */
          for (const e of document.querySelectorAll('.brand,.name')) { const b = parseFloat(getComputedStyle(e).fontSize); let g = b;
            while (e.scrollWidth > e.clientWidth + 2 && g > b * 0.7) { g -= 1; e.style.fontSize = g + 'px'; } } }""")
        chk = pg.evaluate("""() => {
          const foot = document.querySelector('.foot').getBoundingClientRect().bottom;
          const h1 = document.querySelector('h1'); const wide = h1.scrollWidth > h1.clientWidth + 2;
          const cut = [...document.querySelectorAll('.card')].filter(c => { const r = c.getBoundingClientRect(), k = c.querySelector('.code').getBoundingClientRect(); return k.bottom > r.bottom - 4; }).length;
          const broken = [...document.images].filter(i => !i.complete || !i.naturalWidth).length;
          const name = [...document.querySelectorAll('.brand,.name')].filter(e => e.scrollWidth > e.clientWidth + 2).length;   // ✂️ WP-1226
          return {foot, wide, cut, broken, name};
        }""")
        import tyimg
        smalls = tyimg.small(pg.evaluate(tyimg.FILL_JS))   # 🖼️ WP-1367: كلُّ صورة منتج تملأ مكانها
        png = pg.screenshot(clip={"x": 0, "y": 0, "width": W, "height": H})
        b.close()
    why = None
    if chk["foot"] > H: why = "الصفحةُ أطول من 1350 (%d)" % chk["foot"]
    elif chk["wide"]: why = "العنوانُ أعرض من الصفحة"
    elif chk["cut"]: why = "%d بطاقة كودها طالع برّا" % chk["cut"]
    elif chk["broken"]: why = "%d صورة ما انرسمت" % chk["broken"]
    elif chk.get("name"): why = "%d اسم مقصوص بنقاط في سطره" % chk["name"]   # ✂️ WP-1226: لا رفع لاسمٍ بـ«…»
    tyimg.note("🧡 التجميعة", smalls)   # 🖼️ WP-1367: الصورةُ الصغيرة تنكتب وتنبلّغ — ما توقف المنشور (Q2042 «مابي شي يطيح»)
    im = Image.open(io.BytesIO(png)).convert("RGB")
    if im.size != (W * scale, H * scale): why = why or "المقاس %dx%d لا %dx%d" % (im.size[0], im.size[1], W * scale, H * scale)
    for q in (86, 80, 72, 64):
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=q, optimize=True)
        if buf.tell() <= 1000000: break
    return buf.getvalue(), why
