#!/usr/bin/env python3
# 🏷️🖼️ ═══ WP-960 — تصميمُ تجميعة ماركات ترينديول (قالب نوفمبر الفاتح · اعتمده صالح 5/11 «اعتمد») ═══
#   المصنعُ نفسُه (ty-cards.yml): tyrun.py يسأل /api/tybrands/card/todo ⇐ هنا يُرسم HTML بكروم (Playwright)
#   بخطّ IBM Plex Sans Arabic من fonts/ ⇐ JPEG ⇐ /api/tybrands/card/upload (ببصمة اليوم وحدها).
#   لا رابطَ ولا كودَ مكتوبٌ هنا: كلُّ ما يُرسم يأتي من الخادم (الكودُ والأسعارُ والصور).
import html, io, os
try:   # 🔢 WP-1355: «لا عدد لما في المنشور» قبل أيِّ رسم — مرّةً لكلِّ المصانع (nocount.py · حارس check-nocount)
    import nocount
except ImportError:
    import sys as _sys_nc, os as _os_nc; _sys_nc.path.insert(0, _os_nc.path.dirname(_os_nc.path.abspath(__file__))); import nocount
nocount.install()

HERE = os.path.dirname(os.path.abspath(__file__))
F400 = "file://" + os.path.join(HERE, "fonts", "plexfull-400.ttf")
F700 = "file://" + os.path.join(HERE, "fonts", "plexfull-700.ttf")
E = lambda s: html.escape(str(s if s is not None else ""))

# 🖼️ ═══ WP-1367 (D-646 · قوله 2026-12-05 «١») — صفحاتٌ 4:5 والصورةُ نصُّ البطاقة ═══
#   قِيس 3–5/12 من الحي: كلُّ تصاميم تجميعة الماركات (6 من 6) صورُها صغيرة — مكانُ الصورة مثبّت 150×215 من عرض 1080
#   وبلا قصّ · والصفحةُ صورةٌ وحدة طولُها 3390–3550 (أطول من 4:5 = 2700 — قراره 5/11 «انتبه المره الثانيه لاتغلط في المقاس»).
#   الآن: كلُّ صفحة 1080×1350 (×2) · حتى ستّ خانات في الصفحة (الكودُ خانة) موزّعةً بالتساوي على الصفحات
#   · الصورةُ نصُّ البطاقة ومقصوصةٌ على المنتج (tyimg — مرجعُ مصانع ترينديول الثلاثة) · وكلُّ صورة تنقاس في الصفحة المرسومة.
PER_PAGE = 6

CSS = """
@font-face{font-family:Plex;src:url('%s');font-weight:400}
@font-face{font-family:Plex;src:url('%s');font-weight:700}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1350px;overflow:hidden}
body{background:#f4f2ee;font-family:Plex,sans-serif;color:#1c1c1c;padding:34px 36px 26px;display:flex;flex-direction:column}
.top{display:flex;justify-content:space-between;align-items:center;flex:none}
.logo{font-size:30px;font-weight:700} .logo b{color:#e3a51c}
.pill{background:#1c1c1c;color:#fff;border-radius:40px;padding:12px 26px;font-size:20px;font-weight:700} .pill span{color:#f2b628}
h1{font-size:70px;font-weight:700;margin:22px 0 4px;line-height:1.15;flex:none;white-space:nowrap} h1 .hl{color:#f27a1a}
.subt{font-size:23px;color:#6b6b6b;margin-bottom:22px;flex:none;white-space:nowrap;overflow:hidden}
.grid{flex:1;min-height:0;display:grid;grid-template-columns:1fr 1fr;grid-auto-rows:1fr;gap:16px}
.card{background:#fff;border:2px solid #ece8e1;border-radius:22px;padding:16px;display:flex;gap:14px;min-height:0;overflow:hidden}
.pic{flex:0 0 50%%;min-width:0;min-height:0;display:flex;align-items:center;justify-content:center}
.pic img{width:100%%;height:100%%;object-fit:contain;border-radius:10px}
.noimg{width:80%%;height:70%%;border-radius:14px;background:#f6f3ee;display:flex;align-items:center;justify-content:center;font-size:54px}
.info{flex:1;display:flex;flex-direction:column;min-width:0;min-height:0}
.nm{font-size:22px;font-weight:700;line-height:1.3;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.sub{font-size:17px;color:#7a7a7a;margin:2px 0 6px;min-height:6px}
.pr{font-size:18px;color:#555;line-height:1.5} .now{font-size:26px;font-weight:700;color:#1c1c1c}
.was{text-decoration:line-through;color:#9a9a9a} .off{background:#d62f2f;color:#fff;border-radius:9px;padding:2px 9px;font-weight:700;font-size:17px;margin-right:4px;white-space:nowrap}
.sz{background:#f4f2ee;border-radius:12px;padding:4px 12px;font-size:15px;color:#555;margin:8px 0;align-self:flex-start;max-width:100%%;line-height:1.5}   /* 🖼️ WP-1367: المقاساتُ تنزل سطرين بدل ما تنقصّ (العمودُ صار نصَّ البطاقة) */
.box{background:#fdf3d6;border-radius:14px;text-align:center;padding:6px 0 4px;margin-top:auto;flex:none}
.bl{font-size:16px;color:#a07c11;font-weight:700} .bv{font-size:32px;font-weight:700;color:#a07c11;line-height:1.1}
.wide{grid-column:1 / -1}
.dark{background:#1c1c1c;border-color:#1c1c1c;color:#fff;align-items:center;justify-content:center}
.cd{text-align:center} .cdrow{display:flex;gap:16px;align-items:center;justify-content:center;margin-bottom:16px}
.key{font-size:28px;font-weight:700} .code{background:#f2b628;color:#1c1c1c;font-size:38px;font-weight:700;letter-spacing:3px;border-radius:14px;padding:6px 22px;direction:ltr}
.cdt{font-size:20px;line-height:1.6;color:#ddd} .cdt b{color:#f2b628}
.foot{display:flex;justify-content:space-between;margin-top:16px;font-size:17px;color:#8a8a8a;flex:none}
""" % (F400, F700)
W, H = 1080, 1350


def cells_of(it, pics=None):
    """خاناتُ التصميم بالترتيب: منتجاته ثمّ الكود (إن وُجد). `pics` ⇒ صورٌ مقصوصة (data URI) بترتيب المنتجات."""
    out = []
    for i, p in enumerate(it.get("items") or []):
        sub = E(p.get("brand") or "")
        sz = ('<div class="sz">📏 %s</div>' % E(p["sizes"])) if p.get("sizes") else ""
        src = (pics[i] if pics and i < len(pics) and pics[i] else "") or p.get("img") or ""
        # 🛡️ WP-990: صورةُ المنتج الحسّاس غيرُ المناسبة تُفرَّغ ⇒ مربّعٌ هادئ بدل صورةٍ مكسورة
        pic = ('<img src="%s" data-p="%s">' % (E(src), E(p.get("title")))) if src else '<div class="noimg">🏷️</div>'
        out.append(
            '<div class="card" data-card><div class="pic">%s</div><div class="info">'
            '<div class="nm">%s</div><div class="sub">%s</div>'
            '<div class="pr"><span class="now">%s</span> <span class="bd">بدل</span> <span class="was">%s</span> '
            '<span class="off" dir="ltr">-%s%%</span></div>%s'
            '<div class="box"><div class="bl">السعر</div><div class="bv">%s</div></div></div></div>'
            % (pic, E(p.get("title")), sub, E(p.get("price")), E(p.get("was")), E(p.get("pct")), sz, E(p.get("price"))))
    if it.get("code"):
        out.append('<div class="card dark"><div class="cd"><div class="cdrow"><span class="key">🔑 الكود</span>'
                   '<span class="code">%s</span></div><div class="cdt">كود الخصم يشتغل من <b>تطبيق ترينديول</b><br>'
                   'ورابط كل منتج في التغريدة</div></div></div>' % E(it["code"]))
    return out


def split(cells, per=PER_PAGE):
    """خاناتٌ ⇒ صفحات بالتساوي (13 ⇒ 5·4·4 لا 6·6·1) — الصورةُ تكبر بدل صفحةٍ فيها خانةٌ يتيمة. نقيّة."""
    n = len(cells)
    if not n: return []
    pages = -(-n // per)
    base, extra = divmod(n, pages)
    out, k = [], 0
    for i in range(pages):
        m = base + (1 if i < extra else 0)
        out.append(cells[k:k + m]); k += m
    return out


def pages_of(it, pics=None):
    """خاناتُ التصميم على صفحاتها — 🧐 المراجع (WP-1367 ⚠️): الكودُ آخرَ **الصفحة الأولى** لا آخرَ التصميم،
    لأنّ تيليجرام وواتساب ياخذون الصفحة الأولى وحدها (قراره 17/10: صورةٌ وحدة) — كانت صورتُهم الوحيدة فيها الكود."""
    cells = cells_of(it, pics)
    pages = split(cells)
    if it.get("code") and len(pages) > 1:
        code = cells[-1]
        flat = cells[:-1]
        first = len(pages[0]) - 1
        flat = flat[:first] + [code] + flat[first:]
        k, out = 0, []
        for p in pages:
            out.append(flat[k:k + len(p)]); k += len(p)
        pages = out
    return pages


def page_html(it, cells):
    if len(cells) % 2:   # فرديّة ⇒ الأخيرة بعرض الصفّ (ما يبقى نصُّ صفٍّ فاضي)
        cells = cells[:-1] + [cells[-1].replace('<div class="card', '<div class="card wide', 1)]
    lead = (E(it.get("lead")) + " ") if it.get("lead") else ""
    return ('<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>%s</style></head><body>'
            '<div class="top"><div class="logo"><b>✓</b> العروض أول بأول</div><div class="pill">ترينديول · <span>تجميعة اليوم</span></div></div>'
            '<h1>%s<span class="hl">%s</span> بخصم يوصل <span dir="ltr">%s%%</span></h1>'
            '<div class="subt">%s</div><div class="grid">%s</div>'
            '<div class="foot"><div>الأسعار والمقاسات من ترينديول %s · تتغير بأي لحظة</div><div dir="ltr">@awalbawal_sa</div></div>'
            '</body></html>') % (CSS, lead, E(it.get("hl")), E(it.get("pct")), E(it.get("sub")), "".join(cells), E(it.get("date")))


def card_html(it):
    """الصفحةُ الأولى (بالروابط الخام) — للمعاينة والاختبارات القديمة."""
    return page_html(it, pages_of(it)[0] if it.get("items") or it.get("code") else [])


def render_tb(it, fetch=None, scale=2):
    """⇒ (صفحات JPEG 2160×2700 · عددُ الصور اللي ما نزلت · مشكلة أو None).
    `fetch` ⇒ تُنزَّل كلُّ صورة وتُقصّ على المنتج (tyimg) · ما نزلت ⇒ رابطُها الخام كما كان.
    المشكلة = ما يمنع الرفع: صفحةٌ أطول من 4:5 · عنوانٌ أعرض · اسمٌ أو سعرٌ طالع برّا بطاقته."""
    from playwright.sync_api import sync_playwright
    from PIL import Image
    import tyimg
    pics = []
    for p in it.get("items") or []:
        u = ""
        if fetch and p.get("img"):
            try: u = tyimg.uri(fetch(p.get("img")))
            except Exception: u = ""
        pics.append(u)
    pages = pages_of(it, pics)
    jpgs, broken, why = [], 0, None
    path = os.path.join(HERE, "_tbcard.html")
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=scale)
        for n, cells in enumerate(pages, 1):
            open(path, "w", encoding="utf-8").write(page_html(it, cells))
            pg.goto("file://" + path, wait_until="networkidle", timeout=60000)
            pg.wait_for_timeout(600)
            pg.evaluate("""() => { const h = document.querySelector('h1'); let f = 70;
              while (h.scrollWidth > h.clientWidth + 2 && f > 44) { f -= 2; h.style.fontSize = f + 'px'; } }""")
            chk = pg.evaluate("""() => ({
              foot: document.querySelector('.foot').getBoundingClientRect().bottom,
              wide: (() => { const h = document.querySelector('h1'); return h.scrollWidth > h.clientWidth + 2; })(),
              broken: [...document.images].filter(i => !i.complete || !i.naturalWidth).length,
              cut: [...document.querySelectorAll('.card .box')].filter(x => x.getBoundingClientRect().bottom > x.closest('.card').getBoundingClientRect().bottom + 1).length })""")
            tyimg.note("🏷️ الماركات ص%d" % n, tyimg.small(pg.evaluate(tyimg.FILL_JS)))
            broken += chk["broken"]
            if not why:
                if chk["foot"] > H: why = "صفحة %d أطول من 1350 (%d)" % (n, chk["foot"])
                elif chk["wide"]: why = "العنوانُ أعرض من الصفحة"
                elif chk["cut"]: why = "صفحة %d: %d سعر طالع برّا بطاقته" % (n, chk["cut"])
            png = pg.screenshot(clip={"x": 0, "y": 0, "width": W, "height": H})
            im = Image.open(io.BytesIO(png)).convert("RGB")
            if im.size != (W * scale, H * scale) and not why: why = "المقاس %dx%d لا %dx%d" % (im.size[0], im.size[1], W * scale, H * scale)
            for q in (86, 80, 72, 64):
                buf = io.BytesIO(); im.save(buf, "JPEG", quality=q, optimize=True)
                if buf.tell() <= 1000000: break
            jpgs.append(buf.getvalue())
        b.close()
    return jpgs, broken, why
