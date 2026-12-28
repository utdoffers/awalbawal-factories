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
        im = fetch(p.get("img"))
        if im is None: return None, "صورة «%s» ما نزلت" % p.get("name"), i
        im = unband(im)
        if min(im.size) < MIN_SIDE: return None, "صورة «%s» صغيرة (%dx%d)" % (p.get("name"), im.size[0], im.size[1]), i
        ims.append(im)
    path = os.path.join(HERE, "_pincard.html")
    open(path, "w", encoding="utf-8").write(page_html(it, ims))
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        try:
            pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=SCALE)
            pg.goto("file://" + path, wait_until="networkidle", timeout=60000)
            pg.wait_for_timeout(400)
            why = pg.evaluate(CHK)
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
