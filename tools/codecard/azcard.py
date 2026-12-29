#!/usr/bin/env python3
# 🏷️🖼️ ═══ WP-962 (D-259) — تصميمُ تجميعة ماركات أمازون (قالب «ماركات رياضية» الفاتح · اعتمده صالح 5/11 «نعم اعتمد») ═══
#   azrun.py يسأل /api/azbrands/card/todo ⇐ هنا تُرسم كلُّ صفحة HTML بكروم (Playwright) بخطّ IBM Plex Sans Arabic من fonts/
#   ⇐ JPEG بمقاس إكس 4:5 بالضبط (1080×1350 ×2 = 2160×2700 — قراره 5/11 «انتبه المره الثانيه لاتغلط في المقاس»)
#   ⇐ /api/azbrands/card/upload (ببصمة القائمة المحسومة وحدها). لا رابطَ ولا سعرَ مكتوبٌ هنا: كلُّ ما يُرسم من الخادم.
import html, re, io, os
try:   # 🔢 WP-1355: «لا عدد لما في المنشور» قبل أيِّ رسم — مرّةً لكلِّ المصانع (nocount.py · حارس check-nocount)
    import nocount
except ImportError:
    import sys as _sys_nc, os as _os_nc; _sys_nc.path.insert(0, _os_nc.path.dirname(_os_nc.path.abspath(__file__))); import nocount
nocount.install()

HERE = os.path.dirname(os.path.abspath(__file__))
F400 = "file://" + os.path.join(HERE, "fonts", "plexfull-400.ttf")
F700 = "file://" + os.path.join(HERE, "fonts", "plexfull-700.ttf")
W, H = 1080, 1350
E = lambda s: html.escape(str(s if s is not None else ""))

# 🏷️ WP-1196 (قرارُه 20/11 «١» · Q1915): اسمُ المنتج بلا «#» ولا «@» في أوّل كلماته — نفسُ نمط lib/nametag.js (plainName) حرفًا
_NM_RE = re.compile(r"(^|[\s(\[{«\"'“‘،,؛;:—–\-|/·•▪️➖+*])[#@＃﹟]+(?=[^\W_]|\d)")
def plain_name(s):
    s = str(s if s is not None else "")
    return re.sub(r"\s{2,}", " ", _NM_RE.sub(r"\1", s)).strip() if re.search(r"[#@＃﹟]", s) else s
NM = lambda s: E(plain_name(s))

CSS = """
@font-face{font-family:Plex;src:url('%s');font-weight:400}
@font-face{font-family:Plex;src:url('%s');font-weight:700}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:%dpx;height:%dpx;overflow:hidden}
body{background:#f4f2ee;font-family:Plex,sans-serif;color:#1c1c1c;padding:40px 42px 26px;display:flex;flex-direction:column}
.top{display:flex;justify-content:space-between;align-items:center}
.logo{font-size:30px;font-weight:700} .logo b{color:#e0a91a;margin-left:8px}
.pill{background:#1c1c1c;color:#fff;border-radius:40px;padding:12px 28px;font-size:22px;font-weight:700} .pill span{color:#f2b628}
h1{font-size:76px;font-weight:700;margin:20px 0 4px;line-height:1.12;white-space:nowrap} h1 .g{color:#e0a91a} h1 .pg{color:#9a948a;font-size:.53em;margin-right:12px}
h1 .nw{white-space:nowrap}
.subt{font-size:24px;color:#6b6b6b;margin-bottom:24px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.grid{flex:1;display:grid;gap:18px;min-height:0}
.g2{grid-template-columns:1fr 1fr}
.card{background:#fff;border:2px solid #ece8e1;border-radius:24px;padding:20px 22px;display:flex;gap:14px;min-height:0;overflow:hidden}
.pic{width:170px;flex:none;display:flex;align-items:center;justify-content:center;order:2}
.pic img{max-width:170px;max-height:100%%;object-fit:contain}
.info{flex:1;display:flex;flex-direction:column;min-width:0;order:1}
.nm{font-size:25px;font-weight:700;line-height:1.45;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.sub{font-size:19px;color:#7a7a7a;margin:3px 0 8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pr{display:flex;align-items:center;gap:8px;flex-wrap:nowrap;white-space:nowrap}
.now{font-size:34px;font-weight:700} .bd{font-size:20px;color:#555} .was{font-size:22px;text-decoration:line-through;color:#9a9a9a}
.off{background:#d62f2f;color:#fff;border-radius:10px;padding:2px 10px;font-weight:700;font-size:21px}
.sz{background:#f4f2ee;border-radius:12px;padding:4px 12px;font-size:17px;color:#555;margin-top:9px;align-self:flex-start;max-width:100%%;line-height:1.5;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.sz bdi{unicode-bidi:isolate}
.box{background:#fdf3d6;border-radius:16px;text-align:center;padding:6px 0 4px;margin-top:auto}
.bl{font-size:18px;color:#a07c11;font-weight:700} .bv{font-size:36px;font-weight:700;color:#a07c11;line-height:1.15}
.span2{grid-column:1 / -1}
.rows .card{padding:22px 28px} .rows .pic{width:300px} .rows .pic img{max-width:300px} .rows .box{margin-top:auto}
.tip{background:#fdf3d6;border:2px solid #f0dc9c;border-radius:20px;padding:18px 26px;font-size:24px;margin-top:18px}
.foot{display:flex;justify-content:space-between;margin-top:16px;font-size:19px;color:#8a8a8a}
.info>*{flex-shrink:0}
body.t1 .nm{font-size:22px} body.t1 .sub{font-size:17px;margin:2px 0 5px} body.t1 .now{font-size:30px} body.t1 .sz{font-size:15px;margin-top:6px} body.t1 .bv{font-size:30px} body.t1 .bl{font-size:16px} body.t1 .card{padding:16px 20px} body.t1 .was{font-size:20px} body.t1 .off{font-size:19px;padding:2px 8px} body.t1 .bd{font-size:18px} body.t1 .pr{gap:6px}
body.t2 .nm{font-size:20px} body.t2 .sub{font-size:16px;margin:1px 0 4px} body.t2 .now{font-size:27px} body.t2 .was{font-size:18px} body.t2 .off{font-size:17px;padding:1px 7px} body.t2 .bd{font-size:16px} body.t2 .pr{gap:5px} body.t2 .sz{font-size:14px;margin-top:4px;-webkit-line-clamp:1} body.t2 .bv{font-size:26px} body.t2 .bl{font-size:14px} body.t2 .box{padding:3px 0 2px} body.t2 .card{padding:14px 18px} body.t2 .grid{gap:14px}
""" % (F400, F700, W, H)


# 🛒 WP-966: قالبُ «بقالة اليوم» (ag1) — نفسُ الترتيب بألوان البقالة: أخضرُ زيتونيّ بدل الذهبيّ · سلّةٌ بدل الماركة · الحجمُ سطرُه الثاني
CSS_AG = CSS + """
body{background:#f1f5ee}
.logo b{color:#2f8f4e}
.pill{background:#1f5f36} .pill span{color:#b8f0c8}
h1{font-size:70px} h1 .g{color:#2f8f4e}
.card{border-color:#dfe9db}
.sub{color:#3f7a52;font-weight:700}
.off{background:#e0662a}
.box{background:#e3f3e6} .bl,.bv{color:#1f6b3c}
body{--acc:#1f6b3c}
.tip{background:#e3f3e6;border-color:#bfe0c6}
"""


# 🏷️ WP-967: قالبُ «ماركات علي إكسبريس» (ae1) — ترتيبُ ab1 نفسُه بأحمر علي إكسبريس · السطرُ الثاني المواصفة
CSS_AE = CSS + """
body{background:#f7f1ef}
.logo b{color:#e5372b}
.pill{background:#b0201a} .pill span{color:#ffd2cc}
h1 .g{color:#e5372b}
.card{border-color:#eedbd7}
.sub{color:#9a3a32;font-weight:700}
.off{background:#e5372b}
.box{background:#fde6e2} .bl,.bv{color:#b0201a}
body{--acc:#b0201a}
.tip{background:#fde6e2;border-color:#f3c4bd}
"""
# 🍫 WP-1092: قالبُ «حلويات اليوم» (sw1) — شكلُ تغريدته اليدويّة 15/11 («٤ اوكي»): ثلاثةُ أعمدة في صفحةٍ واحدة 4:5 (حتى 11 منتج)
#   + مربّعٌ أسود «خصم يوصل X% · واللوح من Y ريال» يأخذ ما بقي من الصفّ الأخير · نسبةُ الخصم شارةٌ في زاوية البطاقة.
CSS_SW = CSS + """
body{background:#f7f2ec}
.logo b{color:#8a4b22}
.pill{background:#4a2814} .pill span{color:#f6c98e}
h1{font-size:70px} h1 .g{color:#b5541c}
.card{border-color:#eadfd3}
.sub{color:#8a4b22;font-weight:700}
body{--acc:#2f8f4e}
"""
LAYOUT_CSS = {"ag1": CSS_AG, "ae1": CSS_AE, "sw1": CSS_SW}
# يُلحق **بعد** CSS_CELL (فيعلو على قواعد t1/t2 العامّة) — خطوطُ البطاقة الصغيرة بثلاثة أعمدة ودرجاتُ تضييقها
LAYOUT_TAIL = {"sw1": """
.g3{grid-template-columns:1fr 1fr 1fr}
.grid{gap:14px}
.card{padding:10px 12px 10px;border-radius:18px;gap:4px}
body .nm{font-size:20px;line-height:1.42} body .sub{font-size:15px;margin:1px 0 2px}
body .now{font-size:29px} body .cur{font-size:14px} body .was{font-size:16px} body .bd{font-size:14px} body .pr{gap:5px;margin-top:2px}
body .pr .off{display:none}
.ctg{left:10px;right:auto;top:10px;background:#d62f2f;color:#fff;font-size:17px;padding:2px 10px;direction:ltr}
body.t1 .nm{font-size:18px} body.t1 .sub{font-size:14px} body.t1 .now{font-size:26px} body.t1 .was{font-size:15px} body.t1 .bd,body.t1 .cur{font-size:13px}
body.t2 .nm{font-size:17px} body.t2 .sub{font-size:13px} body.t2 .now{font-size:24px} body.t2 .was{font-size:14px} body.t2 .bd,body.t2 .cur{font-size:12px} body.t2 .card{padding:8px 10px}
.card.promo{background:#1c1c1c;border-color:#1c1c1c;color:#fff;justify-content:center;align-items:center;text-align:center;gap:6px;padding:14px}
.promo .pb{font-size:36px;font-weight:700;line-height:1.25} .promo .pb span{color:#f2b628}
.promo .pl{font-size:30px;font-weight:700;line-height:1.3} .promo .pl b{color:#f2b628}
.promo .pt{font-size:17px;color:#bdbdbd;margin-top:4px}
"""}

# 📺 ═══ WP-991 — قالبُ «دليل الشراء» (gd1) ═══
#   بعد قوله 2026-11-08 «الصور معجبتك كذا ؟»: في ae1 كانت صورةُ المنتج بنرَ المتجر (شعار وكود وNEW) مصغّرةً لسدس الكرت،
#   ونصُّ الكرت فاضي، والسعرُ مكتوبٌ مرّتين، والسطرُ الثاني مقصوص («السعر ح...»). هنا: الصورةُ البطل فوق (صورةٌ بلا كتابة يختارها Claude ويقصّ الجهاز — prep_guide_imgs)
#   · الاسم · «👈 لمين» · سعرٌ واحد «من 1,805 ريال» ومقاسُه · «بدل» · المقاساتُ المتوفّرة · ووسمُ الموديل شارةٌ في زاويته.
#   4 موديلات ⇒ 2×2 · 5–6 ⇒ 3×2. المقاسُ 1080×1350 (×2) كما هو.
CSS_GD = CSS + """
body{background:#f7f1ef}
.logo b{color:#e5372b}
.pill{background:#b0201a} .pill span{color:#ffd2cc}
h1 .g{color:#e5372b}
.grid{gap:16px}
.gcard{background:#fff;border:2px solid #eedbd7;border-radius:26px;padding:16px 18px 16px;display:flex;flex-direction:column;min-height:0;overflow:hidden;position:relative}
.gcard .tg{position:absolute;top:12px;right:12px;background:#b0201a;color:#fff;border-radius:30px;padding:5px 14px;font-size:19px;font-weight:700;z-index:2}
.gcard .tg.lo{background:#1f7a45} .gcard .tg.hot{background:#e5372b} .gcard .tg.top{background:#1c1c1c;color:#f2c94c}
.gpic{flex:1;min-height:0;position:relative;margin:34px 0 10px;border-radius:16px;overflow:hidden}
.gpic img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}
.info{display:flex;flex-direction:column;min-width:0;flex:none}
.nm{font-size:26px;font-weight:700;line-height:1.4;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.fr{font-size:20px;color:#b0201a;font-weight:700;line-height:1.5;margin-top:2px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.sub{font-size:17px;color:#8a8a8a;margin-top:1px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;line-height:1.5}
.gpr{display:flex;align-items:baseline;gap:7px;margin-top:8px;white-space:nowrap}
.gpr .fm{font-size:20px;color:#555;font-weight:700} .gpr .now{font-size:40px;font-weight:700;color:#b0201a;line-height:1.1} .gpr .cur{font-size:19px;color:#555}
.gpr2{display:flex;align-items:center;gap:7px;margin-top:4px;white-space:nowrap;min-height:30px}
.gpr2 .szc{background:#fde6e2;color:#9a3a32;border-radius:10px;padding:2px 10px;font-size:17px;font-weight:700}
.gpr2 .bd{font-size:17px;color:#777} .gpr2 .was{font-size:19px;text-decoration:line-through;color:#9a9a9a}
.gpr2 .off{background:#e5372b;color:#fff;border-radius:9px;padding:1px 8px;font-weight:700;font-size:17px}
.sz{background:#f4f2ee;border-radius:12px;padding:3px 12px;font-size:16px;color:#555;margin-top:8px;align-self:flex-start;max-width:100%;line-height:1.5;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.c3 .nm{font-size:22px} .c3 .fr{font-size:17px} .c3 .sub{font-size:15px} .c3 .gpr .now{font-size:33px} .c3 .gpr .fm,.c3 .gpr .cur{font-size:16px}
.c3 .gpr2 .szc,.c3 .gpr2 .off{font-size:14px} .c3 .gpr2 .was{font-size:16px} .c3 .gpr2 .bd{font-size:14px} .c3 .sz{font-size:14px} .c3 .gcard .tg{font-size:16px;padding:4px 11px}
.c3 .gcard{padding:14px 14px} .c3 .gpic{margin:32px 0 8px}
.c2 .gcard.stk{padding-top:10px} .c2 .gcard.stk .gpic{margin:0 0 6px}
body.t1 .nm{-webkit-line-clamp:1} body.t1 .fr{-webkit-line-clamp:1} body.t1 .gpr .now{font-size:34px}
body.t2 .sub{display:none} body.t2 .sz{display:none}
.foot{margin-top:14px}
"""

# 📗 WP-1207 — قالبُ «دليل شراء أمازون» (gd2): gd1 نفسُه حرفًا بألوان أمازون (كحليّ #232f3e وبرتقاليّ #ff9900) بدل أحمر علي إكسبريس.
CSS_GD_AZ = CSS_GD + """
body{background:#f5f6f7}
.logo b{color:#ff9900}
.pill{background:#232f3e} .pill span{color:#ffb84d}
h1 .g{color:#e47911}
.gcard{border-color:#e3e6ea}
.gcard .tg{background:#232f3e} .gcard .tg.hot{background:#e47911}
.fr{color:#b05c00}
.gpr .now{color:#b12704}
.gpr2 .szc{background:#fff1dc;color:#8a4b00}
.gpr2 .off{background:#cc0c39}
"""
GD_CSS = {"gd1": CSS_GD, "gd2": CSS_GD_AZ}
GD_STORE = {"gd1": "علي إكسبريس", "gd2": "أمازون"}


def gcell(p):
    tag = str(p.get("tag") or "")
    cls = "lo" if "الأرخص" in tag else "top" if "الأفخم" in tag else "hot" if "طلب" in tag else ""
    tg = ('<div class="tg %s">%s</div>' % (cls, E(tag))) if tag else ""
    img = ('<img src="%s">' % E(p["img"])) if p.get("img") else ""
    fr = ('<div class="fr">👈 %s</div>' % E(p["for"])) if p.get("for") else ""
    sub = ('<div class="sub">%s</div>' % E(p["sub"])) if p.get("sub") else ""
    fm = '<span class="fm">من</span>' if p.get("from") else ""
    szc = ('<span class="szc">%s</span>' % E(p["size"])) if p.get("size") else ""
    was = ('<span class="bd">بدل</span><span class="was">%s</span><span class="off" dir="ltr">-%s%%</span>' % (E(p.get("was")), E(p.get("pct")))) if p.get("was") not in (None, "") else ""
    # المقاساتُ بترتيبها من اليمين (55 أوّلًا) — بلا عزلٍ يساريّ (كان يقلبها 85 · 75 · 65 · 55)
    sz = ('<div class="sz">📏 المتوفر: %s%s</div>' % (E(p["sizes"]), (" " + E(p["unit"])) if p.get("unit") else "")) if p.get("sizes") else ""
    return ('<div class="card gcard%s">%s<div class="gpic">%s</div><div class="info">'
            '<div class="nm">%s</div>%s%s'
            '<div class="gpr">%s<span class="now">%s</span><span class="cur">ريال</span></div>'
            '<div class="gpr2">%s%s</div>%s</div></div>'
            % (" stk" if p.get("_sticker") else "", tg, img, NM(p.get("name")), fr,   # 🏷️ WP-1720: صورةُ البائع مربّعة بإطارها ⇒ تاخذ ارتفاع الكرت كلَّه (2×2)
               sub, fm, E(p.get("price")), szc, was, sz))


def guide_html(it, pg):
    items = pg.get("items") or []
    k = len(items)
    cols = 2 if k <= 4 else 3
    rows = max(1, (k + cols - 1) // cols)
    grid = '<div class="grid %s" style="grid-template-columns:repeat(%d,1fr);grid-template-rows:repeat(%d,1fr)">%s</div>' % (
        "c3" if cols == 3 else "c2", cols, rows, "".join(gcell(p) for p in items))
    h1 = '<h1>%s <span class="g">%s</span></h1>' % (E(it.get("hl_pre") or "دليل شراء"), E(it.get("hl")))
    return ('<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>%s</style></head><body>'
            '<div class="top"><div class="logo"><b>✓</b>العروض أول بأول</div><div class="pill">%s · <span>%s</span></div></div>'
            '%s<div class="subt">%s</div>%s'
            '<div class="foot"><div>الأسعار%s %s %s · تتغير بأي لحظة</div><div dir="ltr">@awalbawal_sa</div></div>'
            '</body></html>') % (GD_CSS.get(it.get("layout"), CSS_GD), E(it.get("store") or GD_STORE.get(it.get("layout"), "علي إكسبريس")), E(it.get("pill")), h1, E(it.get("sub")), grid,
                                 " والمقاسات" if it.get("sized") else "", E(it.get("foot") or ""), E(it.get("date")))


# 🖼️ WP-991: صورةُ الموديل — يختارها Claude (sonnet) في الخادم لحظةَ الحسم: رقمُ الصورة بلا كتابة + مربّعُ الجهاز (pic).
#   جُرّب قبله «أكثرُها بياضًا» على صور TCL فاختار إنفوجرافيك الضمان (أبيضُ بكتابةٍ حمراء) للأربع ⇒ شيل. بلا اختيار Claude ⇒ الصورةُ الأولى كما كانت.
# 🖼️ WP-1210 (أ) — قوله 21/11/2026 «آ و ب بشكل جذري» بعد بطاقة متجر اليوم كروكس 7م بصورٍ مكسورة:
#   كانت الهويةُ «…Chrome/130 Safari/537.36» (بلا KHTML) ⇒ موقعُ كروكس ردّ 403 (3 من 3 من ماكك) · والهويةُ الكاملةُ ردّت 200 (3 من 3).
#   الآن: هويةُ متصفحٍ كاملة + ترويساتُ صورةٍ كالمتصفح · وإن ردّ الموقعُ 403/429 تُعاد مرّةً بهوية آيفون. وكرومُ الرسم نفسُه بالهوية الكاملة.
IMG_UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36"
IMG_UA_ALT = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
IMG_HEADERS = {"Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8", "Accept-Language": "ar-SA,ar;q=0.9,en;q=0.8"}


def _img_get(url, timeout=12):
    import urllib.request, urllib.error
    last = None
    for ua in (IMG_UA, IMG_UA_ALT):
        req = urllib.request.Request(url, headers={"User-Agent": ua, **IMG_HEADERS})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            last = e
            if e.code not in (403, 429): raise
    raise last


CROP_SPECK = 0.30   # 🖼️ WP-1208: منتجٌ أصغرُ من 30% من صورته طولًا وعرضًا = نقطة ⇒ ما يُقصّ (والحارسُ يمسكه «ما يملأ مكانه»)


def crop_white(im, pad=0.04):
    """يقصّ الحوافَّ البيضاء حول المنتج (مع هامشٍ صغير) — المنتجُ يملأ مكانه. نقيّة."""
    from PIL import ImageChops, Image
    rgb = im.convert("RGB")
    bg = Image.new("RGB", rgb.size, (255, 255, 255))
    diff = ImageChops.difference(rgb, bg).convert("L").point(lambda x: 255 if x > 22 else 0)
    box = diff.getbbox()
    if not box: return rgb
    w, h = rgb.size; px, py = int(w * pad), int(h * pad)
    # 🖼️ WP-1208: كان «أقلّ من 15% من المساحة ⇒ بلا قصّ» فيتخطّى المنتجَ العريضَ النحيف (ويفر ميموريز 45%×22% = 9.7%) ويُرسم صغيرًا في
    #   وسط بياضه — قِيس 21/11 على 41 صورة: اثنتان تخطّاهما وكلتاهما منتجٌ حقيقيّ. الآن يتخطّى «النقطة» وحدها: أصغرُ من CROP_SPECK في الاتجاهين
    #   (قبل الهامش — نفسُ مقياس img_fill).
    if max((box[2] - box[0]) / w, (box[3] - box[1]) / h) < CROP_SPECK: return rgb
    box = (max(0, box[0] - px), max(0, box[1] - py), min(w, box[2] + px), min(h, box[3] + py))
    return rgb.crop(box)


def crop_box(im, box, pad=0.03):
    """يقصّ مربّعَ الجهاز (نسبٌ مئوية من Claude) بهامشٍ صغير — مربّعُه تقريبيّ فالهامشُ يحمي الأطراف. نقيّة."""
    rgb = im.convert("RGB"); w, h = rgb.size
    x0, y0, x1, y1 = [float(v) / 100 for v in box]
    x0, y0, x1, y1 = max(0, x0 - pad), max(0, y0 - pad), min(1, x1 + pad), min(1, y1 + pad)
    if (x1 - x0) < 0.2 or (y1 - y0) < 0.2: return rgb
    return rgb.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))


def img_fill(im):
    """🖼️ WP-1208: كم يملأ المنتجُ صورتَه **بعد القصّ** (أكبرُ اتجاه · 1.0 = كاملة). crop_white يقصّ الحوافَّ ويترك هامشًا مقصودًا
    ⇒ 1.0 · ويتخطّى القصَّ إذا المنتجُ نقطةٌ (أصغرُ من CROP_SPECK طولًا وعرضًا) ⇒ نسبتُه الحقيقيّة. تُحسب على الصورة الأصليّة. نقيّة."""
    from PIL import ImageChops, Image
    rgb = im.convert("RGB"); w, h = rgb.size
    bg = Image.new("RGB", rgb.size, (255, 255, 255))
    box = ImageChops.difference(rgb, bg).convert("L").point(lambda x: 255 if x > 22 else 0).getbbox()
    if not box or not w or not h: return 1.0
    m = max((box[2] - box[0]) / w, (box[3] - box[1]) / h)
    return 1.0 if m >= CROP_SPECK else round(m, 3)   # = شرطُ crop_white: انقصّت ⇒ تملأ صورتَها


def _uri(im):
    import base64
    im = im.convert("RGB"); im.thumbnail((900, 900))
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


# 🧽 ═══ WP-1234 — صورةُ الدليل بلا كتابة: Claude يقول وين الجهاز والقارئُ الآليّ (OCR) يقول وين الكتابة ═══
#   قوله 24/11 «٢» على «تصليح جذري ولا بترقع؟» · قاعدتُه Q1215 «تصميم gd1 بصورة بلا كتابة».
#   قِيس دليلُ المكانس 23/11: كلُّ صور متجر ABIR فيها كتابة والأولى عليها أكوادُ المتجر (GCCSF15 · KSA888 · SAK300) وبنر «صفقات سوبر»،
#   ومربّعُ Claude تقريبيّ (VC205 [24,3,76,85] · K30 [22,19,97,81] دخلت فيهما الأكواد) — وبرومبتٌ أشدّ ما ضبط مربّعاته.
#   وجُرّب «أكثرُ صورةٍ بقي منها بعد الكتابة» فاختار رسومًا بلا الجهاز (مسار WD8 · لقطة WD9 المكبّرة) ⇒ الجهازُ يحدّده Claude والكتابةُ يحدّدها القارئ:
#   القصُّ يبدأ واسعًا حول مربّع الجهاز وينكمش بعيدًا عن كلِّ كتابة (ماركتُه وموديلُه المطبوعان عليه مسموحان) من الجهة اللي **تحفظ الجهاز**،
#   ويُقبل لو بقي من الجهاز DEV_KEEP — وإلّا صورةُ Claude البديلة (alts). ما لقى ⇒ القصُّ القديم واسمُه يُبلَّغ الخادم (dirty ⇒ الجرس).
_OCR = None
DEV_KEEP = 0.90      # أقلُّ ما يبقى من مربّع الجهاز بعد شيل الكتابة — 🖼️ WP-1400: كان 0.80 (قوله 7/12 «٤ بشكل جذري»: «بقي فيها أقل من 90% من الجهاز ما تنقص»)
MASK_LOSS = 0.03     # 🖼️ WP-1400: الكتابةُ حول الجهاز تنطمس بلون الخلفية بدل القصّ — تُقبل لو ما غطّت من الجهاز أكثر من 3%
MASK_BG_MIN = 232    # والخلفيةُ حول الكتابة فاتحة (صورُ المتاجر بيضاء) — على بنرٍ ملوّن ما تنطمس (يبان مربّعٌ أبيض)
GALLERY_MAX = 7      # 🖼️ WP-1400: بعد صور Claude يُجرَّب باقي معرض صفحة المنتج (it.imgs) — صورةٌ ثانية من صفحته
DEV_FLOOR = 0.40     # تحته الجهازُ نفسُه راح ⇒ القصُّ القديم ويُبلَّغ (المراجعُ الثاني: لا صورةَ بجزءٍ صغيرٍ من الجهاز)
OUT_PAD = 0.06       # كم يتّسع القصُّ حول مربّع الجهاز قبل الانكماش (مربّعُ Claude تقريبيّ)


def _ocr():
    global _OCR
    if _OCR is None:
        try:
            from rapidocr_onnxruntime import RapidOCR
            _OCR = RapidOCR(text_score=0.0)   # كلُّ منطقة كتابة تنكشف ولو ما انقرت (قِيس 24/11: العربيُّ يجي بثقة 0.25–0.48 فالافتراضيّ 0.5 أسقط «صفقات سوبر»)
        except Exception as e:  # بلا القارئ ⇒ القصُّ كما كان (ولا يُدّعى «نظيف»)
            print("   🧽 القارئُ الآليّ ما اشتغل:", repr(e)[:80]); _OCR = False
    return _OCR or None


def keep_words(*names):
    """كلماتُ الجهاز المسموحةُ على صورته — الماركة والموديل اللاتينيّة (ABIR · K30 · WD8). نقيّة."""
    out = set()
    for n in names:
        for w in re.findall(r"[A-Za-z0-9][A-Za-z0-9\-]{2,}", str(n or "")):
            out.add(re.sub(r"[^A-Za-z0-9]", "", w).upper())
    return {w for w in out if len(w) >= 3}


def text_boxes(im, keep=()):
    """مناطقُ الكتابة في الصورة (بكسل) — بلا ماركة الجهاز وموديله. None ⇒ القارئُ ما اشتغل."""
    eng = _ocr()
    if not eng: return None
    import numpy as np
    res, _ = eng(np.array(im.convert("RGB")), use_cls=False)
    out = []
    for b, t, _s in (res or []):
        tt = re.sub(r"[^A-Za-z0-9]", "", str(t or "")).upper()
        if tt and len(tt) >= 3 and any(tt == k or (len(tt) >= 4 and (tt in k or k in tt)) for k in keep): continue
        xs = [p[0] for p in b]; ys = [p[1] for p in b]
        out.append((min(xs), min(ys), max(xs), max(ys)))
    return out


def _ov(a, b):
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * max(0.0, min(a[3], b[3]) - max(a[1], b[1]))


def shrink_keep(S, D, T, W, H, pad=0.025):
    """ينكمش S بعيدًا عن كلِّ منطقة كتابة في T — كلَّ مرّة من الجهة اللي **تحفظ أكثر من مربّع الجهاز D** (ثمّ الأوسع).
    ⇒ (المربّع, كم بقي من الجهاز 0–1) أو (None, 0). نقيّة."""
    x0, y0, x1, y1 = S
    DA = max(1.0, (D[2] - D[0]) * (D[3] - D[1])); m = pad * max(W, H)
    for _ in range(60):
        hit = [t for t in T if t[2] > x0 and t[0] < x1 and t[3] > y0 and t[1] < y1]
        if not hit: break
        t = max(hit, key=lambda t: _ov(t, D))   # الكتابةُ اللي على الجهاز أوّلًا (أصعبُها)
        opts = [(max(x0, t[2] + m), y0, x1, y1), (x0, y0, min(x1, t[0] - m), y1), (x0, max(y0, t[3] + m), x1, y1), (x0, y0, x1, min(y1, t[1] - m))]
        opts = [o for o in opts if o[2] - o[0] > 0.1 * W and o[3] - o[1] > 0.1 * H]
        if not opts: return None, 0.0
        x0, y0, x1, y1 = max(opts, key=lambda o: (_ov(o, D), (o[2] - o[0]) * (o[3] - o[1])))
    else:
        return None, 0.0
    R = (x0, y0, x1, y1)
    if any(t[2] > x0 and t[0] < x1 and t[3] > y0 and t[1] < y1 for t in T): return None, 0.0
    return R, _ov(R, D) / DA


def clean_crop(im, box, keep=()):
    """(صورةٌ مقصوصةٌ بلا كتابة أو None, السبب, كم بقي من الجهاز). القارئُ ما اشتغل ⇒ (None, "بلا قارئ", 0)."""
    rgb = im.convert("RGB"); w, h = rgb.size
    T = text_boxes(rgb, keep)
    if T is None: return None, "بلا قارئ", 0.0
    if box:
        D = tuple(float(v) / 100 * (w if i % 2 == 0 else h) for i, v in enumerate(box))
    else:
        from PIL import ImageChops, Image
        bb = ImageChops.difference(rgb, Image.new("RGB", rgb.size, (255, 255, 255))).convert("L").point(lambda x: 255 if x > 22 else 0).getbbox()
        D = tuple(float(v) for v in (bb or (0, 0, w, h)))
    px, py = OUT_PAD * w, OUT_PAD * h
    S = (max(0.0, D[0] - px), max(0.0, D[1] - py), min(float(w), D[2] + px), min(float(h), D[3] + py))
    R, kept = shrink_keep(S, D, T, w, h)
    if not R: return None, "الكتابة محاوطة الجهاز", 0.0
    return rgb.crop(tuple(int(round(v)) for v in R)), None, kept


def mask_crop(im, box, keep=()):
    """🖼️ WP-1400: بدل القصّ — الجهازُ كاملًا بحاشيته والكتابةُ اللي حوله تنطمس بلون خلفيتها.
    ⇒ (صورة, كم بقي من الجهاز) أو (None, السبب). نقيّة على القارئ (text_boxes)."""
    from PIL import ImageDraw, ImageStat
    rgb = im.convert("RGB"); w, h = rgb.size
    T = text_boxes(rgb, keep)
    if T is None: return None, "بلا قارئ"
    if box: D = tuple(float(v) / 100 * (w if i % 2 == 0 else h) for i, v in enumerate(box))
    else:
        from PIL import ImageChops, Image
        bb = ImageChops.difference(rgb, Image.new("RGB", rgb.size, (255, 255, 255))).convert("L").point(lambda x: 255 if x > 22 else 0).getbbox()
        D = tuple(float(v) for v in (bb or (0, 0, w, h)))
    DA = max(1.0, (D[2] - D[0]) * (D[3] - D[1]))
    px, py = OUT_PAD * w, OUT_PAD * h
    S = (max(0.0, D[0] - px), max(0.0, D[1] - py), min(float(w), D[2] + px), min(float(h), D[3] + py))
    hit = [t for t in T if t[2] > S[0] and t[0] < S[2] and t[3] > S[1] and t[1] < S[3]]
    loss = sum(_ov(t, D) for t in hit) / DA
    if loss > MASK_LOSS: return None, "الكتابة على الجهاز نفسه (%d%%)" % round(loss * 100)
    out = rgb.copy(); dr = ImageDraw.Draw(out); m = 3
    for t in hit:
        x0, y0, x1, y1 = (max(0, int(t[0]) - m), max(0, int(t[1]) - m), min(w, int(t[2]) + m), min(h, int(t[3]) + m))
        ring = [rgb.crop(r) for r in ((x0, max(0, y0 - 6), x1, y0), (x0, y1, x1, min(h, y1 + 6))) if r[2] > r[0] and r[3] > r[1]]
        if not ring: return None, "ما لقيت خلفية حول الكتابة"
        col = tuple(int(sum(c) / len(c)) for c in zip(*[ImageStat.Stat(r).mean for r in ring]))
        if min(col) < MASK_BG_MIN: return None, "الكتابة على خلفية ملوّنة"
        dr.rectangle((x0, y0, x1, y1), fill=col)
    return out.crop(tuple(int(round(v)) for v in S)), 1.0 - loss


# 🏷️ ═══ WP-1720 (قوله 2026-12-22 «ابنيه كذا») — ما فيه صورةٌ نظيفة ⇒ الصورةُ كاملةً بملصق البائع، بلا قصّ ═══
#   قِيس 22/12: دليلُ الشاشات طاح بـ3 والحدّ 4 — متجرُ TCL يلصق المواصفات فوق الشاشة نفسِها فبقي بعد القصّ 79% (P8L) و66% (C6K Pro).
#   أصلُ الـ90% (Q2183) جهازٌ مقصوص (70mai بقي منه 41%) — والصورةُ الكاملة ما ينقص منها شي. فالمعيارُ باقٍ على المقصوصة وحدها.
#   وما تنزل بملصقها إذا عليها سعرٌ أو خصمٌ أو كود: Claude يقول (promo) لأنّه يقرأ العربيّ، والقارئُ الآليّ يتأكّد. ما قال أو ما قرأ ⇒ ما تنزل.
PROMO_RE = re.compile(r"(?:(?<![A-Z])(?:SAR|USD|AED|SR|EUR)\s*\.?\s*\d|\bRS\.\s?\d|\d\s*(?:SAR|USD|AED|SR|RS|EUR)\b|[$€£﷼]|(?<![\u0600-\u06FF])ر\.?\s?س(?![\u0600-\u06FF])|ريال|خصم|تخفيض|كود|كوبون|سعر"
                      r"|\b(?:SALE|DISCOUNT|COUPON|PROMO|VOUCHER|CASHBACK|PRICE)\b|\bSAVE\s*(?:UP|\d|[$€£])|[\d%]\s*OFF\b|\bCODE\s*[:：]|(?<!QR )\bCODE\s+[A-Z]*\d|(?:^|[^\d%\s])\s*[-−–]\s?\d{1,2}\s?%)", re.I)
PROMO_PCT = re.compile(r"^\W*\d{1,2}\s?%\W*$")              # «50%» لحالها على الصورة = خصم («100% BT.2020» مواصفة)
PROMO_CODE = re.compile(r"^[A-Z]{3,}\d{2,}(?!W$)[A-Z]?$")     # GCCSF15 · KSA888 (شكلُ أكواد المتجر)
SPEC_CODE = re.compile(r"^(?:HDR|HDMI|USB|WIFI|LPDDR|DDR|DCI|PCIE|NVME|IPX|GEN|CPU|GPU|RTX|SSD|ANC|IMX|STARVIS|ONKYO|LED|QLED|RGB|DTS|GAN|PPS|MAX|PRO|IPS|RMS|VRR|BT)\d")


def read_texts(im):
    """نصوصُ الصورة كما قرأها القارئ. None ⇒ ما اشتغل."""
    eng = _ocr()
    if not eng: return None
    import numpy as np
    res, _ = eng(np.array(im.convert("RGB")), use_cls=False)
    return [str(t or "") for _b, t, _s in (res or [])]


def promo_text(texts, keep=()):
    """أوّلُ نصٍّ فيه سعر أو خصم أو كود — أو None. نقيّة."""
    for t in texts or []:
        s = str(t).strip()
        if PROMO_RE.search(s) or PROMO_PCT.match(s): return s[:40]
        for w in re.findall(r"[A-Za-z0-9]+", s):
            if w.upper() in keep: continue
            if PROMO_CODE.match(w) and not SPEC_CODE.match(w): return w[:40]
    return None


def sticker_from(pic, keep, nm, get=_img_get, say=print):
    """🏷️ صورُ Claude بالترتيب ⇒ (أوّلُ وحدة كاملةً بملصقها وما عليها سعر/خصم/كود, None) أو (None, السبب)."""
    from PIL import Image
    why = "بلا صور من اختيار Claude"
    for a in [pic] + list(pic.get("alts") or []):
        if not a.get("u"): continue
        if a.get("promo") != 0:
            why = "عليها سعر أو خصم أو كود" if a.get("promo") else "ما انعرف هل عليها سعر أو كود"; say("   🏷️", nm, "·", why); continue
        try:
            im = Image.open(io.BytesIO(get(a["u"]))); im.load()
        except Exception as e:
            why = "ما نزلت"; say("   🏷️", nm, "· صورة ما نزلت:", repr(e)[:60]); continue
        tx = read_texts(im)
        if tx is None: return None, "القارئ ما اشتغل"
        bad = promo_text(tx, keep)
        if bad: why = "عليها سعر أو خصم أو كود"; say("   🏷️", nm, "·", why, "·", bad); continue
        return crop_white(im), None
    return None, why


def clean_from(cands, keep, nm, get=_img_get, say=print):
    """🖼️✂️ WP-1494: القلبُ المشترك بين الدليل (prep_guide_imgs) وتجميعة ماركات علي إكسبريس (prep_ae_imgs) — نُقل من الدليل حرفًا.
    `cands` [(رابط, مربّعُ الجهاز ٪ أو None)] بالترتيب ⇐ القارئُ يشيل الكتابة قصًّا ثمّ طمسًا محافظًا على الجهاز ⇐ يقف عند أوّل وحدة بقي منها DEV_KEEP.
    ⇒ (best=(صورة, كم بقي, رقمها) أو None, first=أوّلُ صورةٍ نزلت مقصوصةً كما كانت أو None, noocr)."""
    from PIL import Image
    first = None; best = None; noocr = False
    for k, (u, bx) in enumerate(cands):
        try:
            im = Image.open(io.BytesIO(get(u))); im.load()
        except Exception as e:
            say("   🖼️", nm, "⇐ صورة ما نزلت:", repr(e)[:60]); continue
        if first is None: first = crop_box(im, bx) if bx else crop_white(im)
        c, why, kept = clean_crop(im, bx, keep)
        if why == "بلا قارئ": noocr = True; break
        say("   🔎", nm, "· صورة", k, "·", ("بقي من الجهاز %d%%" % round(kept * 100)) if c is not None else why)
        if c is not None and (best is None or kept > best[1]): best = (c, kept, k)
        if best and best[1] >= DEV_KEEP: break
        # 🖼️ WP-1400: القصُّ ياكل من الجهاز ⇒ الجهازُ كاملًا والكتابةُ حوله تنطمس بلون الخلفية
        mc, mk = mask_crop(im, bx, keep)
        say("   🩹", nm, "· صورة", k, "· طمس الكتابة:", ("بقي من الجهاز %d%%" % round(mk * 100)) if mc is not None else mk)
        if mc is not None and (best is None or mk > best[1]): best = (mc, mk, k)
        if best and best[1] >= DEV_KEEP: break
    return best, first, noocr


# 🖼️🗂️ WP-1950 (قوله 2026-12-29 «ابنها»): المتجرُ يلصق سعرًا وكودًا على صورته قبل التخفيض ⇒ آخرُ صورةٍ قبلناها له محفوظةٌ عند الخادم (p["mem"])
#   وكلُّ صورةٍ جديدة تنقبل تنرفع له (p["_acc"] نوعُها — lib/aepics.js).
def from_mem(p, nm, get=_img_get, say=print):
    """ما لقينا في صور المتجر ما ينفع ⇒ المحفوظة. ⇒ True لو انحطّت."""
    from PIL import Image
    if not p.get("mem"): return False
    try:
        im = Image.open(io.BytesIO(get(p["mem"]))); im.load()
    except Exception as e:
        say("   🗂️", nm, "⇐ المحفوظةُ ما نزلت:", repr(e)[:60]); return False
    p["img"] = _uri(im); p["_mem"] = 1
    say("   🗂️", nm, "⇐ صورتُه المحفوظة"); return True


def acc_pics(items):
    """الصورُ الجديدة المقبولة ⇒ [{pid, kind, jpg}] للخادم. نقيّة."""
    return [{"pid": str(p["pid"]), "kind": p["_acc"], "jpg": p["img"].split(",", 1)[1]} for p in items or []
            if p.get("pid") and p.get("_acc") and str(p.get("img")).startswith("data:image/jpeg")]


def prep_guide_imgs(it, get=_img_get, say=print):
    """لكلِّ موديل: صورُ Claude بالترتيب (pic ثمّ pic.alts) ⇐ القارئُ يشيل الكتابة محافظًا على الجهاز ⇐ أوّلُ وحدة بقي منها DEV_KEEP.
    ما لقى ⇒ الأحسنُ لو بقي منه النصّ · وإلّا القصُّ القديم واسمُه في it["_dirty"] (يُبلَّغ الخادم مع الرفع). يرجع القائمة.
    موديلٌ بلا اختيار Claude (دليلُ أمازون) ⇒ كما كان حرفًا."""
    from PIL import Image
    dirty = []; dirty_at = []   # 🖼️ WP-1400: وترتيبُ الموديل في القائمة (الخادمُ يشيله ويعيد التصميم — لا ينزل بصورةٍ ناقصة)
    idx = -1
    for pg in it.get("pages") or []:
        for p in pg.get("items") or []:
            idx += 1
            nm = str(p.get("name") or "")[:30]
            pic = p.get("pic") or {}
            cands = ([(pic["u"], pic.get("box"))] if pic.get("u") else []) + [(a.get("u"), a.get("box")) for a in (pic.get("alts") or []) if a.get("u")]
            if not cands:
                say("   🖼️", nm, "⇐ الصورة الأولى (بلا اختيار Claude)"); continue
            # 🖼️ WP-1400: بعد صور Claude ⇐ باقي معرض صفحة المنتج (مربّعُ الجهاز من حوافّ الصورة البيضاء)
            seen_u = {u for u, _b in cands}
            cands += [(u, None) for u in (p.get("imgs") or [])[:GALLERY_MAX] if u and u not in seen_u]
            keep = keep_words(p.get("name"), p.get("brand"))
            best, first, noocr = clean_from(cands, keep, nm, get=get, say=say)
            if best and best[1] >= DEV_KEEP:
                p["img"] = _uri(best[0]); p["_kept"] = best[1]; p["_acc"] = "clean"   # 🖼️ WP-1410: نسبةُ الجهاز للفحص البدري
                say("   🧽", nm, "⇐ صورة", best[2], "بلا كتابة · بقي من الجهاز %d%%" % round(best[1] * 100))
                continue
            # 🏷️ WP-1720: ما فيه نظيفة ⇒ الصورةُ كاملةً بملصقها (بلا سعر ولا خصم ولا كود)
            swhy = None
            if not noocr:
                sim, swhy = sticker_from(pic, keep, nm, get=get, say=say)
                if sim is not None:
                    p["img"] = _uri(sim); p["_kept"] = 1.0; p["_sticker"] = 1; p["_acc"] = "sticker"
                    say("   🏷️", nm, "⇐ الصورةُ كاملةً بملصق البائع (ما فيه نظيفة)"); continue
                p["_swhy"] = swhy
            if from_mem(p, nm, get=get, say=say): continue
            # 🖼️ WP-1400: ما فيه صورةٌ كاملة بلا كتابة ⇒ يُبلَّغ بترتيبه والخادمُ يشيل الموديل (الدليلُ ما ينزل بصورةٍ ناقصة)
            if best and best[1] >= DEV_FLOOR and not noocr:
                p["img"] = _uri(best[0]); p["_kept"] = best[1]; dirty.append("%s (بقي %d%% من الجهاز)" % (nm, round(best[1] * 100))); dirty_at.append(idx)
                say("   ⚠️", nm, "⇐ أحسنُ صورة بقي منها %d%% من الجهاز — تحت %d%% والخادمُ يشيله" % (round(best[1] * 100), round(DEV_KEEP * 100)))
                continue
            if first is not None: p["img"] = _uri(first)
            if noocr:   # المراجعُ الثاني: القارئُ ما تركّب ⇒ ما ينزل بصمت — يُبلَّغ
                dirty.append("%s (بلا فحص كتابة — القارئ ما اشتغل)" % nm); say("   ⚠️", nm, "⇐ القصُّ القديم بلا فحص كتابة (القارئ ما اشتغل) — والخادمُ يدري"); continue
            if first is not None:
                dirty.append(nm); dirty_at.append(idx); say("   ⚠️", nm, "⇐ ما لقيت قصًّا بلا كتابة يحفظ الجهاز — والخادمُ يشيله")
    it["_dirty"] = dirty
    it["_dirty_at"] = dirty_at
    return dirty


def check_guide_pics(items, get=_img_get, say=print):
    """🖼️🛟 WP-1410 (قوله 2026-12-08 «١ ابنه جذري»): فحصُ صور مرشّحي دليل علي إكسبريس **بدري** — قبل الحسم بساعات، بلا رسم.
    قِيس 7/12: الشواحن انحسمت بـ4 والحدّ 4 وثلاث صور بقي منها 77/81/73% ⇒ عرفنا بعد التصميم 23:01 والدليلُ ما نزل.
    نفسُ القارئ ونفسُ المعيار (DEV_KEEP) ونفسُ الترتيب (صور Claude ثمّ معرض الصفحة) اللي يمشي عليه التصميم — فالحكمُ البدري = حكمُ التصميم.
    ⇒ [{pid, ok, kept, why}] — ok=None لما القارئ ما اشتغل أو ما نزلت ولا صورة (الخادمُ ما يشيل موديلًا بلا فحص)."""
    work = [dict(x) for x in (items or [])]
    it = {"pages": [{"items": work}]}
    prep_guide_imgs(it, get=get, say=say)
    dirty_at = set(it.get("_dirty_at") or [])
    noocr = any("القارئ ما اشتغل" in str(d) for d in (it.get("_dirty") or []))
    out = []
    for i, p in enumerate(work):
        kept = p.get("_kept")
        if p.get("_mem"): out.append({"pid": str(p.get("pid")), "ok": True, "kept": None, "mem": 1, "why": "صورته المحفوظة"}); continue
        if noocr: out.append({"pid": str(p.get("pid")), "ok": None, "kept": None, "why": "القارئ ما اشتغل"}); continue
        if i in dirty_at:
            out.append({"pid": str(p.get("pid")), "ok": False, "kept": round(kept, 3) if kept is not None else None,
                        "why": (("بقي %d%% من الجهاز" % round(kept * 100)) if kept is not None else "ما لقيت قصًّا بلا كتابة يحفظ الجهاز") + ((" · بملصقها: " + p["_swhy"]) if p.get("_swhy") else "")}); continue
        if p.get("_sticker"): out.append({"pid": str(p.get("pid")), "ok": True, "kept": 1.0, "sticker": 1, "why": None}); continue
        if kept is not None: out.append({"pid": str(p.get("pid")), "ok": True, "kept": round(kept, 3), "why": None}); continue
        out.append({"pid": str(p.get("pid")), "ok": None, "kept": None, "why": "بلا صور للفحص"})
    acc = {a["pid"]: a for a in acc_pics(work)}
    return [{**r, **acc.get(r["pid"], {})} if r["ok"] else r for r in out]



def prep_card_imgs(it, get=_img_get, say=print):
    """🖼️ WP-1004: صورُ التجميعات (ab1 · ag1 · ae1) — الحوافُّ البيضاء تُقصّ فيملأ المنتجُ مكانه (صورُ أمازون 500×500 والجزمةُ في ثلثها).
    تعذّر التحميلُ أو القصّ ⇒ الرابطُ كما هو (كروم يحمّله كما كان) والسببُ في السجلّ. نفسُ الرابط ⇒ تحميلٌ واحد."""
    from PIL import Image
    seen = {}
    for pg in it.get("pages") or []:
        for p in pg.get("items") or []:
            u = p.get("img") or ""
            if not u.startswith("http"): continue
            if u not in seen:
                try:
                    im = Image.open(io.BytesIO(get(u))); im.load()
                    cw = crop_white(im)
                    seen[u] = (_uri(cw), img_fill(im))   # 🖼️ WP-1208: ومعها كم يملأ المنتجُ صورتَه بعد القصّ
                except Exception as e:
                    seen[u] = (u, None); say("   🖼️", str(p.get("name"))[:30], "⇐ ما انقصّت (الرابط كما هو):", repr(e)[:60])
            p["img"], pf = seen[u]
            if pf is not None: p["pf"] = pf


def cell(p, span=False):
    # 🖼️ WP-1004 (قوله 9/11 «اعتمد ونفذ بشكل جذري» بعد «ليش صور المنتجات صغار»): كانت الصورةُ عمودًا جانبيًّا عرضُه 170 من ~490
    #   (الجزمة 170×85 في بطاقةٍ طولُها ~450) والسعرُ مكتوبٌ مرّتين (جنب الاسم + مربّع «السعر» الأصفر).
    #   الآن: الصورةُ تملأ ما بقي من البطاقة (فوق أو جنب — يختار LAYOUT_PICK_JS الأكبرَ للمنتج) · حوافُّها البيضاء مقصوصة (prep_card_imgs)
    #   · والسعرُ مرّةً واحدة «114.85 ريال بدل 335 -66%». المقاساتُ بكسورها (43⅓) معزولةٌ يسارًا بترتيبها كما كانت.
    sz = ('<div class="sz">📏 <span dir="ltr">%s</span></div>' % " · ".join('<bdi dir="ltr">%s</bdi>' % E(x) for x in str(p["sizes"]).split(" · "))) if p.get("sizes") else ""
    img = ('<img src="%s">' % E(p["img"])) if p.get("img") else ""
    was = ('<span class="bd">بدل</span><span class="was">%s</span><span class="off" dir="ltr">-%s%%</span>' % (E(p.get("was")), E(p.get("pct")))) if p.get("was") not in (None, "") else ""
    tag = ('<div class="ctg">%s</div>' % E(p["tag"])) if p.get("tag") else ""
    pf = (' data-pf="%.3f"' % float(p["pf"])) if p.get("pf") is not None else ""   # 🖼️ WP-1208: امتلاءُ المنتج داخل صورته
    if p.get("offer") is not None:
        # 🖼️ WP-1315: بطاقةُ قسمٍ في متجر العروض — نفسُ البطاقة، والعرضُ مكانَ السعر · بلا صورة (بنرٌ انشال) ⇒ رمزٌ مرسوم
        pic = ('<div class="pic">%s</div>' % img) if img else '<div class="ic">%s</div>' % so_icon(p.get("name"), 96)   # 🖼️ WP-1569: أيقونةٌ تعبّر لا هديّةٌ لكلّ شي
        return ('<div class="card%s"%s>%s%s<div class="info"><div class="nm">%s</div><div class="pr po"><span class="ofr">%s</span></div></div></div>'
                % (" span2" if span else "", pf, tag, pic, NM(p.get("name")), E(p.get("offer"))))
    # 📏 WP-1560 (قوله 16/12 «ابنِ الجذري» بعد «ليش صورتين فقط؟» على نكست — 4 من 6 انشالت لأنّ سعرها «يبدأ من»):
    #   سعرُ أرخص مقاس ينرسم وفوقه «يبدأ من» — فما يبان سعرَ القطعة، والمنتجُ ما ينشال من التصميم
    fm = '<div class="frm">يبدأ من</div>' if p.get("from") else ""
    return ('<div class="card%s"%s>%s<div class="pic">%s</div><div class="info">'
            '<div class="nm">%s</div><div class="sub">%s</div>%s'
            '<div class="pr"><span class="now">%s</span><span class="cur">ريال</span>%s</div>%s</div></div>'
            % (" span2" if span else "", pf, tag, img, NM(p.get("name")), E(p.get("sub")), fm, E(p.get("price")), was, sz))


# 🖼️ WP-1004: قالبُ البطاقة — الصورةُ هي البطل. يُلحق بعد قالب الطبقة (ab1 · ag1 · ae1) فيعلو عليه، ولونُ السعر من --acc لكلِّ طبقة.
CSS_CELL = """
:root{--acc:#a07c11}
.card{flex-direction:column;gap:8px;padding:14px 18px;position:relative}
.card .pic{order:0;width:auto;flex:1 1 auto;min-height:0;position:relative}
.card .pic img{position:absolute;inset:0;width:100%;height:100%;max-width:none;max-height:none;object-fit:contain}
.card .info{order:1;flex:none}
body.ph .card,.rows .card,.card.span2{flex-direction:row;gap:18px}
body.ph .card .pic,.rows .card .pic,.card.span2 .pic{order:2;flex:0 0 44%;width:auto}
body.ph .card .info,.rows .card .info,.card.span2 .info{flex:1;justify-content:center}
.pr{align-items:baseline;margin-top:4px}
.now{color:var(--acc);font-size:36px;line-height:1.15} .cur{font-size:19px;color:#666;font-weight:700}
.pr .bd{margin-inline-start:6px}
.info .frm{font-size:18px;font-weight:700;color:#666;margin-top:4px;line-height:1}
.info .frm+.pr{margin-top:0}
body.t2 .info .frm{font-size:15px}
.box{display:none}
.ctg{position:absolute;top:12px;right:12px;background:#1c1c1c;color:#f2c94c;border-radius:30px;padding:4px 14px;font-size:18px;font-weight:700;z-index:2}
body.t1 .now{font-size:31px} body.t1 .cur{font-size:17px} body.t1 .card{gap:6px}
body.t2 .now{font-size:27px} body.t2 .cur{font-size:15px} body.t2 .card{gap:4px;padding:12px 16px}
"""


def page_html(it, pg):
    items = pg.get("items") or []
    k = len(items)
    if it.get("layout") == "sw1":
        # 🍫 WP-1092: ثلاثةُ أعمدة + المربّعُ يأخذ ما بقي من الصفّ الأخير (11 ⇒ خانة · 10 ⇒ خانتين · 9 ⇒ صفٌّ كامل)
        pr = it.get("promo") or {}
        span = 3 - (k % 3)
        promo = ('<div class="card promo" style="grid-column:span %d"><div class="pb">خصم يوصل <span dir="ltr">%s%%</span></div>%s<div class="pt">%s</div></div>'
                 % (span, E(pr.get("pct") or it.get("pct")), ('<div class="pl">%s</div>' % E(pr.get("line"))) if pr.get("line") else "", E(pr.get("tip") or "🔗 الروابط في التغريدة")))
        rows = (k + span) // 3
        grid = '<div class="grid g3" style="grid-template-rows:repeat(%d,1fr)">%s%s</div>' % (max(rows, 1), "".join(cell(p) for p in items), promo)
    elif k <= 3 and pg.get("of", 1) > 1:
        grid = '<div class="grid rows" style="grid-template-rows:repeat(%d,1fr)">%s</div>' % (max(k, 1), "".join(cell(p) for p in items))
        grid += '<div class="tip">%s</div>' % E(it.get("tip") or "💡 الروابط في التغريدة · الأسعار من أمازون السعودية نفسها")
    else:
        rows = (k + 1) // 2
        cells = [cell(p, span=(k % 2 == 1 and i == k - 1)) for i, p in enumerate(items)]
        grid = '<div class="grid g2" style="grid-template-rows:repeat(%d,1fr)">%s</div>' % (max(rows, 1), "".join(cells))
    of = pg.get("of", 1)
    mark = ('<span class="pg" dir="ltr">(%d/%d)</span>' % (pg["page"], of)) if of > 1 and pg["page"] > 1 else ""
    sub = it.get("sub2") if pg["page"] > 1 else it.get("sub")
    # 📺 WP-969: الدليلُ عنوانُه «دليل شراء <الفئة>» · والتجميعاتُ كما كانت حرفًا «<الماركة> بخصم يوصل X%»
    if it.get("guide"):
        h1 = '<h1>%s <span class="g">%s</span>%s</h1>' % (E(it.get("hl_pre") or "دليل شراء"), E(it.get("hl")), mark)
    else:
        h1 = '<h1>%s <span class="g">بخصم</span> <span class="nw">يوصل <span dir="ltr">%s%%</span></span>%s</h1>' % (E(it.get("hl")), E(it.get("pct")), mark)
    return ('<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>%s</style></head><body>'
            '<div class="top"><div class="logo"><b>✓</b>العروض أول بأول</div><div class="pill">%s · <span>%s</span></div></div>'
            '%s'
            '<div class="subt">%s</div>%s'
            '<div class="foot"><div>الأسعار%s %s %s · تتغير بأي لحظة</div><div dir="ltr">@awalbawal_sa</div></div>'
            '</body></html>') % (LAYOUT_CSS.get(it.get("layout"), CSS) + CSS_CELL + LAYOUT_TAIL.get(it.get("layout"), ""), E(it.get("store") or "أمازون"), E(it.get("pill")), h1, E(sub), grid,
                                 " والمقاسات" if it.get("sized") else "", E(it.get("foot") or "من أمازون"), E(it.get("date")))



# ➕ ═══ WP-995 — قالبُ «المرافق» (cp1): الصيدةُ كبيرةً فوق · «+ ويكمّلها» · ما يكمّلها تحت · «الاثنين معًا / توفّر» ═══
#   بعد التصوّر الذي أرسله Claude 8/11 (حفاضات بيبي جوي + مناديلها · مكواة براون + طاولة كي) وقوله «اعتمد وابني».
#   ألوانُ قالب ab1 نفسُها وخطُّه · لا رابطَ ولا سعرَ يُكتب هنا: كلُّه من الخادم (lib/companion.js · cpCardItem).
CSS_CP = CSS + """
/* 🖼️ WP-1363 (قوله 5/12 «ليش دايم الصور صغيره» ثمّ «١ و٢»): كان مكانُ الصورة 400 من 1000 والصورةُ ما تكبر فوق حجمها (max-*)
   وحوافُّها البيضاء ما تنقص ⇒ قِيس 3–5/12: 13 من 13 بطاقة مرافق منتجُها صغير. الآن: نصفُ البطاقة تقريبًا وطولُها كلّه،
   والصورةُ (مقصوصةُ الحواف · prep_card_imgs) تملأ مكانَها (contain) — وحارسُ «صورة صغيرة» يقيسها مثل التجميعات. */
.cp-main{margin-top:28px;padding:24px 30px;flex:1.35;gap:26px;min-height:0}
.cp-comp{padding:20px 28px;flex:.8;gap:24px;min-height:0}
.cp .pic{align-self:stretch;min-height:0}
.cp-main .pic{width:48%}.cp-comp .pic{width:40%}
.cp .pic img{width:100%;height:100%;max-width:none;max-height:none;object-fit:contain}
.cp .nm{line-height:56px} .cp-comp .nm{line-height:48px}   /* 🔡 WP-1363: بسطر 1.45 الاسمُ يفيض بكسلًا (105 على 104) ⇒ CARDS_FIT_JS يصغّر خطّ البطاقة كلّها لـ22 — قِيس 5/12 */
.card.cp-main,.card.cp-comp{display:flex}
.cp .info{justify-content:center}
.cp .tag{align-self:flex-start;background:#fdf3d6;color:#a07c11;font-weight:700;font-size:21px;border-radius:12px;padding:4px 14px;margin-bottom:14px}
.cp .nm{font-size:36px;-webkit-line-clamp:3} .cp-comp .nm{font-size:30px;-webkit-line-clamp:2}
.cp .now{font-size:58px} .cp-comp .now{font-size:46px} .cp .cur{font-size:26px;font-weight:700}
.cp .was{font-size:28px} .cp .off{font-size:28px;padding:3px 14px;border-radius:12px}
.plus{display:flex;align-items:center;gap:16px;margin:18px 6px}
.plus .c{width:58px;height:58px;border-radius:50%;background:#e0a91a;color:#fff;font-size:44px;font-weight:700;display:flex;align-items:center;justify-content:center;line-height:1}
.plus .t{font-size:30px;font-weight:700;white-space:nowrap}.plus .t span{color:#a07c11}
.plus .ln{flex:1;border-top:3px dashed #ddd5c6}
.cbox{background:#fdf3d6;border-radius:20px;display:flex;justify-content:space-around;padding:14px 0;margin-top:20px}
.cbox div{text-align:center}.cbox .bl{font-size:20px}.cbox .bv{font-size:40px;line-height:1.2}
"""


CP_TPLS = {"cp1-wp1363"}   # 🖼️ WP-1363: نسخُ قالب المرافق اللي يرسمها هذا المصنع — azrun يرجّعها للخادم فيعرف إنّ البطاقة بالقالب الجديد (المراجع: الخادمُ ما يختمها من نفسه)


def cp_cell(p, cls, tag=""):
    img = ('<img src="%s">' % E(p["img"])) if p.get("img") else ""
    was = ('<span class="was">%s</span><span class="off" dir="ltr">-%s%%</span>' % (E(p.get("was")), E(p.get("pct")))) if p.get("was") not in (None, "") else ""
    pf = (' data-pf="%.3f"' % float(p["pf"])) if p.get("pf") is not None else ""   # 🖼️ WP-1363: امتلاءُ المنتج داخل صورته (حارسُ PIC_FILL_JS)
    return ('<div class="card %s"%s><div class="pic">%s</div><div class="info">%s<div class="nm">%s</div>'
            '<div class="pr"><span class="now">%s</span><span class="cur">ريال</span>%s</div></div></div>'
            % (cls, pf, img, ('<div class="tag">%s</div>' % E(tag)) if tag else "", NM(p.get("name")), E(p.get("price")), was))


def comp_html(it, pg):
    items = pg.get("items") or []
    main = next((x for x in items if x.get("role") == "main"), items[0] if items else {})
    comp = next((x for x in items if x.get("role") == "comp"), items[1] if len(items) > 1 else {})
    box = "".join('<div><div class="bl">%s</div><div class="bv">%s</div></div>' % (E(a), E(b)) for a, b in (it.get("box") or []))
    return ('<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>%s</style></head><body class="cp">'
            '<div class="top"><div class="logo"><b>✓</b>العروض أول بأول</div><div class="pill">%s · <span>%s</span></div></div>'
            '%s<div class="plus"><div class="c">+</div><div class="t">%s <span>%s</span></div><div class="ln"></div></div>%s'
            '%s<div class="foot"><div>الأسعار %s · تتغير بأي لحظة</div><div dir="ltr">@awalbawal_sa</div></div>'
            '</body></html>') % (CSS_CP, E(it.get("pill") or "صيدة اليوم"), E(it.get("store") or "أمازون"),
                                 cp_cell(main, "cp-main", "🔥 الصيدة"), E(it.get("lead")), E(it.get("why") or ""), cp_cell(comp, "cp-comp"),
                                 ('<div class="cbox">%s</div>' % box) if box else "", E(it.get("date")))

# 🖼️ ═══ WP-1005 (D-295) — بطاقةُ التجميعة المخلوطة (قالب mx1 · نوفمبر الفاتح) ═══
#   قوله 9/11 «الوضع المهم ليس ما فيهم صور» ثمّ «طيب طبق الشعار وعطني تصور» ثمّ «ابني» على التصوّر:
#   لكلِّ متجرٍ خانة — شعارُه (أوّلُ مصدرٍ يتحمّل بحجمٍ يُقرأ) وإلّا الحرفُ بلونه · الاسم · الوصف · الكودُ بشريطٍ أسود
#   أو «بدون كود — ادخل من رابطه في التغريدة». كلُّ نصٍّ هنا من الخادم (lib/mixcard.js · mxCardItem).
CSS_MX = """
@font-face{font-family:Plex;src:url('%s');font-weight:400}
@font-face{font-family:Plex;src:url('%s');font-weight:700}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:%dpx;height:%dpx;overflow:hidden}
body{background:#f3f2ef;font-family:Plex,sans-serif;direction:rtl;color:#141414;padding:36px 40px 0;position:relative}
.top{display:flex;justify-content:space-between;align-items:center;height:62px}
.brand{font-size:30px;font-weight:700} .brand b{color:#e3a521;margin-left:10px}
.pill{background:#151515;color:#fff;border-radius:40px;padding:12px 28px;font-size:23px;font-weight:700} .pill span{color:#e3a521}
h1{font-size:60px;font-weight:700;line-height:1.15;margin-top:22px;white-space:nowrap} h1 .g{color:#e3a521} h1 .pg{color:#9a948a;font-size:.5em;margin-right:12px}
.subt{font-size:23px;color:#6d6b66;margin-top:10px;display:flex;gap:18px;align-items:center;white-space:nowrap}
.subt i{width:12px;height:12px;border-radius:50%%;display:inline-block;margin-left:8px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:28px}
.card{background:#fff;border-radius:28px;height:318px;padding:26px 26px 22px;display:flex;flex-direction:column;position:relative;overflow:hidden}
.n4 .card{height:480px} .n4 .lg{height:150px} .n4 .lg img{max-height:130px} .n4 .lg img.wide{max-height:80px;max-width:330px}
.tag{position:absolute;top:22px;left:22px;font-size:18px;font-weight:700;border-radius:30px;padding:5px 16px}
.tag.c{background:#fdecc4;color:#9a6a00} .tag.l{background:#e4f2e7;color:#1f6b3c}
.lg{height:96px;display:flex;align-items:center;justify-content:flex-start;padding-left:120px}
.lg img{max-height:84px;max-width:220px;object-fit:contain;display:block}
.lg img.wide{max-height:52px;max-width:250px} .lg img.sq{border-radius:20px}
.lg .chip{background:#151515;border-radius:18px;padding:14px 22px;display:flex;align-items:center} .lg .chip img{max-height:56px;max-width:210px;border-radius:0} .lg .chip img.wide{max-height:44px}
.n4 .lg .chip img{max-height:92px} .n4 .lg .chip img.wide{max-height:62px;max-width:270px}
.mono{width:84px;height:84px;border-radius:22px;display:flex;align-items:center;justify-content:center;color:#fff;font-size:44px;font-weight:700;padding-bottom:6px}
.nm{font-size:30px;font-weight:700;line-height:1.6;margin-top:6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ds{font-size:21px;color:#6d6b66;line-height:1.45;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.bar{margin-top:auto;border-radius:20px;height:84px;display:flex;align-items:center;justify-content:space-between;padding:0 18px 0 14px;flex:none}
.bar.c{background:#151515} .bar.c .lb{color:#cfcac0;font-size:20px;line-height:1.3;min-width:0;overflow:hidden}
.bar.c .lb b{color:#fff;font-size:22px;display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.code{background:#e3a521;color:#151515;font-weight:700;font-size:38px;border-radius:14px;padding:4px 22px;letter-spacing:2px;direction:ltr;white-space:nowrap;flex:none;margin-right:12px}
.bar.l{background:#f1f0ec;justify-content:flex-start;padding:0 22px}
.bar.l .lb{font-size:22px;color:#1f6b3c;font-weight:700;display:flex;align-items:center;gap:10px;line-height:1.35}
.bar.l .lb small{display:block;font-size:18px;color:#6d6b66;font-weight:400}
.foot{position:absolute;bottom:26px;right:40px;left:40px;display:flex;justify-content:space-between;font-size:19px;color:#8a877f}
""" % (F400, F700, W, H)
MX_LINK = '<svg width="24" height="24" viewBox="0 0 24 24"><path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1" stroke="#1f6b3c" stroke-width="2.4" fill="none" stroke-linecap="round"/></svg>'


def mx_tile(t):
    import json as _j
    c = t.get("k") == "c"
    mono = '<div class="mono" style="background:%s">%s</div>' % (E(t.get("col") or "#1d1d1f"), E(t.get("ini") or "؟"))
    lg = '<div class="lg" data-logos="%s">%s</div>' % (E(_j.dumps(t.get("logos") or [])), mono)
    ds = ('<div class="ds">%s</div>' % E(t.get("desc"))) if t.get("desc") else ""
    if c:
        import re as _re
        off = _re.sub(r"(\d+(?:[.,]\d+)?\s*%)", r'<bdi dir="ltr">\1</bdi>', E(t.get("off") or "كود خصم"))   # «خصم 10%» لا «%10 خصم»
        bar = '<div class="bar c"><div class="lb"><b><bdi>%s</bdi></b>انسخه عند الدفع</div><div class="code">%s</div></div>' % (off, E(t.get("code")))
    else:
        bar = '<div class="bar l"><div class="lb">%s<span>بدون كود<small>ادخل من رابطه في التغريدة</small></span></div></div>' % MX_LINK
    return '<div class="card"><span class="tag %s">%s</span>%s<div class="nm">%s</div>%s%s</div>' % (
        "c" if c else "l", "كود" if c else "رابط مباشر", lg, E(t.get("name")), ds, bar)


def mix_html(it, pg):
    items = pg.get("items") or []
    sub = []
    # 🔢 WP-1355 (Q1945 «لا عدد لما في المنشور»): كان «2 أكواد متحقَّقة اليوم · 3 متاجر برابط مباشر» — الدليلُ يبقى بلونه بلا عدد
    if it.get("n_code"): sub.append('<span><i style="background:#e3a521"></i>أكواد متحقَّقة اليوم</span>')
    if it.get("n_link"): sub.append('<span><i style="background:#1f6b3c"></i>متاجر برابط مباشر</span>')
    pgn = ('<span class="pg">(%d/%d)</span>' % (pg["page"], pg["of"])) if pg.get("of", 1) > 1 else ""
    return ('<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>%s</style></head><body class="%s">'
            '<div class="top"><div class="brand"><b>✓</b>العروض أول بأول</div><div class="pill">%s · <span>%s</span></div></div>'
            '<h1>%s <span class="g">%s</span>%s</h1><div class="subt">%s</div><div class="grid">%s</div>'
            '<div class="foot"><span>%s</span><span dir="ltr">@awalbawal_sa</span></div></body></html>') % (
        CSS_MX, "n4" if len(items) <= 4 else "", E(it.get("pill")), E(it.get("theme")), E(it.get("hl")), E(it.get("gold")), pgn,
        "".join(sub), "".join(mx_tile(t) for t in items), E(it.get("foot")))


# 🖼️ ═══ WP-1315 — «متجر اليوم بعروضه» (so1): **نفسُ قالب الصبح sd1 وطريقه** — الفرقُ الوحيد إنّ تحت الصورة العرضُ بدل السعر ═══
#   قوله 1/12 «١ بشكل جذري بدون ترقيع» بعد باث آند بودي ووركس 2:41م (صورتُها بطاقةُ كودٍ مربّعة 1080×1080 فيها الكود بس)،
#   ثمّ على النسخة الأولى (رمزُ هديّةٍ بدل الصورة) «نقاش ليش التصميم ما فيه صور ؟» · «بدينا ترقيع ؟» · «ابني».
#   ⇒ كلُّ قسمٍ بطاقةُ cell() نفسُها: صورةُ القسم من صفحة عروض المتجر (التابلت يقرأها) · اسمُه · وعرضُه — ونفسُ الحرّاس:
#     القصُّ (prep_card_imgs) · «فوق أو جنب» · «صورة صغيرة» · «صورة ما نزلت» (WP-1210 ⇒ الصفحةُ تنمنع والمنشورُ بالاحتياط).
#   🚫 البنرات ممنوعة (Q1719 · 18/11): صورةٌ فيها كتابة يكشفها القارئُ الآليّ ⇒ تنشال وبطاقتُها برمزٍ مرسوم · القارئُ ما اشتغل ⇒ كلُّها رموز (لا تُدّعى نظيفة).
SO_TAG = ('<svg width="96" height="96" viewBox="0 0 24 24" fill="none" stroke="#a07c11" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
          '<rect x="3" y="8" width="18" height="4" rx="1"/><path d="M12 8v13M19 12v7a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-7"/>'
          '<path d="M7.5 8a2.5 2.5 0 0 1 0-5C11 3 12 8 12 8s1-5 4.5-5a2.5 2.5 0 0 1 0 5"/></svg>')
# البنر = كتابةٌ عريضة فوق الصورة («BUY 2 GET 1» · «SHOP NOW») — لا أسماءُ المنتجات على علبها. قِيس 1/12 على صور أقسام باث آند بودي ووركس السبع:
#   أعرضُ سطرٍ على العلب 11–16% من عرض الصورة ومساحةُ الكتابة كلِّها ≤ 3.9% · وبنرٌ مركّبٌ عليها («BUY 2 GET 1» · «اشترِ 2 واحصل على 1») سطرُه 80–88% ومساحتُه 9.5–10%.
SO_LINE_MAX = 0.35   # سطرُ كتابةٍ أعرض من هذا من عرض الصورة ⇒ بنر
SO_TEXT_MAX = 0.08   # أو مساحةُ الكتابة كلِّها فوق هذا ⇒ بنر
CSS_SO = """
h1{margin-bottom:0}
.gl{font-weight:700;color:#e0a91a;line-height:1.3;white-space:nowrap;margin-bottom:4px}
.pr.po{white-space:normal;flex-wrap:wrap}
.ofr{display:inline-block;background:#1c1c1c;color:#f2c94c;border-radius:22px;padding:4px 16px;font-size:22px;font-weight:700;white-space:normal;line-height:1.45}
body.t1 .ofr{font-size:19px;padding:3px 12px} body.t2 .ofr{font-size:17px;padding:2px 10px}
.card .ic{order:0;flex:1 1 auto;min-height:0;display:flex;align-items:center;justify-content:center;background:#fdf3d6;border-radius:18px}
.cbar{margin-top:16px;background:#1c1c1c;border-radius:26px;height:112px;display:flex;align-items:center;justify-content:space-between;padding:0 34px;flex:none}
.cbar .lb{color:#f4f2ee;font-size:30px;font-weight:700;line-height:1.3;min-width:0}
.cbar .lb small{display:block;color:#bdb6a6;font-size:20px;font-weight:400;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:520px}
.cbar .cd{background:#e0a91a;color:#1c1c1c;font-size:56px;font-weight:700;border-radius:18px;padding:2px 30px;letter-spacing:3px;direction:ltr;white-space:nowrap;flex:none}
.cbar.l{background:#f1f0ec;justify-content:center} .cbar.l .lb{color:#1f6b3c}
"""


# 🖼️ ═══ WP-1569 (قوله 2026-12-16 «ابني بشكل جذري» بعد عيّنة ناس) — العرضُ اللي ما له صورة ياخذ أيقونةً تعبّر عنه، والمنشورُ اللي ما بقي فيه ولا صورة ═══
#   ينرسم بتخطيطٍ نصّي (so_text_html): كلُّ عرضٍ شريطٌ عريض — أيقونتُه + اسمُه + عرضُه بخطٍّ كبير — بدل مربّعات صورٍ صفرا فاضية بأيقونة هديّة.
#   قِيس 16/12: تغريدةُ «متجر اليوم: طيران ناس» 7:11م نزلت بثلاث مربّعاتٍ كلُّها 🎁 لأنّ قارئ الخدمات كتب img فاضي (أصلحه WP-1569 في lib/sotdtab.js).
#   الأيقونةُ من كلمات الاسم (عربي وإنجليزي) — ما فيه كلمة ⇒ بطاقةُ سعر (لا هديّة: الهديّةُ للمجانيّ والهدايا بس). نقيّة.
_SOI = '<svg width="%d" height="%d" viewBox="0 0 24 24" fill="none" stroke="#a07c11" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">%s</svg>'
SO_ICONS = [
    ("bag", r"أمتع|امتع|شنط|حقيب|وزن إضافي|baggage|luggage|\bbags?\b", '<rect x="5" y="7" width="14" height="13" rx="2"/><path d="M9 7V4h6v3M9 20v1M15 20v1M10 11v5M14 11v5"/>'),
    ("plane", r"رحل|طيران|تذاكر|تذكرة|\bflights?\b|\bfly\b|\btickets?\b|\btravel", '<path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/>'),
    ("hotel", r"فندق|فنادق|إقامة|اقامة|منتجع|عمرة|\bhotels?\b|\bresorts?\b|\bumrah\b", '<path d="M3 21h18M5 21V5a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v16M9 8h1M14 8h1M9 12h1M14 12h1M10 21v-4h4v4"/>'),
    ("car", r"سيار|تأجير|تاجير|ليموزين|\bcars?\b|\brental\b|\brides?\b", '<path d="M5 17h14M6 17v2M18 17v2M3 13l2-6h14l2 6v4H3z"/><circle cx="7.5" cy="13.5" r="1"/><circle cx="16.5" cy="13.5" r="1"/>'),
    ("food", r"مطعم|وجبة|وجبات|طعام|قهوة|\bfood\b|\bmeals?\b|\bdining\b|\bcoffee\b", '<path d="M4 3v8a3 3 0 0 0 6 0V3M7 3v18M17 3c-2 2-3 5-3 8h4V3zM18 11v10"/>'),
    ("card", r"تأشير|تاشير|فيزا|\be?-?visa\b", '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 10h18M7 15h4"/>'),
    ("box", r"باقات|باقة|حزم|\bpackages?\b|\bbundles?\b", '<path d="M21 8 12 3 3 8v8l9 5 9-5zM3 8l9 5 9-5M12 13v8"/>'),
    ("gift", r"هدية|هدايا|مجان|\bgifts?\b|\bfree\b", '<rect x="3" y="8" width="18" height="4" rx="1"/><path d="M12 8v13M19 12v7a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-7"/><path d="M7.5 8a2.5 2.5 0 0 1 0-5C11 3 12 8 12 8s1-5 4.5-5a2.5 2.5 0 0 1 0 5"/>'),
]
SO_ICON_DEF = '<path d="M20.6 13.4 13.4 20.6a2 2 0 0 1-2.8 0L3 13V3h10l7.6 7.6a2 2 0 0 1 0 2.8z"/><circle cx="7.5" cy="7.5" r="1.5"/>'   # بطاقةُ سعر


def so_icon_kind(name):
    """اسمُ العرض ⇒ نوعُ أيقونته (plane · bag · hotel · car · food · card · box · gift · tag). أوّلُ نوعٍ يطابق. نقيّة."""
    t = str(name or "").lower()
    for k, rx, _ in SO_ICONS:
        if re.search(rx, t, re.I): return k
    return "tag"


def so_icon(name, px=70):
    k = so_icon_kind(name)
    body = next((b for kk, _, b in SO_ICONS if kk == k), SO_ICON_DEF)
    return _SOI % (px, px, body)


def so_offer_parts(offer):
    """«ابتداءً من 179 ريال» ⇒ ("ابتداءً من", "179", "ريال", "") · «خصم حتى 50%» ⇒ ("خصم حتى", "50%", "", "") ·
    رقمٌ بلا «%» ولا عملة («اشترِ 1 واحصل على 1 مجانًا») أو بلا رقم ⇒ ("", "", "", offer) نصٌّ متوسّط. نقيّة."""
    o = re.sub(r"\s+", " ", str(offer or "")).strip()
    m = re.match(r"^(.{0,24}?)\s*([\d٠-٩][\d٠-٩,٬.٫]*\s*[%٪]?)\s*(ريال|ر\.?\s?س|SAR)?\s*(.*)$", o)
    if not m or (m.group(4) and len(m.group(4)) > 18) or (not m.group(3) and not re.search(r"[%٪]", m.group(2))):   # رقمٌ بلا % ولا ريال («اشترِ 1») ⇒ نصّ
        return ("", "", "", o)
    return (m.group(1).strip(), m.group(2).replace(" ", ""), (m.group(3) or "").strip(), m.group(4).strip())


def so_all_noimg(it):
    """ما بقي في المنشور كلِّه ولا صورة (بعد فلتر البنرات) ⇒ True. نقيّة."""
    return not any((p.get("img") or "") for pg in (it.get("pages") or []) for p in (pg.get("items") or []))


CSS_SOT = """
.olist{flex:1;display:flex;flex-direction:column;gap:22px;min-height:0;margin-top:6px}
.orow{flex:1;min-height:0;background:#fff;border:2px solid #ece8e1;border-radius:28px;display:flex;align-items:center;gap:30px;padding:0 40px;overflow:hidden}
.orow .oi{width:128px;height:128px;border-radius:50%;background:#fdf3d6;display:flex;align-items:center;justify-content:center;flex:none}
.orow .onm{flex:1;min-width:0;font-size:40px;font-weight:700;line-height:1.3;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.orow .oof{flex:none;text-align:center;max-width:380px}
.orow .oof small{display:block;font-size:26px;color:#7a7a7a;line-height:1.3}
.orow .ob{font-size:84px;font-weight:700;line-height:1.05;white-space:nowrap}
.orow .ob i{font-style:normal;font-size:34px;margin-right:8px}
.orow .ot{font-size:32px;font-weight:700;line-height:1.35;color:#1c1c1c}
body.m4 .orow .oi{width:104px;height:104px} body.m4 .orow .onm{font-size:34px} body.m4 .orow .ob{font-size:66px} body.m4 .orow .oof small{font-size:22px}
body.m6 .olist{gap:14px} body.m6 .orow{padding:0 30px;gap:22px} body.m6 .orow .oi{width:84px;height:84px} body.m6 .orow .oi svg{width:52px;height:52px}
body.m6 .orow .onm{font-size:29px} body.m6 .orow .ob{font-size:52px} body.m6 .orow .ob i{font-size:26px} body.m6 .orow .oof small{font-size:19px} body.m6 .orow .ot{font-size:26px}
"""


def so_row(p):
    pre, big, unit, post = so_offer_parts(p.get("offer"))
    if big:
        of = '%s<div class="ob">%s%s</div>%s' % (('<small>%s</small>' % E(pre)) if pre else "", E(big),
                                              ('<i>%s</i>' % E(unit)) if unit else "", ('<small>%s</small>' % E(post)) if post else "")
    else:
        of = '<div class="ot">%s</div>' % E(post)
    return '<div class="orow"><div class="oi">%s</div><div class="onm">%s</div><div class="oof">%s</div></div>' % (so_icon(p.get("name")), NM(p.get("name")), of)


def so_text_html(it, pg):
    """🖼️ WP-1569: صفحةُ so1 بلا ولا صورة — نفسُ رأس offers_html وشريطُ الكود وتذييلُه، والشبكةُ أشرطةٌ نصّيّة (so_row)."""
    items = pg.get("items") or []
    k = len(items)
    rows = '<div class="olist">%s</div>' % "".join(so_row(p) for p in items)
    return offers_html(it, pg, grid=rows, body_cls="m6" if k >= 5 else ("m4" if k == 4 else ""), extra_css=CSS_SOT)


def so_banner_why(tb, w, h):
    """مناطقُ الكتابة ⇒ سببُ إنّها بنر بالعربي، أو "" لو كتابةُ علبٍ بس. نقيّة."""
    if not tb: return ""
    line = max((b[2] - b[0]) for b in tb) / float(max(1, w))
    area = sum(max(0, b[2] - b[0]) * max(0, b[3] - b[1]) for b in tb) / float(max(1, w * h))
    if line > SO_LINE_MAX: return "سطرُ كتابةٍ عرضُه %d%% من الصورة" % round(line * 100)
    if area > SO_TEXT_MAX: return "الكتابةُ %d%% من الصورة" % round(area * 100)
    return ""


def prep_offer_imgs(it, get=_img_get, say=print):
    """🖼️ WP-1315: صورُ أقسام متجر العروض — القارئُ الآليّ يفحص كلَّ صورة: فيها كتابة (بنر) ⇒ تنشال (رمزٌ مرسوم بدلها) ·
    القارئُ ما اشتغل ⇒ كلُّها تنشال (ما تُدّعى نظيفة) · الباقي يمشي على قصّ الصبح نفسه (prep_card_imgs). يرجع أسماءَ ما انشال وسببَه."""
    from PIL import Image
    out = []
    for pg in it.get("pages") or []:
        for p in pg.get("items") or []:
            u = p.get("img") or ""
            if not u.startswith("http"): continue
            nm = str(p.get("name") or "")[:30]
            try:
                im = Image.open(io.BytesIO(get(u))); im.load()
            except Exception as e:
                say("   🖼️", nm, "⇐ ما تحمّلت هنا (كروم يجرّب، وحارسُ «ما نزلت» يمسكها):", repr(e)[:60]); continue
            tb = text_boxes(im)
            if tb is None:
                p["img"] = ""; out.append(nm + " (القارئ ما اشتغل)"); say("   🚫", nm, "⇐ بلا فحص كتابة (القارئ ما اشتغل) ⇒ رمز"); continue
            why = so_banner_why(tb, im.width, im.height)
            if why:
                p["img"] = ""; out.append(nm + " (" + why + ")"); say("   🚫", nm, "⇐", why, "= بنر ⇒ رمز"); continue
            say("   ✅", nm, "⇐ صورة القسم بلا بنر (كتابةُ علبها بس)")
    prep_card_imgs(it, get=get, say=say)
    it["_banners"] = out
    return out


# 🖼️🧽 ═══ WP-1445 (D-512) — صورُ «ماركة اليوم» في علي إكسبريس (ae1) بلا بنر ═══
#   قوله 2026-12-09 «التصميم المنشور فيه مشكله - الصور تحسها مناسبه ؟» ثمّ «١»: تغريدةُ Zeblaze 10:46 نزلت صورُها التسع بنراتِ المتجر
#   بكتابتها الإنجليزيّة («24 HOURS FAST SHIPPING» · «Buy Now» · شريطٌ ملوّن) والساعةُ ثلثُ الصورة — لأنّ ae1 كان يمرّ على
#   prep_card_imgs (قصُّ الحوافّ البيضاء بس) والقارئُ الآليُّ للدليل وحده. الآن: الصورةُ الأولى ثمّ معرضُ صفحة المنتج (`imgs` من productdetail)
#   ⇐ القارئُ يحكم بمعيار «بنر» نفسِه اللي في متجر اليوم (so_banner_why: سطرٌ عريض أو كتابةٌ كثيرة) — لا «أيُّ حرف»: أرقامُ شاشة الساعة
#   («10:08») وكتابةُ العلبة ما تخلّي الصورةَ بنرًا (قصُّ الدليل يرفضها فتطيح كلُّ ساعة) ⇐ أوّلُ صورةٍ بلا بنر تُرسم (وحوافُّها تنقصّ كما كانت).
#   ما لقى في معرضه صورةً بلا بنر ⇒ p["_banner"] بالسبب ⇒ render_az يمنع الصفحة ويبلّغ رقمَ بطاقته مع «small» ⇒ الخادمُ يطلّعه ويدخل بديلُه
#   (طريقُ WP-1208 نفسُه: جولتان · ما كمّل ⇒ القائمةُ الأولى). القارئُ ما تركّب ⇒ كما كان (الصورةُ الأولى) ويُقال في السجلّ — ما يُدّعى نظيف.
def prep_ae_imgs(it, get=_img_get, say=print):
    """يرجع أسماءَ اللي ما لقى لها صورةً بلا بنر (وكلُّ واحدٍ عليه p["_banner"] بالسبب). None ⇒ القارئُ ما اشتغل (ما انفحص شي)."""
    from PIL import Image
    out = []
    for pg in it.get("pages") or []:
        for p in pg.get("items") or []:
            cands = [u for u in [p.get("img") or ""] + list(p.get("imgs") or []) if str(u).startswith("http")]
            cands = list(dict.fromkeys(cands))[:GALLERY_MAX]
            if not cands: continue
            nm = str(p.get("name") or "")[:30]
            keep = keep_words(p.get("name"), it.get("hl"))
            # 🖼️✂️ WP-1494: Claude قال وين الجهاز (صورةٌ وبديلتان بمربّعه) ⇒ الكتابةُ حوله تنقصّ أو تنطمس (طريقُ الدليل نفسُه · DEV_KEEP)
            #   — قِيس 12/12 على ABIR: كلُّ معرضها بنر، ومربّعُ الجهاز في صورتها الأولى قصّ الكتابة وبقي من الجهاز 95–100% لأربعٍ من ست.
            #   ما بقي منه DEV_KEEP ⇒ يكمل الطريقُ القديم (صورةٌ بلا بنر من المعرض) ⇒ وإلّا يطلع ويدخل بديلُه (_banner).
            pic = p.get("pic") or {}
            pc = ([(pic["u"], pic.get("box"))] if pic.get("u") else []) + [(a.get("u"), a.get("box")) for a in (pic.get("alts") or []) if a.get("u")]
            if pc:
                best, _first, noocr = clean_from(pc, keep, nm, get=get, say=say)
                if best and best[1] >= DEV_KEEP and not noocr:
                    p["img"] = _uri(best[0]); p["_kept"] = best[1]; p["_acc"] = "clean"
                    say("   ✂️", nm, "⇐ صورة Claude", best[2], "والكتابةُ حولها انشالت · بقي من الجهاز %d%%" % round(best[1] * 100))
                    continue
                if not noocr: say("   ✂️", nm, "⇐ صور Claude ما نظفت (أحسنُها بقي %s من الجهاز) ⇒ أدوّر في المعرض صورةً بلا بنر" % (("%d%%" % round(best[1] * 100)) if best else "0%"))
            why1 = ""; seen = 0
            for k, u in enumerate(cands):
                try:
                    im = Image.open(io.BytesIO(get(u))); im.load()
                except Exception as e:
                    say("   🖼️", nm, "· صورة", k, "ما نزلت:", repr(e)[:60]); continue
                seen += 1
                tb = text_boxes(im, keep)
                if tb is None:
                    say("   ⚠️ القارئُ الآليّ ما اشتغل ⇒ صورُ ماركات علي إكسبريس بلا فحص بنر (الصورةُ الأولى كما كانت)")
                    for pg2 in it.get("pages") or []:   # 🧐 المراجع: وقف في نصّ اللفّة ⇒ ولا منتج يبقى «بنر» (ما يُدّعى فحصٌ ما كمل)
                        for p2 in pg2.get("items") or []: p2.pop("_banner", None)
                    prep_card_imgs(it, get=get, say=say); return None
                why = so_banner_why(tb, im.width, im.height)
                if not why and promo_text(read_texts(im), keep):   # 🖼️🗂️ WP-1950: بلا بنر بس عليها سعرٌ أو كود ⇒ آخرُ حلّ (بعد باقي المعرض والمحفوظة) وما تنحفظ
                    p.setdefault("_priced", u); say("   🏷️", nm, "· صورة", k, "عليها سعر أو كود"); continue
                if not why:
                    if k: say("   🧽", nm, "⇐ صورة", k, "من معرضه بلا بنر (الأولى:", why1 + ")")
                    p["img"] = u
                    p["_acc"] = "plain" if tb else "clean"
                    break
                if not why1: why1 = why
                say("   🚫", nm, "· صورة", k, "بنر:", why)
            else:
                if from_mem(p, nm, get=get, say=say): continue
                if not seen: continue   # ولا صورة نزلت هنا ⇒ مو «بنر» — حارسُ «صورة ما نزلت» (WP-1210) يحكم في الكروم
                if p.get("_priced"): p["img"] = p["_priced"]; continue
                p["_banner"] = why1
                out.append(nm + " (" + p["_banner"] + ")")
                say("   ⚠️", nm, "⇐ ما لقيت في معرضه (" + str(len(cands)) + " صور) صورةً بلا بنر ⇒ يطلع ويدخل بديلُه")
    prep_card_imgs(it, get=get, say=say)
    return out


def offers_html(it, pg, grid=None, body_cls="", extra_css=""):
    """🖼️ WP-1315: صفحةُ so1 — ترتيبُ page_html (sd1) نفسُه وبطاقاتُ cell() نفسُها · العنوانُ المتجر وتحته العرضُ المشترك ذهبيّ ·
    وتحت الشبكة شريطُ الكود. البطاقةُ بلا صورة (بنرٌ انشال) ⇒ رمزٌ مرسوم مكانَ الصورة (.ic — خارج حرّاس الصورة)."""
    items = pg.get("items") or []
    k = len(items)
    rows = (k + 1) // 2
    cells = "".join(cell(p, span=(k % 2 == 1 and i == k - 1)) for i, p in enumerate(items))
    if grid is None: grid = '<div class="grid g2" style="grid-template-rows:repeat(%d,1fr)">%s</div>' % (max(rows, 1), cells)
    if it.get("code"):
        cond = ('<small>%s</small>' % E(it.get("cond"))) if it.get("cond") else '<small>انسخه عند الدفع</small>'
        bar = '<div class="cbar"><div class="lb">%s%s</div><div class="cd">%s</div></div>' % (E(it.get("bar") or "كود الخصم"), cond, E(it.get("code")))
    else:
        bar = '<div class="cbar l"><div class="lb">%s</div></div>' % E(it.get("bar") or "ادخل من الرابط في التغريدة")
    g = str(it.get("gold") or "")
    gfs = max(30, min(54, int(1000 / (max(len(g), 1) * 0.55))))   # العرضُ المشترك سطرٌ واحد — خطُّه يصغر بطوله (وما فاض يمسكه INSPECT_JS)
    of = pg.get("of", 1)
    mark = ('<span class="pg" dir="ltr">(%d/%d)</span>' % (pg["page"], of)) if of > 1 and pg["page"] > 1 else ""   # مثل sd1
    h1 = '<h1>%s%s</h1><div class="gl" style="font-size:%dpx">%s</div>' % (E(it.get("hl")), mark, gfs, E(g))
    return ('<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>%s</style></head><body class="%s">'
            '<div class="top"><div class="logo"><b>✓</b>العروض أول بأول</div><div class="pill">%s · <span>%s</span></div></div>'
            '%s<div class="subt">%s</div>%s%s'
            '<div class="foot"><div>%s</div><div dir="ltr">@awalbawal_sa</div></div>'
            '</body></html>') % (CSS + CSS_CELL + CSS_SO + extra_css, body_cls, E(it.get("store")), E(it.get("pill")), h1, E(it.get("sub")), grid, bar, E(it.get("foot")))


def mx_trim(im, pad=0.03):
    """يقصّ الحوافَّ الفاضية (شفّافة أو بيضاء) حول الشعار — أيقونةُ ليفل شوز 225×225 شعارُها في وسطها الصغير. نقيّة."""
    from PIL import Image, ImageChops
    im = im.convert("RGBA")
    flat = Image.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, 255)), im).convert("RGB")
    diff = ImageChops.difference(flat, Image.new("RGB", im.size, (255, 255, 255))).convert("L").point(lambda x: 255 if x > 18 else 0)
    # 🏷️ WP-1806 (D-371): شعارٌ فيه شفافية ⇒ حدودُه من شفافيته لا من لونه — الأبيضُ على الأبيض كان «فاضي» فما ينقصّ
    alpha = im.getchannel("A").point(lambda a: 255 if a > 40 else 0)
    box = alpha.getbbox() if alpha.getextrema()[0] == 0 else diff.getbbox()
    if not box: return im
    w, h = im.size; px, py = int(w * pad), int(h * pad)
    return im.crop((max(0, box[0] - px), max(0, box[1] - py), min(w, box[2] + px), min(h, box[3] + py)))


def prep_mx_logos(it, get=_img_get, say=print):
    """🏷️ WP-1005: لكلِّ خانة أوّلُ شعارٍ يتحمّل هنا ⇒ مقصوصُ الحواف (PNG مضمَّن) · و«favicon» يُتخطّى (أيقونةُ متصفّح لا شعار —
    أوناس دائرةٌ بلا اسم) · وsvg يمرّ لكروم كما هو. ما تحمّل منها شيء ⇒ قائمةٌ فاضية ⇒ الحرفُ بلونه."""
    import base64, re
    from PIL import Image
    for pg in it.get("pages") or []:
        for t in pg.get("items") or []:
            out = []
            for u in t.get("logos") or []:
                if re.search(r"favicon", u, re.I): say("   ↷", t.get("name"), "أيقونة متصفّح لا شعار"); continue
                if re.search(r"\.svg(\?|$)", u, re.I):   # 🏷️ WP-1806: مضمَّنٌ مثل غيره ⇒ كروم يقدر يقيس لونَه (الخارجيُّ يقفل القياس)
                    try: out.append("data:image/svg+xml;base64," + base64.b64encode(get(u)).decode())
                    except Exception as e: say("   ↷", t.get("name"), "ما تحمّل الشعار:", str(e)[:60])
                    continue
                try:
                    im = Image.open(io.BytesIO(get(u))); im.load()
                except Exception as e:
                    say("   ↷", t.get("name"), "ما تحمّل الشعار:", str(e)[:60]); continue
                if max(im.size) < MX_LOGO_MIN: say("   ↷", t.get("name"), "شعارٌ صغير", im.size); continue
                im = mx_trim(im); im.thumbnail((640, 640))
                buf = io.BytesIO(); im.save(buf, "PNG", optimize=True)
                out.append("data:image/png;base64," + base64.b64encode(buf.getvalue()).decode())   # 🏷️ WP-1806: والاحتياطيُّ معه — اللي ما يبان يُرفض ويُجرَّب بعده
            t["logos"] = out


# الشعار: أوّلُ مصدرٍ يتحمّل بعرضٍ يُقرأ (≥ 96 — أيقونةُ 32 تتغبّش) يُرسم مكان الحرف · مستطيلٌ عريض ⇒ wide · مربّعٌ ⇒ حوافّ مدوّرة.
# ما تحمّل منها شيء (موقعٌ يحجب · رابطٌ مات) ⇒ يبقى الحرفُ بلونه. يعيد عددَ الشعارات المرسومة من الكلّ.
MX_LOGO_MIN = 96
MX_LOGO_JS = """async (minw) => {
  const load = (u) => new Promise((res) => { const im = new Image(); const t = setTimeout(() => res(null), 9000);
    im.onload = () => { clearTimeout(t); res(im); }; im.onerror = () => { clearTimeout(t); res(null); }; im.src = u; });
  // 🏷️ WP-1806 (D-371 · Q2729): الشعارُ يبان؟ — تُقاس نقاطُه الظاهرة على الأبيض وعلى الغامق.
  //   أبيضُ/فاتحٌ بخلفيّةٍ شفّافة ⇒ «dark» (شريحةٌ غامقة) · ما يبان على الاثنين ⇒ «none» (يُرفض ⇒ اللي بعده ⇒ الحرف) · وإلّا «light».
  const tone = (im) => {
    const W = 200, H = Math.max(8, Math.round(W * (im.naturalHeight || 1) / (im.naturalWidth || 3)));
    const c = document.createElement('canvas'); c.width = W; c.height = Math.min(H, 400);
    const x = c.getContext('2d'); x.drawImage(im, 0, 0, c.width, c.height);
    let d; try { d = x.getImageData(0, 0, c.width, c.height).data; } catch (e) { return 'light'; }
    let ink = 0, onW = 0, onD = 0, tot = c.width * c.height;
    for (let i = 0; i < d.length; i += 4) { if (d[i + 3] <= 60) continue; ink++;
      const l = 0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2]; if (l < 205) onW++; if (l > 75) onD++; }
    if (ink < tot * 0.01) return 'none';
    if (ink > tot * 0.97) return onW < tot * 0.012 ? 'none' : 'light';   // صورةٌ بلا شفافية: خلفيّتُها منها
    const w = onW / ink, k = onD / ink;
    if (w >= 0.6) return 'light';
    if (k >= 0.6 && k > w) return 'dark';
    return w >= 0.35 ? 'light' : 'none';
  };
  let drawn = 0, all = 0; const tones = [];
  for (const box of document.querySelectorAll('.lg')) {
    all++;
    let list = []; try { list = JSON.parse(box.dataset.logos || '[]'); } catch (e) {}
    for (const u of list) {
      const im = await load(u);
      if (!im) continue;
      const svg = /\\.svg(\\?|$)|^data:image\\/svg/i.test(u);
      if (!svg && im.naturalWidth < minw && im.naturalHeight < minw) continue;
      const tn = tone(im); if (tn === 'none') { tones.push(tn); continue; }
      const r = (im.naturalWidth || 3) / (im.naturalHeight || 1);
      im.className = r >= 2.2 ? 'wide' : (r > 0.8 && r < 1.25 ? 'sq' : '');
      if (svg) { const h = Math.min(r >= 2.2 ? 52 : 80, 210 / r); im.style.height = Math.round(h) + 'px'; im.style.width = Math.round(h * r) + 'px'; }   // SVG بلا مقاس ينضغط لصفر
      box.innerHTML = '';
      if (tn === 'dark') { const ch = document.createElement('div'); ch.className = 'chip'; ch.appendChild(im); box.appendChild(ch); } else box.appendChild(im);
      tones.push(tn); drawn++; break;
    }
  }
  return {drawn, all, tones};
}"""


# 🖼️ ═══ WP-973 — العنوانُ يدخل في الصفحة دائمًا، والحارسُ يرى ما يراه القارئ ═══
#   قوله 2026-11-06 «١ بشكل جذري» بعد تجميعة 18:41: «ماركات الإلكترونيات بخصم يوصل 66%» عرضُه 1199 على 996 ⇒ انقصّ الرقم،
#   والحارسُ القديم كان يقيس الطولَ وحده فمرّت. ٩ من ١٠ مجالات كانت تطلع برّا بخطّ 76.
#   ① FIT_JS: يصغّر العنوانَ خطوةً خطوة حتى يدخل (حتى 72% من حجمه) · وإن ما كفى ينزل سطرين متوازنين («يوصل X%» لا تنفصل)
#   ①ب CARDS_FIT_JS: بطاقةٌ محتواها أطولُ منها (اسمٌ بسطرين + مقاسات) أو سطرُ السعر أعرضُ من مكانه (583.94 بدل 2910 -80% — دخل على الصورة) ⇒ الصفحةُ كلُّها تضيق درجةً (t1) ثمّ درجتين (t2) بدل ما تنقصّ
#   ② INSPECT_JS: كلُّ عنصرٍ داخل الصفحة وداخل بطاقته · لا بطاقةَ أطولَ من مكانها · لا حرفَ مقصوصٌ من تحت (نقاط الياء)
#   ③ أيُّ عيبٍ ⇒ azrun.py لا يرفع الصفحة ⇒ التجميعةُ تنزل بصور المنتجات (احتياطُ WP-962) بدل صورةٍ مقصوصة
FIT_MIN = 0.72      # أصغرُ حجمٍ للعنوان نسبةً لحجمه في القالب (76 ⇐ 54 · 70 ⇐ 50)
FIT_JS = """(minr) => {
  const h = document.querySelector('h1'); if (!h) return null;
  const base = parseFloat(getComputedStyle(h).fontSize), min = Math.round(base * minr);
  const fits = () => h.scrollWidth <= h.clientWidth + 1;
  const set = (s) => { h.style.fontSize = s + 'px'; return s; };
  let s = base;
  while (!fits() && s > min) s = set(Math.max(min, s - 2));
  if (fits()) return {size: s, lines: 1, base};
  h.style.whiteSpace = 'normal'; h.style.textWrap = 'balance';
  const lines = () => { const l = parseFloat(getComputedStyle(h).lineHeight) || s * 1.12; return Math.round(h.getBoundingClientRect().height / l); };
  s = set(Math.round(base * 0.86));
  while ((lines() > 2 || !fits()) && s > min) s = set(Math.max(min, s - 2));
  return {size: s, lines: lines(), base};
}"""
CARDS_FIT_JS = """() => {
  const tall = () => [...document.querySelectorAll('.card')].some(c => c.scrollHeight > c.clientHeight + 2)
    || [...document.querySelectorAll('.pr')].some(e => e.scrollWidth > e.clientWidth + 1)
    || [...document.querySelectorAll('.nm,.sz')].some(e => { const l = parseFloat(getComputedStyle(e).lineHeight); return Math.round(e.scrollHeight / l) <= 2 && e.scrollHeight > e.clientHeight + 0.5; });
  let lv = 0;
  for (const c of ['t1', 't2']) { if (!tall()) break; document.body.classList.remove('t1'); document.body.classList.add(c); lv++; }
  return lv;
}"""
# ✂️ ═══ WP-1226 (قوله 2026-11-23 «١» على الحلّ الجذري) — اسمُ المنتج يصغر خطُّه لين يدخل كاملًا، لا «…» ═══
#   قِيس 23/11: بطاقةُ «متجر اليوم: السيف غاليري» 10:11 — «ميكرويف بلت إن إديسون، 30 لتر، 1450-900…» (الخطُّ يقصّ السطر بنقاط).
#   الاسمُ يجي من الخادم مقصوصًا عند حدّ مواصفة (lib/namesrc.js) — وهنا ما فاض عن مكانه يصغر خطُّه درجةً درجة حتى NAME_FIT_MIN،
#   وما دخل بعدها ⇒ عيبٌ في INSPECT_JS ⇒ الصفحةُ ما تُرفع (احتياطُ WP-962 كما هو) — لا اسمَ بنقاط في صورة.
NAME_FIT_MIN = 0.72
NAME_FIT_JS = """(minr) => {
  const out = [];
  for (const e of document.querySelectorAll('.nm')) {
    const over = () => e.scrollHeight > e.clientHeight + 0.5 || e.scrollWidth > e.clientWidth + 1;
    if (!over()) continue;
    const base = parseFloat(getComputedStyle(e).fontSize), min = Math.round(base * minr);
    let s = base;
    while (over() && s > min) { s = Math.max(min, s - 1); e.style.fontSize = s + 'px'; }
    out.push(Math.round(s) + 'px' + (over() ? ' ✗' : ''));
  }
  return out;
}"""
# 🖼️ WP-1004: الصورةُ فوق أو جنب؟ — تُقاس مساحةُ المنتج المرسومة فعلًا (بنسبة صورته بعد القصّ) في الوضعين، ويُختار الأكبرُ للصفحة كلّها
#   (الجزمةُ والشنطة عريضة ⇒ فوق · العطرُ والجوال طويل ⇒ جنب). بطاقاتُ الصفّ العريض (rows · span2) جنبٌ دائمًا.
# 🖼️ ═══ WP-1208 (قوله 21 نوفمبر 2026 «٢» بعد تجميعة البقالة 15:00 نزلت بصور المنتجات) — «صغيرة» تُقاس على مكان المنتج لا على البطاقة كلّها ═══
#   قِيس: يوم الحلويات (ثلاثة أعمدة) والاسمُ سطرين ⇒ مكانُ الصورة 59% من طول البطاقة، وعلبةُ برينجلز النحيفة تملأ مكانَها 100%
#   (بطولِ جيرانها بالضبط) ⇒ الحارسُ القديم (9% من البطاقة و59% < 60%) منع الصفحةَ الوحيدة فنزلت التجميعةُ كلُّها بصور المنتجات.
#   «صغيرة» الآن = المنتجُ ما يملأ PIC_BOX من مكانه في أيّ اتجاه (صورةٌ ما انقصّت: المنتجُ نقطةٌ في وسط بياضها — crop_white · CROP_SPECK).
#   وقِيس أنّ الشطرَ الثاني المقترح «مكانُ الصورة أقلّ من 50% من البطاقة» يمنع كلَّ التصاميم المعتمدة (الصورةُ جنب = 40% من العرض ·
#   35–37% من المساحة في ab1 · ag1 · ae1 · sw1) ⇒ ما انبنى. ومقارنةُ المنتج بجيرانه في البطاقة صرخت في الصفّ العريض المعتمد (منتجٌ عريض
#   يملأ مكانه 100% = 42% من البطاقة) ⇒ ما انبنت. فالمنتجُ اللي يملأ مكانَه ما يُعدّ صغيرًا أبدًا — اختيارُ فوق/جنب للصفحة (WP-1004) يكبّره.
#   والمنتجُ الصغير فعلًا ما يوقف الصفحةَ بلا بديل: المصنعُ يقول رقمَه للخادم ⇒ يطلع من القائمة ويدخل بديلُه (lib/azcard.js · acSwapTake).
PIC_BOX = 0.90      # أقلُّ ما يملؤه المنتجُ من مكانه (الطول أو العرض)
PIC_FILL_JS = """() => [...document.querySelectorAll('.card')].map((c, i) => {
  const im = c.querySelector('.pic img'), b = c.querySelector('.pic');
  if (!im || !b || !im.naturalWidth) return null;
  const r = b.getBoundingClientRect(), k = Math.min(r.width / im.naturalWidth, r.height / im.naturalHeight);
  const w = im.naturalWidth * k, h = im.naturalHeight * k, pf = parseFloat(c.dataset.pf || '1') || 1;
  return {i, a: +(w * h / (c.clientWidth * c.clientHeight)).toFixed(3), f: +Math.max(w / c.clientWidth, h / c.clientHeight).toFixed(2),
          d: +(Math.max(w / r.width, h / r.height) * pf).toFixed(2),
          nm: ((c.querySelector('.nm') || {}).textContent || '').replace(/\\s+/g, ' ').trim().slice(0, 30)};
})"""


def pic_small(cards, box=None):
    """🖼️ WP-1208: البطاقاتُ اللي منتجُها ما يملأ مكانَه (`d` = امتلاؤه من مكانه × امتلاؤه من صورته) — كلُّ واحدةٍ ومعها `why` بالعربي."""
    box = PIC_BOX if box is None else box
    out = []
    for x in (cards or []):
        d = x.get("d", 1.0) if x else None
        if d is not None and d < box:
            out.append({**x, "why": "صورة المنتج «%s» ما تملأ مكانها (%d%% — الحد %d%%)" % (x.get("nm", ""), round(d * 100), round(box * 100))})
    return out
# 🖼️ ═══ WP-1210 (ب) — صورةٌ ما نزلت = الصفحةُ تنمنع، ومنتجُها ياخذ مكانه البديل ═══
#   قوله 21/11/2026 «آ و ب بشكل جذري» بعد كروكس 7م: الستّ صورٍ مكسورة والمصنعُ كتب «⚠️ صورة ما نزلت» ورفعها ⇒ نزلت مربّعاتٌ بيضاء.
#   الآن: كلُّ بطاقة منتجٍ مكانُ صورتها فاضي أو صورتُها ما تحمّلت ⇒ عيبٌ يوقف الصفحة (مثل «صورة صغيرة») ورقمُها مع البلاغ
#   فيطلع المنتجُ ويدخل بديلُه · وأيُّ صورةٍ أخرى في الصفحة ما نزلت (خارج بطاقات المنتجات) ⇒ عيبٌ يوقفها كذلك.
BROKEN_JS = """() => {
  const nm = (c) => ((c.querySelector('.nm') || {}).textContent || '').replace(/\\s+/g, ' ').trim().slice(0, 30);
  const cards = [...document.querySelectorAll('.card')].map((c, i) => {
    const b = c.querySelector('.pic'); if (!b) return null;
    const im = b.querySelector('img');
    return (!im || !im.complete || !im.naturalWidth) ? {i, nm: nm(c), empty: !im} : null;
  }).filter(Boolean);
  const loose = [...document.images].filter((im) => !im.closest('.card .pic') && (!im.complete || !im.naturalWidth)).length;
  return {cards, loose};
}"""


def pic_broken(res):
    """🖼️ WP-1210 (ب): نتيجةُ BROKEN_JS ⇒ (أرقامُ البطاقات اللي صورتُها ما نزلت · العيوبُ بالعربي). نقيّة."""
    res = res or {}
    idx, why = [], []
    for x in res.get("cards") or []:
        idx.append(int(x["i"]))
        why.append("صورة المنتج «%s» %s" % (x.get("nm", ""), "مكانها فاضي" if x.get("empty") else "ما نزلت (الموقع رفضها أو انكسرت)"))
    if int(res.get("loose") or 0):
        why.append("%d صورة في الصفحة ما نزلت" % int(res["loose"]))
    return idx, why


PIC_AREA_JS = """() => [...document.querySelectorAll('.card')].map(c => {
  const im = c.querySelector('.pic img'), b = c.querySelector('.pic');
  if (!im || !b || !im.naturalWidth) return null;
  const r = b.getBoundingClientRect(), k = Math.min(r.width / im.naturalWidth, r.height / im.naturalHeight);
  return (im.naturalWidth * k) * (im.naturalHeight * k) / (c.clientWidth * c.clientHeight);
})"""
LAYOUT_PICK_JS = """() => {
  const f = """ + PIC_AREA_JS + """;
  const area = () => f().reduce((s, x) => s + (x || 0), 0);
  const bad = () => [...document.querySelectorAll('.card')].some(c => c.scrollHeight > c.clientHeight + 2)
    || [...document.querySelectorAll('.pr')].some(e => e.scrollWidth > e.clientWidth + 1)
    || [...document.querySelectorAll('.info')].some(i => { const ir = i.getBoundingClientRect();
         return [...i.querySelectorAll('*')].some(e => { const r = e.getBoundingClientRect(); return r.width && (r.left < ir.left - 1 || r.right > ir.right + 1); }); })
    || [...document.querySelectorAll('.nm,.sz')].some(e => { const l = parseFloat(getComputedStyle(e).lineHeight); return Math.round(e.scrollHeight / l) <= 2 && e.scrollHeight > e.clientHeight + 0.5; });
  const B = document.body.classList, set = (m, t) => { B.remove('ph', 't1', 't2'); if (m === 'ph') B.add('ph'); if (t) B.add(t); };
  const tries = [];
  // كلُّ تضييقٍ للنصّ له ثمن (الخطُّ يصغر) ⇒ لا يُختار إلّا إذا كبّر المنتجَ فعلًا: ×0.9 لـt1 و×0.78 لـt2
  const W = {'': 1, t1: 0.9, t2: 0.78};
  for (const m of ['pv', 'ph']) for (const t of ['', 't1', 't2']) { set(m, t); const ok = !bad(); tries.push({m, t, ok, a: area(), s: area() * W[t]}); }
  const ok = tries.filter(x => x.ok);
  const best = ok.length ? ok.reduce((x, y) => (y.s > x.s * 1.05 ? y : x)) : tries.find(x => x.m === 'pv' && x.t === 't2');
  set(best.m, best.t);
  const g = (m) => { const o = tries.filter(x => x.m === m && x.ok); return o.length ? Math.max(...o.map(x => x.a)) : null; };
  const mins = f().filter(x => x != null);
  return {min: mins.length ? +Math.min(...mins).toFixed(3) : null, mode: best.m, t: best.t, pv: g('pv') == null ? null : +g('pv').toFixed(3), ph: g('ph') == null ? null : +g('ph').toFixed(3)};
}"""
# 🧺 ═══ WP-1095 (قوله 2026-11-16 «١») — سطرُ العرض فوق الكود يدخل مكانَه بدل ما يطلع برّا ═══
#   قِيس 16/11: «خصم 10% للعميل الجديد» (يوباي) أعرض من مكانه جنب الكود ⇒ الحروفُ تطلع برّا البطاقة فيرفضها الفاحص ويطيح المصنع.
#   يصغر الخطُّ درجةً درجة حتى MX_BAR_MIN · وإن ما وسع ⇒ سطران بنفس الخطّ الصغير. يُقاس على ما يُرسم لا بعدد الحروف.
MX_BAR_MIN = 16
MX_BAR_FIT_JS = """(MIN) => {
  const out = [];
  for (const b of document.querySelectorAll('.bar.c .lb b')) {
    const over = () => b.scrollWidth > b.clientWidth + 0.5;
    let f = parseFloat(getComputedStyle(b).fontSize);
    while (over() && f > MIN) { f -= 1; b.style.fontSize = f + 'px'; }
    // سطران بكتلةٍ عاديّة لا -webkit-box (الأخيرُ يكسر عزلَ <bdi> فيطلع «%10» بدل «10%» — قِيس بالرسم)
    if (over()) { b.style.whiteSpace = 'normal'; b.style.lineHeight = '1.2'; b.style.maxHeight = (2.4 * f + 1) + 'px'; out.push('سطرين'); }
    else if (f < 22) out.push(f + 'px');
  }
  return out;
}"""
INSPECT_JS = """(H) => {
  const W = document.documentElement.clientWidth, out = [];
  const nm = (e) => '«' + (e.textContent || '').replace(/\\s+/g, ' ').trim().slice(0, 34) + '»';
  if (document.body.scrollHeight > H + 1) out.push('الصفحة أطول من المقاس بـ' + (document.body.scrollHeight - H) + 'px');
  const h = document.querySelector('h1');
  if (h && h.scrollWidth > h.clientWidth + 1) out.push('العنوان أعرض من الصفحة بـ' + (h.scrollWidth - h.clientWidth) + 'px ' + nm(h));
  for (const e of document.querySelectorAll('body *')) {
    if (e.tagName === 'STYLE' || e.closest('h1')) continue;
    const r = e.getBoundingClientRect(); if (!r.width && !r.height) continue;
    if (r.left < -1 || r.right > W + 1) { out.push('عنصر طالع برا الصفحة ' + nm(e)); continue; }
    const c = e.closest('.card');
    if (c && c !== e) { const cr = c.getBoundingClientRect(); if (r.left < cr.left - 1 || r.right > cr.right + 1) out.push('عنصر طالع برا بطاقته ' + nm(e)); }
    const f = e.closest('.info');
    if (f && f !== e) { const fr = f.getBoundingClientRect(); if (r.left < fr.left - 1 || r.right > fr.right + 1) out.push('عنصر داخل على صورة المنتج ' + nm(e)); }
  }
  for (const c of document.querySelectorAll('.card')) if (c.scrollHeight > c.clientHeight + 2) out.push('بطاقة محتواها أطول منها ' + nm(c.querySelector('.nm') || c));
  for (const e of document.querySelectorAll('.nm,.sz')) {
    const l = parseFloat(getComputedStyle(e).lineHeight);
    if (Math.round(e.scrollHeight / l) <= 2 && e.scrollHeight > e.clientHeight + 0.5) out.push('حروف مقصوصة من تحت (نقاط الياء) ' + nm(e));
  }
  for (const e of document.querySelectorAll('.sub,.subt')) if (getComputedStyle(e).overflow !== 'visible' && e.scrollHeight > e.clientHeight + 0.5) out.push('حروف مقصوصة من تحت ' + nm(e));
  // ✂️ WP-1226: اسمُ منتجٍ ما دخل مكانه حتى بعد تصغير خطّه (NAME_FIT_JS) ⇒ كان بيطلع بنقاط «…» — عيبٌ يوقف الصفحة
  for (const e of document.querySelectorAll('.nm')) {
    const l = parseFloat(getComputedStyle(e).lineHeight) || 1;
    if (e.scrollHeight > e.clientHeight + l * 0.5 || e.scrollWidth > e.clientWidth + 1) out.push('اسم منتج مقصوص بنقاط ' + nm(e));
  }
  return [...new Set(out)];
}"""


# 🧮 ═══ WP-1870 — «احسبها صح… وفّر صح» (sz1): قسمان (الصغيرة أوفر · الكبيرة أوفر)، والأوفرُ بصورته وشريطه الأخضر ═══
CSS_SZ = """
@font-face{font-family:Plex;src:url('%s');font-weight:400}
@font-face{font-family:Plex;src:url('%s');font-weight:700}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:%dpx;height:%dpx;overflow:hidden}
body{background:#eef1f6;font-family:Plex,sans-serif;color:#18233a;padding:18px 22px 12px;display:flex;flex-direction:column}
.top{display:flex;justify-content:space-between;align-items:center}
.logo{font-size:26px;font-weight:700} .logo b{color:#e8590c;margin-left:8px}
.pill{background:#e8590c;color:#fff;border-radius:40px;padding:3px 24px;font-size:25px;font-weight:700}
h1{font-size:54px;font-weight:700;line-height:1.3;text-align:center;margin:-10px 0 4px;white-space:nowrap} h1 .g{color:#13795b}
.sec{flex:1;min-height:0;display:flex;flex-direction:column;margin-bottom:10px}
.bar{border-radius:14px;color:#fff;font-size:33px;font-weight:700;line-height:1.3;text-align:center;padding:0 0 4px;margin-bottom:8px}
.s .bar{background:#1f4e8c} .b .bar{background:#b4470a}
.row{flex:1;min-height:0;display:grid;gap:12px}
.card{background:#fff;border:2px solid #d6dce8;border-radius:22px;overflow:hidden;display:flex;flex-direction:column;min-height:0;min-width:0;text-align:center}
.pic{flex:1;min-height:0;margin:10px 10px 4px;display:flex;align-items:center;justify-content:center}
.pic img{width:100%%;height:100%%;object-fit:contain;display:block}
.nm{font-size:27px;font-weight:700;line-height:1.45;white-space:nowrap;overflow:hidden;margin:0 8px}
.no{font-size:22px;line-height:1.3;white-space:nowrap;color:#8a3b3b;margin:0 8px;padding-bottom:6px}
.ok{background:#13795b;color:#fff;padding:3px 6px 8px}
.ok .t{font-size:28px;font-weight:700;line-height:1.25;white-space:nowrap} .ok .u{font-size:25px;line-height:1.1;white-space:nowrap} .ok b{font-size:42px;margin:0 4px}
.foot{display:flex;justify-content:space-between;font-size:21px;color:#55607a} .foot b{color:#18233a}
""" % (F400, F700, W, H)
SZ_FIT_JS = """() => { for (const e of document.querySelectorAll('.no,.ok .t,.ok .u')) {
  let s = parseFloat(getComputedStyle(e).fontSize); const lo = s * 0.72;
  while (e.scrollWidth > e.clientWidth + 1 && s > lo) { s -= 1; e.style.fontSize = s + 'px'; } } }"""
# السطرُ اللي ما دخل حتى بعد التصغير ⇒ عيبٌ يوقف الصفحة (سعرٌ مقصوص = مقارنةٌ غلط)
SZ_OVER_JS = """() => [...document.querySelectorAll('.no,.ok .t,.ok .u')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => 'سطر السعر أعرض من بطاقته «' + e.textContent.trim().slice(0, 34) + '»')"""


def size_html(it, pg):
    e = lambda x: html.escape(str(x or ""))
    out = ""
    for side, title in (("s", "📉 الصغيرة أوفر"), ("b", "📈 الكبيرة أوفر")):   # نفسُ ترتيب القائمة ⇒ رقمُ البطاقة = رقمُ المنتج عند الخادم
        ps = [p for p in pg["items"] if p.get("side") == side]
        if not ps: continue
        out += '<div class="sec %s"><div class="bar">%s</div><div class="row" style="grid-template-columns:repeat(%d,minmax(0,1fr))">' % (side, title, len(ps))
        for p in ps:
            out += ('<div class="card" data-pf="%s"><div class="pic">%s</div><div class="nm">%s</div><div class="no">✗ %s · %s</div>'
                    '<div class="ok"><div class="t">✓ %s</div><div class="u">%s<b><bdi>%s</bdi></b>%s</div></div></div>') % (
                    p.get("pf", 1), '<img src="%s">' % e(p["img"]) if p.get("img") else "", e(p["name"]), e(p["lose"]), e(p["lose_u"]), e(p["win"]), e(p["the"]), e(p["v"]), e(p["cur"]))
        out += "</div></div>"
    a, _, b = str(it.get("hl") or "").partition("… ")
    return ('<!doctype html><html dir="rtl" lang="ar"><head><meta charset="utf-8"><style>' + CSS_SZ + '</style></head><body><div class="top"><div class="logo"><b>●</b>العروض أول بأول</div><div class="pill">'
            + e(it.get("store")) + '</div></div><h1>' + e(a) + '… <span class="g">' + e(b) + '</span></h1>' + out + '<div class="foot"><span>' + e(it.get("foot"))
            + '</span><b><bdi dir="ltr">@awalbawal_sa</bdi></b></div></body></html>')


# 🆚 ═══ WP-1951 — المقارنة اليومية (vs1): عمودٌ لكلِّ منتج (لمين · صورة · اسم · سعر) وتحته صفوفٌ متقابلة ═══
CSS_VS = """
@font-face{font-family:Plex;src:url('%s');font-weight:400}
@font-face{font-family:Plex;src:url('%s');font-weight:700}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:%dpx;height:%dpx;overflow:hidden}
body{background:#15132b;font-family:Plex,sans-serif;color:#fff;padding:20px 20px 14px;display:flex;flex-direction:column}
.top{display:flex;justify-content:space-between;align-items:center;font-size:27px;font-weight:700}
.top b{color:#9be15d;margin-left:8px}.pill{background:#9be15d;color:#15132b;border-radius:40px;padding:3px 24px;font-size:25px}
h1{font-size:60px;line-height:1.35;text-align:center;white-space:nowrap}h1 .g{color:#9be15d}
.sub{text-align:center;font-size:30px;line-height:1.4;color:#cfcbea;margin:4px 0 12px}
.gr{display:grid;gap:12px;flex:1;min-height:0;margin-bottom:10px}
.card{background:#fff;border-radius:22px;overflow:hidden;color:#15132b;display:flex;flex-direction:column;text-align:center;min-width:0;min-height:0}
.us{background:#efedfb;border-top:10px solid #9be15d;height:104px;flex:none;display:flex;align-items:center;justify-content:center;font-size:31px;font-weight:700;line-height:1.3;padding:0 10px;text-wrap:balance}
.card:nth-child(2) .us{border-color:#5b8def}.card:nth-child(3) .us{border-color:#a06be0}
.pic{flex:none;height:400px;margin:10px 12px 4px;display:flex;align-items:center;justify-content:center}
.pic img{width:100%%;height:100%%;object-fit:contain;display:block}
.nm{flex:none;height:92px;font-size:34px;font-weight:700;line-height:46px;overflow:hidden;margin:0 8px;display:flex;align-items:center;justify-content:center;text-wrap:balance}
.pz{flex:none;font-size:30px;font-weight:700;line-height:1.1;padding-bottom:10px;white-space:nowrap}.pz b{font-size:70px;color:#4b2fd0}
.r{flex:1;min-height:80px;border-top:2px solid #e3e0f3;display:flex;flex-direction:column;justify-content:center;padding:0 6px}
.r i{font-style:normal;font-size:23px;line-height:1.3;color:#5b5680;white-space:nowrap}.r span{font-size:32px;font-weight:700;line-height:1.35;white-space:nowrap}
.r .yes{color:#13795b}.r .no{color:#b3261e}.r .none{color:#77728f;font-weight:400;font-size:27px}
.few .r i{font-size:28px}.few .r span{font-size:40px}.few .r .none{font-size:32px}
.ft{display:flex;justify-content:space-between;font-size:24px;color:#cfcbea}
""" % (F400, F700, W, H)
VS_FIT_JS = """() => { for (const e of document.querySelectorAll('.r i,.r span,.pz')) {
  let s = parseFloat(getComputedStyle(e).fontSize); const lo = s * 0.72;
  while (e.scrollWidth > e.clientWidth + 1 && s > lo) { s -= 1; e.style.fontSize = s + 'px'; } } }"""
# قيمةٌ أو «لمين» ما دخلت مكانها ⇒ عيبٌ يوقف الصفحة (مقارنةٌ مقصوصة = معلومةٌ ناقصة)
VS_OVER_JS = """() => [...document.querySelectorAll('.r i,.r span,.pz,.us')].filter(e => e.scrollWidth > e.clientWidth + 1 || (e.className === 'us' && e.scrollHeight > e.clientHeight + 1)).map(e => 'سطر المقارنة أكبر من مكانه «' + e.textContent.trim().slice(0, 34) + '»')"""


def vs_html(it, pg):
    e = lambda x: html.escape(str(x or ""))
    show = {"yes": "✓ موجود", "no": "✕ بدون", "none": "ما انذكر"}
    cols = ""
    for p in pg["items"]:
        rows = "".join('<div class="r"><i>%s</i><span class="%s"><bdi dir="rtl">%s</bdi></span></div>' % (e(l), e(c["k"]), e(show.get(c["k"], c["v"]))) for l, c in zip(it["labels"], p["cells"]))
        cols += ('<div class="card" data-pf="%s"><div class="us">%s</div><div class="pic">%s</div><div class="nm"><bdi>%s</bdi></div><div class="pz"><b>%s</b> ريال</div>%s</div>') % (
                 p.get("pf", 1), e(p["fit"]), '<img src="%s">' % e(p["img"]) if p.get("img") else "", e(p["name"]), e(p["price"]), rows)
    a, _, b = str(it.get("hl") or "").partition("… ")
    return ('<!doctype html><html dir="rtl" lang="ar"><head><meta charset="utf-8"><style>' + CSS_VS + '</style></head><body><div class="top"><div><b>●</b>العروض أول بأول</div><div class="pill">' + e(it.get("store"))
            + '</div></div><h1>' + e(a) + ' <span class="g">' + e(b) + '</span></h1><div class="sub">' + e(it.get("sub")) + '</div><div class="gr%s" style="grid-template-columns:repeat(%d,minmax(0,1fr))">' % (" few" if len(it["labels"]) < 4 else "", len(pg["items"]))
            + cols + '</div><div class="ft"><span>' + e(it.get("foot")) + '</span><b><bdi dir="ltr">@awalbawal_sa</bdi></b></div></body></html>')


def render_az(it, scale=2):
    """كلُّ صفحة ⇒ JPEG 2160×2700 بالضبط. يعيد [(page, jpg, broken_imgs, issues, small)] — issues قائمةُ عيوبٍ بالعربي (WP-973)، فاضيةٌ = سليمة
    · small أرقامُ بطاقات المنتجات الصغيرة فعلًا (WP-1208)."""
    from playwright.sync_api import sync_playwright
    from PIL import Image
    out = []
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pgw = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=scale, user_agent=IMG_UA)   # 🖼️ WP-1210 (أ): لا «HeadlessChrome»
        guide = it.get("layout") in GD_CSS   # 📗 WP-1207: gd1 (علي إكسبريس) · gd2 (أمازون) — بطاقةُ الدليل نفسُها
        mx = it.get("layout") == "mx1"   # 🖼️ WP-1005: بطاقةُ المخلوطة — شعاراتٌ لا صورُ منتجات
        sz = it.get("layout") == "sz1"   # 🧮 WP-1870: «احسبها صح»
        vs = it.get("layout") == "vs1"   # 🆚 WP-1951: المقارنة اليومية
        so = it.get("layout") == "so1"   # 🖼️ WP-1315: متجرُ اليوم بعروضه — بلا صور
        if guide: prep_guide_imgs(it)   # 🖼️ WP-991: أنظفُ صورةٍ من معرض كلِّ موديل
        elif mx: prep_mx_logos(it)      # 🏷️ WP-1005: الشعاراتُ مقصوصةُ الحواف · الأيقوناتُ الصغيرة تُتخطّى
        elif so:
            prep_offer_imgs(it)    # 🖼️ WP-1315: فحصُ الكتابة (لا بنرات) ثمّ قصُّ الصبح نفسُه
            it["_text"] = so_all_noimg(it)   # 🖼️ WP-1569: ما بقي ولا صورة ⇒ أشرطةٌ نصّيّة بأيقوناتها
            if it["_text"]: print("   📝 ما بقي ولا صورة عرض ⇒ التخطيط النصّي (أيقونة + اسم + عرض كبير)")
        elif it.get("layout") == "ae1": prep_ae_imgs(it)   # 🖼️🧽 WP-1445: صورةٌ بلا بنر من معرض المنتج ثمّ قصُّ الصبح نفسُه
        else: prep_card_imgs(it)   # 🖼️ WP-1004: حوافُّ صور التجميعات مقصوصة · 🖼️ WP-1363: والمرافقُ (cp1) معها — كانت مستثناة فنزلت صورُها صغيرة
        for pg in it.get("pages") or []:
            path = os.path.join(HERE, "_azcard_%d.html" % pg["page"])
            # ➕ WP-995: بطاقةُ المرافق بقالبها (cp1)
            html_ = mix_html(it, pg) if mx else ((so_text_html(it, pg) if it.get("_text") else offers_html(it, pg)) if so else (comp_html(it, pg) if it.get("layout") == "cp1" else (guide_html(it, pg) if guide else page_html(it, pg))))
            if sz: html_ = size_html(it, pg)   # 🧮 WP-1870
            if vs: html_ = vs_html(it, pg)   # 🆚 WP-1951
            open(path, "w", encoding="utf-8").write(html_)
            pgw.goto("file://" + path, wait_until="networkidle", timeout=60000)
            pgw.wait_for_timeout(700)
            if mx:
                lg = pgw.evaluate(MX_LOGO_JS, MX_LOGO_MIN)
                print("   🏷️ صفحة", pg["page"], "⇐ الشعارات", lg["drawn"], "من", lg["all"], "· الباقي بالحرف")
                fit = pgw.evaluate(MX_BAR_FIT_JS, MX_BAR_MIN)   # 🧺 WP-1095
                if fit: print("   🔡 صفحة", pg["page"], "⇐ سطر العرض فوق الكود صغُر:", " · ".join(fit))
            broken = pgw.evaluate("[...document.images].filter(i=>!i.complete||!i.naturalWidth).length")
            pgw.evaluate(FIT_JS, FIT_MIN)
            lp = None
            if not guide and it.get("layout") not in ("cp1", "mx1") and not sz and not vs and not (so and it.get("_text")):   # 🖼️ WP-1569: النصّيُّ بلا صور ⇒ لا «فوق أو جنب» ولا «صورة صغيرة»
                lp = pgw.evaluate(LAYOUT_PICK_JS)
                print("   📐 صفحة", pg["page"], "⇐ الصورة", "جنب" if lp["mode"] == "ph" else "فوق", ("· تضييق " + lp["t"]) if lp["t"] else "", "· مساحة المنتج: فوق", lp["pv"], "· جنب", lp["ph"], "· أصغر بطاقة", lp["min"])
            pgw.evaluate(CARDS_FIT_JS)
            nf = pgw.evaluate(NAME_FIT_JS, NAME_FIT_MIN)   # ✂️ WP-1226: الاسمُ يصغر لين يدخل — لا «…»
            if sz or vs: pgw.evaluate(SZ_FIT_JS if sz else VS_FIT_JS)   # 🧮 · 🆚 سطرُ السعر يصغر لين يدخل
            if nf: print("   🔡 صفحة", pg["page"], "⇐ أسماء صغُر خطّها:", " · ".join(nf))
            over = pgw.evaluate(INSPECT_JS, H)
            # 🖼️ WP-1004: حارسُ «صورة صغيرة» ⇒ عيبٌ يوقف الصفحة · 🖼️ WP-1015: يُقاس بعد التضييق (ما يراه القارئ) وبالمساحة **والامتلاء** معًا
            small = []   # 🖼️ WP-1208: أرقامُ البطاقات (بترتيب منتجات الصفحة) اللي منتجُها صغيرٌ فعلًا — الخادمُ يبدّلها
            if sz or vs: over = list(over) + pgw.evaluate(SZ_OVER_JS if sz else VS_OVER_JS)
            if lp or it.get("layout") == "cp1" or sz or vs:   # 🖼️ WP-1363: بطاقةُ المرافق يحرسها «صورة صغيرة» كالتجميعات (كانت بلا حارس)
                for x in pic_small(pgw.evaluate(PIC_FILL_JS)):
                    over = list(over) + [x["why"]]; small.append(x["i"])
            # 🖼️ WP-1210 (ب): صورةٌ ما نزلت ⇒ عيبٌ يوقف الصفحة ورقمُ بطاقتها مع «الصغيرة» (الخادمُ يبدّلها بنفس الباب)
            bidx, bwhy = pic_broken(pgw.evaluate(BROKEN_JS))
            if bwhy: over = list(over) + bwhy
            for i in bidx:
                if i not in small: small.append(i)
            pg["_broken_at"] = list(bidx)   # 🖼️ WP-1520: أيُّ «الصغيرة» صورتُها فاضية أو ما نزلت — الخادمُ يكتب السببَ الصحيح لا «صغيرة»
            # 🖼️🧽 WP-1445: منتجُ ae1 اللي ما له صورةٌ بلا بنر ⇒ عيبٌ يوقف الصفحة ورقمُ بطاقته مع «الصغيرة» (الخادمُ يبدّله) + `_banner_at` (السببُ الصحيح)
            pg["_banner_at"] = []
            for i, p in enumerate(pg.get("items") or []):
                if p.get("_banner"):
                    over = list(over) + ["صورة «%s» بنر بكتابة (%s) — ما لقيت في معرضه صورة بلا بنر" % (str(p.get("name") or "")[:30], p["_banner"])]
                    if i not in small: small.append(i)
                    pg["_banner_at"].append(i)
            png = pgw.screenshot(clip={"x": 0, "y": 0, "width": W, "height": H})
            im = Image.open(io.BytesIO(png)).convert("RGB")
            assert im.size == (W * scale, H * scale), im.size
            for q in (86, 80, 72, 64):
                buf = io.BytesIO(); im.save(buf, "JPEG", quality=q, optimize=True)
                if buf.tell() <= 1150000: break
            out.append((pg["page"], buf.getvalue(), broken, over, small))
        b.close()
    return out
