#!/usr/bin/env python3
# 📌🖼️ ═══ WP-1803 — صورةُ بنترست (2:3 · 1080×1620) · Q2711 ═══
#   نفسُ شكل الصور الثلاث اللي وافق عليها صالح 24/12: عنوانُ الفكرة · القطع بصورٍ كبيرة · كودُ كلِّ قطعة جنبها · شريطٌ تحت.
#   لا رابطَ ولا كودَ مكتوبٌ هنا: كلُّ ما يُرسم من الخادم (/api/pinterest/card/todo). ولا سعر: الصورةُ تعيش شهور.
#   صورةُ منتجٍ ما نزلت · نصٌّ طالع · صورةٌ صغيرة في مكانها ⇒ سببٌ يرجع للخادم فتُستبعد القطعة وتتجهّز غيرُها.
import html, io, os
try:   # 🔢 WP-1355: «لا عدد لما في المنشور» قبل أيِّ رسم
    import nocount
except ImportError:
    import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import nocount
nocount.install()

HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda w: "file://" + os.path.join(HERE, "fonts", "plexfull-%d.ttf" % w)
E = lambda s: html.escape(str(s if s is not None else ""))
W, H, SCALE = 1080, 1620, 1.5
MIN_SIDE = 380          # أصغرُ ضلعٍ مقبول لصورة المنتج (تُكبَّر ⇒ تبهت)
CROP_MAX = 0.36         # صورةُ مكانٍ (لايف ستايل) تُقصّ لتملأ مربّعها إذا ما راح منها أكثر من هذا — وإلّا تنزل كاملة على لونها
MOODS = {               # خلفيّةُ الصورة · لونُ النصّ · لونُ الكود
    "cream": ("linear-gradient(170deg,#f6efe4,#eaddca)", "#2a2420", "#8a5a2b"),
    "sand": ("linear-gradient(170deg,#f3ebe1,#e3d3c1)", "#2a2420", "#8a5a2b"),
    "sage": ("linear-gradient(170deg,#f0f3ec,#dbe3d4)", "#23302a", "#4c6b4f"),
    "warm": ("linear-gradient(170deg,#f5e6d8,#e6c9b0)", "#33211a", "#9a4f22"),
    "night": ("linear-gradient(170deg,#2f3340,#1c1f29)", "#f7efe0", "#8a5a2b"),
}
CSS = """
@font-face{font-family:Plex;src:url('%s');font-weight:400}
@font-face{font-family:Plex;src:url('%s');font-weight:700}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1620px;overflow:hidden}
body{font-family:Plex,sans-serif;padding:38px 40px 22px;display:flex;flex-direction:column}
h1{text-align:center;font-weight:700;font-size:80px;line-height:1.15;white-space:nowrap}
.sub{text-align:center;font-size:36px;opacity:.78;margin:4px 0 24px;white-space:nowrap}
.area{flex:1;min-height:0;display:flex;flex-direction:column;gap:18px}
.row{display:flex;gap:18px;min-height:0}
.t{position:relative;border-radius:30px;overflow:hidden;box-shadow:0 10px 26px rgba(40,28,18,.14);min-width:0;min-height:0}
.t img{position:absolute;inset:0;width:100%%;height:100%%;display:block}
.cover img{object-fit:cover} .whole img{inset:4%%;width:92%%;height:92%%;object-fit:contain}
.lb{flex:1;min-width:0;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;gap:18px;padding:0 8px}
.nm{font-size:40px;font-weight:700;line-height:1.35}
.cap{font-size:25px;opacity:.7;margin-bottom:-12px}
.cd{direction:ltr;background:#fff;border-radius:22px;padding:8px 22px;font-size:44px;font-weight:700;letter-spacing:2px;box-shadow:0 5px 16px rgba(0,0,0,.12)}
.tag{position:absolute;left:16px;right:16px;bottom:16px;background:rgba(255,255,255,.96);color:#2a2420;border-radius:24px;padding:8px 14px 10px;text-align:center;box-shadow:0 5px 16px rgba(0,0,0,.16)}
.tag .n{font-size:29px;font-weight:700;line-height:1.3} .tag .c{direction:ltr;font-size:38px;font-weight:700;letter-spacing:2px;line-height:1.15}
.bar{margin-top:24px;height:92px;flex:none;background:#2a2420;color:#fff;border-radius:50px;display:flex;align-items:center;justify-content:space-between;padding:0 16px;font-size:33px;font-weight:700;white-space:nowrap}
.bar span{padding-right:24px} .bar i{font-style:normal;background:#e2bd55;color:#2a2420;border-radius:40px;height:64px;padding:0 32px;display:flex;align-items:center}
.bar i.k{direction:ltr;font-size:42px;letter-spacing:2px} .bar i.g{font-size:29px}
.night .bar{background:#f7efe0;color:#1c1f29}
.br{text-align:center;font-size:27px;opacity:.72;margin-top:14px;flex:none;white-space:nowrap}
""" % (F(400), F(700))


def fit_mode(im, bw, bh):
    """⇒ (طريقةُ الملء، لونُ المربّع). استوديو (خلفيّةٌ وحدة والمنتجُ وسطها) ⇒ كاملًا على لونه · صورةُ مكان ⇒ تملأ المربّع."""
    import tyimg
    rgb = im.convert("RGB"); w, h = rgb.size
    b = tyimg.mask_box(rgb)
    sm = rgb.resize((64, 64)); px = sm.load()
    bg = tyimg._bg(px, 64, 64)
    edge = [px[i, j] for i in range(64) for j in (0, 63)] + [px[j, i] for i in range(64) for j in (0, 63)]
    flat = sum(max(abs(p[k] - bg[k]) for k in range(3)) <= tyimg.THR for p in edge) / len(edge)
    studio = b is not None and flat > 0.86
    r, R = w / h, bw / bh
    lost = 1 - (min(r, R) / max(r, R))
    return ("whole" if studio or lost > CROP_MAX else "cover"), "rgb(%d,%d,%d)" % bg, studio


def unband(im):
    """✂️ WP-1927: يشيل الشريطين الفاضيين اللي يضيفهم المتجر فوق وتحت (أو يمين ويسار) عشان يطوّل الصورة.
    شريطٌ = صفوفٌ لونُها واحد في الطرفين بنفس السماكة، وبعدها حدٌّ حادّ على عرض الصورة. خلفيّةُ استوديو (بلا حدّ) ما تنلمس."""
    rgb = im.convert("RGB"); n = 200
    def band(sm, rev):
        px = sm.load(); row = lambda y: [px[x, n - 1 - y if rev else y] for x in range(n)]
        c = row(0)[n // 2]; near = lambda p, t: max(abs(p[k] - c[k]) for k in range(3)) <= t
        y = 0
        while y < n // 3 and all(near(p, 8) for p in row(y)): y += 1
        if y < 3 or y >= n // 3: return y if y < 3 else 0, 0.0
        return y, sum(not near(p, 12) for p in row(min(y + 1, n - 1))) / n      # y+1: الصفُّ اللي على الحدّ مخلوطٌ من التصغير
    for axis in (0, 1):
        sm = (rgb if axis == 0 else rgb.transpose(5)).resize((n, n))             # 5 = TRANSPOSE: الأعمدة تصير صفوف
        (a, ea), (b, eb) = band(sm, False), band(sm, True)
        if a >= 3 and b >= 3 and abs(a - b) <= 3 and max(ea, eb) >= 0.9 and min(ea, eb) >= 0.3:
            w, h = rgb.size; L = h if axis == 0 else w
            p, q = int((a + 1) * L / n), L - int((b + 1) * L / n)
            rgb = rgb.crop((0, p, w, q) if axis == 0 else (p, 0, q, h))
    return rgb


def data_uri(im, side=1500):
    import base64
    t = im.convert("RGB"); t.thumbnail((side, side))
    buf = io.BytesIO(); t.save(buf, "JPEG", quality=90)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def tile(im, name, bw, bh, tag="", style=""):
    import tyimg
    mode, bg, studio = fit_mode(im, bw, bh)
    pic = tyimg.trim(im) if studio else im
    return '<div class="t %s" data-card style="width:%dpx;height:%dpx;flex:none;background:%s;%s"><img data-p="%s" src="%s">%s</div>' % (
        mode, bw, bh, bg, style, E(name), data_uri(pic), tag)


def page_html(it, ims):
    bg, ink, acc = MOODS.get(it.get("mood"), MOODS["cream"])
    L = it.get("items") or []
    label = lambda p: '<div class="lb"><div class="nm">%s</div>%s</div>' % (E(p["name"]), (
        '<div class="cap">كود القطعة</div><div class="cd" style="color:%s">%s</div>' % (acc, E(p["code"]))) if p.get("code") else "")
    tag = lambda p: '<div class="tag"><div class="n">%s</div>%s</div>' % (E(p["name"]), ('<div class="c" style="color:%s">%s</div>' % (acc, E(p["code"]))) if p.get("code") else "")
    if len(L) == 1:
        body = tile(ims[0], L[0]["name"], 1000, 1215, tag(L[0]))
    elif len(L) == 2:
        body = '<div class="row">%s%s</div><div class="row">%s%s</div>' % (
            tile(ims[0], L[0]["name"], 650, 598), label(L[0]), label(L[1]), tile(ims[1], L[1]["name"], 650, 598))
    else:
        body = '<div class="row">%s%s</div><div class="row">%s%s</div>' % (
            tile(ims[0], L[0]["name"], 650, 632), label(L[0]), tile(ims[1], L[1]["name"], 491, 565, tag(L[1])), tile(ims[2], L[2]["name"], 491, 565, tag(L[2])))
    b = it.get("bar") or {}
    chip = '<i class="k">%s</i>' % E(b["code"]) if b.get("code") else '<i class="g">%s</i>' % E(b["go"]) if b.get("go") else ""
    return ('<!doctype html><html dir="rtl" lang="ar"><head><meta charset="utf-8"><style>%s</style></head><body class="%s" style="background:%s;color:%s">'
            '<h1>%s</h1><div class="sub">%s</div><div class="area">%s</div><div class="bar"%s><span>%s</span>%s</div><div class="br">%s</div></body></html>') % (
        CSS, E(it.get("mood")), bg, ink, E(it.get("head")), E(it.get("sub")), body, "" if chip else ' style="justify-content:center"', E(b.get("text")), chip, E(it.get("foot")))


# 💡 ═══ WP-1944 — شكلا الأفكار (Q2927 «نشيل القوائم») ═══ scene: الصورةُ تملأ والعنوانُ فوقها · steps: صورةٌ وتحتها خطوات.
#   نفسُ المحاكاة اللي شافها 28/12. القطعةُ وحدة ورابطُها يفتحها، فلا كودَ ولا اسمَ على الصورة. أرقامُ الخطوات من CSS (مو عددَ ما في المنشور).
UPSCALE = 2.0           # أكثرُ تكبيرٍ مقبول للصورة (أكثر ⇒ تبهت)
STEP_PIC = (1080, 985)  # مكانُ الصورة في «خطوات» — آخرُه تحت البطاقة
STEP_SEEN = 930
CSS_IDEA = """
@font-face{font-family:Plex;src:url('%s');font-weight:400}
@font-face{font-family:Plex;src:url('%s');font-weight:700}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1620px;overflow:hidden}
body{font-family:Plex,sans-serif;position:relative}
.pic{position:absolute;top:0;left:0;width:1080px;overflow:hidden}
.pic img{width:100%%;height:100%%;display:block;object-fit:cover}
.pic.whole{padding:26px} .pic.whole img{object-fit:contain}
.br{position:absolute;bottom:30px;left:40px;right:40px;text-align:center;font-size:30px;font-weight:700;opacity:.8;white-space:nowrap}
.g{position:absolute;inset:0;background:linear-gradient(#1b0f08e6,#1b0f08b0 17%%,#1b0f0800 38%%,#1b0f0800 84%%,#1b0f08b8)}
.top{position:absolute;top:66px;left:36px;right:36px;text-align:center;color:#fff4df;text-shadow:0 4px 20px rgba(0,0,0,.55)}
.top h1{font-size:98px;line-height:1.2} .top .sub{font-size:44px;line-height:1.35;margin-top:26px}
.scene .br{color:#fff4df}
.k{position:absolute;bottom:92px;left:44px;right:44px;background:#fff;border-radius:36px;padding:30px 46px 20px;box-shadow:0 12px 34px rgba(35,48,42,.16);color:#23302a;counter-reset:s}
.k h1{font-size:74px;line-height:1.25;text-align:center;margin-bottom:14px}
.s{display:flex;gap:26px;align-items:center;padding:16px 0;border-top:2px solid #e4e2da}
.s:before{counter-increment:s;content:counter(s);flex:none;width:74px;height:74px;border-radius:50%%;background:var(--acc);color:#fff;font-size:42px;font-weight:700;display:flex;align-items:center;justify-content:center}
.s div{min-width:0;flex:1} .s b{font-size:42px;display:block;line-height:1.35;white-space:nowrap} .s span{font-size:35px;line-height:1.35;opacity:.88;display:block;white-space:nowrap}
""" % (F(400), F(700))


def idea_html(it, im):
    import tyimg
    bg, ink, acc = MOODS.get(it.get("mood"), MOODS["cream"])
    nm = E((it.get("items") or [{}])[0].get("name"))
    head = '<!doctype html><html dir="rtl" lang="ar"><head><meta charset="utf-8"><style>%s</style></head>' % CSS_IDEA
    foot = '<div class="br">%s</div></body></html>' % E(it.get("foot"))
    if it["kind"] == "scene":
        return head + ('<body class="scene" style="background:#1b0f08"><div class="pic" data-card style="height:1620px"><img data-p="%s" src="%s"></div><div class="g"></div>'
                       '<div class="top"><h1>%s</h1><div class="sub">%s</div></div>') % (nm, data_uri(im, 2400), E(it.get("head")), E(it.get("sub"))) + foot
    _, flat, studio = fit_mode(im, STEP_PIC[0], STEP_SEEN)
    pic = tyimg.trim(im) if studio else im
    rows = "".join('<div class="s"><div><b>%s</b><span>%s</span></div></div>' % (E(a), E(b)) for a, b in it.get("steps") or [])
    return head + ('<body class="steps" style="background:%s;color:%s;--acc:%s"><div class="pic%s" data-card style="height:%dpx;background:%s"><img data-p="%s" src="%s"></div>'
                   '<div class="k"><h1>%s</h1>%s</div>') % (bg, ink, acc, " whole" if studio else "", STEP_SEEN if studio else STEP_PIC[1], flat, nm, data_uri(pic, 2400), E(it.get("head")), rows) + foot


def idea_bad(it, im):
    """⇒ سببُ ردّ الصورة قبل الرسم أو None. الصورةُ تملأ مكانها، فالصغيرةُ تبهت."""
    if it["kind"] not in ("scene", "steps"): return "شكلُ فكرةٍ ما نعرفه: %s" % it["kind"]
    if it["kind"] == "steps" and len(it.get("steps") or []) != 3: return "الخطوات ناقصة"
    w, h = im.size; bw, bh = (W, H) if it["kind"] == "scene" else STEP_PIC
    if max(bw / w, bh / h) > UPSCALE: return "الصورة صغيرة على شكل الفكرة (%dx%d)" % (w, h)
    if it["kind"] == "scene":
        r, R = w / h, bw / bh
        if 1 - min(r, R) / max(r, R) > CROP_MAX: return "الصورة عريضة على مشهدٍ طويل (%dx%d)" % (w, h)
        if fit_mode(im, bw, bh)[2]: return "المنتج لحاله على خلفية وحدة، مو صورة مكان"
    return None


CHK_IDEA = """() => { const out = [], fs = (x, to) => { let f = parseFloat(getComputedStyle(x).fontSize); while (x.scrollWidth > x.clientWidth + 1 && f > to) { f -= 2; x.style.fontSize = f + 'px'; } return x.scrollWidth <= x.clientWidth + 1; };
  const lines = (x) => Math.round(x.getBoundingClientRect().height / parseFloat(getComputedStyle(x).lineHeight));
  const h = document.querySelector('h1'), sb = document.querySelector('.sub'), k = document.querySelector('.k');
  let f = parseFloat(getComputedStyle(h).fontSize); while (lines(h) > (k ? 1 : 2) && f > (k ? 54 : 74)) { f -= 2; h.style.fontSize = f + 'px'; }
  if (lines(h) > (k ? 1 : 2)) out.push('العنوان أطول من مكانه');
  if (sb && lines(sb) > 2) out.push('السطر الثاني أطول من مكانه');
  if (![...document.querySelectorAll('.s b')].every(x => fs(x, 34)) || ![...document.querySelectorAll('.s span')].every(x => fs(x, 28))) out.push('خطوة أعرض من مكانها');
  if (k && k.getBoundingClientRect().top < 820) out.push('الخطوات تغطّي الصورة');
  if (k && k.getBoundingClientRect().bottom > document.querySelector('.br').getBoundingClientRect().top) out.push('الخطوات فوق سطر الحساب');
  if (!k && document.querySelector('.top').getBoundingClientRect().bottom > 1620 * .34) out.push('العنوان نازل على الصورة');
  return out; }"""


def big(url):
    """صورةُ أمازون المخزّنة 500 ⇒ نفسُها بأكبر مقاس (للأفكار: الصورةُ تملأ)."""
    import re
    return re.sub(r"(m\.media-amazon\.com/images/I/[^.]+)\._[A-Z0-9_,]+_\.", r"\1._SL1500_.", str(url or ""))


CHK = """() => { const out = [], over = (s) => [...document.querySelectorAll(s)].some(x => x.scrollWidth > x.clientWidth + 2);
  const fs = (s, from, to) => { const x = document.querySelector(s); let f = from; while (x.scrollWidth > x.clientWidth + 2 && f > to) { f -= 2; x.style.fontSize = f + 'px'; } };
  fs('h1', 80, 54); fs('.sub', 36, 28);
  if (over('h1')) out.push('العنوان أعرض من الصورة'); if (over('.sub')) out.push('السطر الثاني أعرض من الصورة'); if (over('.bar')) out.push('الشريط أعرض من مكانه');
  if (over('.br')) out.push('سطر الحساب أعرض من مكانه');
  const f = document.querySelector('.br').getBoundingClientRect(); if (f.bottom > 1620) out.push('النص طالع تحت الصورة');
  const r = [...document.querySelectorAll('.lb,.cd,.tag')].filter(x => { const b = x.getBoundingClientRect(), p = x.parentElement.getBoundingClientRect(); return b.left < p.left - 2 || b.right > p.right + 2 || b.top < p.top - 2 || b.bottom > p.bottom + 2; });
  if (r.length) out.push('اسم أو كود طالع عن مكانه'); return out; }"""


def render_pin(it, fetch):
    """⇒ (JPEG أو None · السبب أو None · رقمُ القطعة المعيبة أو None)."""
    from playwright.sync_api import sync_playwright
    from PIL import Image
    import tyimg
    L = it.get("items") or []
    if not 1 <= len(L) <= 3: return None, "عدد القطع خارج القالب", None
    ims = []
    for i, p in enumerate(L):
        im = fetch(big(p.get("img"))) if it.get("kind") else None
        if im is None: im = fetch(p.get("img"))
        if im is None: return None, "صورة «%s» ما نزلت" % p.get("name"), i
        im = unband(im)
        if min(im.size) < MIN_SIDE: return None, "صورة «%s» صغيرة (%dx%d)" % (p.get("name"), im.size[0], im.size[1]), i
        ims.append(im)
    if it.get("kind"):
        if len(ims) != 1: return None, "الفكرة بقطعة وحدة", None
        w0 = idea_bad(it, ims[0])
        if w0: return None, w0, 0
    path = os.path.join(HERE, "_pincard.html")
    open(path, "w", encoding="utf-8").write(idea_html(it, ims[0]) if it.get("kind") else page_html(it, ims))
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        try:
            pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=SCALE)
            pg.goto("file://" + path, wait_until="networkidle", timeout=60000)
            pg.wait_for_timeout(400)
            why = pg.evaluate(CHK_IDEA if it.get("kind") else CHK)
            smalls = tyimg.small(pg.evaluate(tyimg.FILL_JS))
            png = pg.screenshot(clip={"x": 0, "y": 0, "width": W, "height": H})
        finally: b.close()
    try: os.remove(path)
    except OSError: pass
    if why: return None, " · ".join(why), None
    if smalls: return None, smalls[0]["why"], smalls[0].get("i")
    im = Image.open(io.BytesIO(png)).convert("RGB")
    if im.size != (int(W * SCALE), int(H * SCALE)): return None, "المقاس %dx%d" % im.size, None
    for q in (88, 82, 74, 66):
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=q, optimize=True)
        if buf.tell() <= 1000000: break
    return buf.getvalue(), None, None
