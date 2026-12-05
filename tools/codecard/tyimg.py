#!/usr/bin/env python3
# 🖼️ ═══ WP-1367 (قوله 2026-12-05 «١» على D-646) — مرجعُ صورة المنتج الواحد لمصانع ترينديول (tcpack · tclead · tbcard) ═══
#   القياس 5/12 من الحي (3–5/12): tclead 3 من 6 · tcpack 2 من 3 · tbcard 6 من 6 صورُها صغيرة. السببان المقيسان:
#   ① القصُّ القديم (img_uri) يقصّ بمربّع «كل ما يختلف عن لون الزاوية» ⇒ أيُّ شي على الحافة (أرضية · ظل · شعار · نصّ) يخلّي
#      الصورة كاملة تقريبًا (محدد شفاه: المنتج 21% من المقصوص · تنورة 38% · ليغو 44%) — وtbcard ما يقصّ أصلًا.
#   ② أماكن الصور مثبّتة صغيرة (tbcard 150×215 من 1080 · tcpack 165 من بطاقة 454).
#   هنا: خلفيّةٌ من وسيط إطار الصورة (لا بكسل الزاوية) · قناعٌ على شبكةٍ خشنة · تُرمى البقعُ الصغيرة المنفصلة (نصّ · شعار · نقطة)
#   ويُقصّ على مربّع ما بقي بهامشٍ صغير. والحارسُ (FILL_JS · small) يقيس في الصفحة المرسومة نفسِها — نفسُ معيار WP-1208/1363:
#   المنتجُ يملأ 90% من مكانه (طولًا أو عرضًا) و60% من بطاقته. نقيّة إلّا uri.
import base64, io

GRID = 96          # دقّةُ الشبكة الخشنة للقناع (أطولُ ضلع)
THR = 26           # فرقُ اللون عن الخلفيّة اللي يعدّ «منتج»
KEEP = 0.08        # بقعةٌ أصغر من 8% من أكبر بقعة ⇒ ضجيج (نصّ · شعار · نقطة) تُرمى
PAD = 0.03         # هامشٌ حول المقصوص
PIC_BOX = 0.90     # أقلُّ ما يملؤه المنتجُ من مكانه (= azcard.PIC_BOX · WP-1208)
CARD_MIN = 0.60    # وأقلُّ ما يملؤه من بطاقته (= mcard · WP-1363)


def _bg(px, w, h):
    """وسيطُ ألوان إطار الصورة (صفّان من كلِّ حافة) — أثبت من بكسل الزاوية (ظلّ · شعار في الزاوية)."""
    edge = [px[x, y] for x in range(w) for y in (0, 1, h - 2, h - 1)] + [px[x, y] for y in range(h) for x in (0, 1, w - 2, w - 1)]
    return tuple(sorted(c[i] for c in edge)[len(edge) // 2] for i in range(3))


def mask_box(im):
    """⇒ (x0, y0, x1, y1) نسبًا من 0 إلى 1 لمربّع المنتج بعد رمي البقع الصغيرة · أو None (صورةٌ فاضية)."""
    from PIL import Image
    rgb = im.convert("RGB")
    W0, H0 = rgb.size
    k = GRID / float(max(W0, H0))
    sm = rgb.resize((max(1, int(W0 * k)), max(1, int(H0 * k))), Image.BILINEAR)
    w, h = sm.size
    px = sm.load()
    bg = _bg(px, w, h)
    on = [[max(abs(px[x, y][i] - bg[i]) for i in range(3)) > THR for x in range(w)] for y in range(h)]
    seen = [[False] * w for _ in range(h)]
    blobs = []
    for y in range(h):
        for x in range(w):
            if not on[y][x] or seen[y][x]: continue
            st, n, bx = [(x, y)], 0, [x, y, x, y]
            seen[y][x] = True
            while st:
                cx, cy = st.pop(); n += 1
                bx[0], bx[1], bx[2], bx[3] = min(bx[0], cx), min(bx[1], cy), max(bx[2], cx), max(bx[3], cy)
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1), (cx + 1, cy + 1), (cx - 1, cy - 1), (cx + 1, cy - 1), (cx - 1, cy + 1)):
                    if 0 <= nx < w and 0 <= ny < h and on[ny][nx] and not seen[ny][nx]:
                        seen[ny][nx] = True; st.append((nx, ny))
            blobs.append((n, bx))
    if not blobs: return None
    big = max(b[0] for b in blobs)
    keep = [b[1] for b in blobs if b[0] >= big * KEEP]
    x0, y0 = min(b[0] for b in keep), min(b[1] for b in keep)
    x1, y1 = max(b[2] for b in keep) + 1, max(b[3] for b in keep) + 1
    return (x0 / w, y0 / h, x1 / w, y1 / h)


def trim(im):
    """صورةُ المنتج مقصوصةً على المنتج نفسه (بهامش PAD) — بلا حوافٍّ فاضية ولا نصٍّ أو شعارٍ منفصل على الحافة."""
    rgb = im.convert("RGB")
    b = mask_box(rgb)
    if not b: return rgb
    w, h = rgb.size
    x0, y0, x1, y1 = max(0, b[0] - PAD), max(0, b[1] - PAD), min(1, b[2] + PAD), min(1, b[3] + PAD)
    if (x1 - x0) > 0.985 and (y1 - y0) > 0.985: return rgb
    return rgb.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))


def uri(im, side=900):
    """PIL ⇒ data URI بعد القصّ (JPEG) · None ⇒ ""."""
    if im is None: return ""
    t = trim(im)
    t.thumbnail((side, side))
    buf = io.BytesIO(); t.save(buf, "JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


# 📏 القياسُ في الصفحة المرسومة: كلُّ صورة منتج (img[data-pf]) ⇒ كم تملأ مكانها (أبوها المباشر) وبطاقتها (أقرب [data-card])
FILL_JS = """() => [...document.querySelectorAll('img[data-p]')].map((im, i) => {
  if (!im.naturalWidth) return {i, nm: im.dataset.p, broken: true};
  const box = im.parentElement.getBoundingClientRect(), cd = (im.closest('[data-card]') || im.parentElement).getBoundingClientRect();
  const k = Math.min(box.width / im.naturalWidth, box.height / im.naturalHeight, 1e9);
  const r = im.getBoundingClientRect(), w = Math.min(r.width, im.naturalWidth * k), h = Math.min(r.height, im.naturalHeight * k);
  return {i, nm: im.dataset.p, d: +Math.max(w / box.width, h / box.height).toFixed(2), c: +Math.max(w / cd.width, h / cd.height).toFixed(2)};
})"""


def small(cards):
    """نتيجةُ FILL_JS ⇒ الصورُ الصغيرة بسببها بالعربي. نقيّة."""
    out = []
    for x in cards or []:
        if not x: continue
        if x.get("broken"): out.append({**x, "why": "صورة «%s» ما نزلت" % x.get("nm", "")}); continue
        if x.get("d", 1) < PIC_BOX:
            out.append({**x, "why": "صورة «%s» ما تملأ مكانها (%d%% — الحد %d%%)" % (x.get("nm", ""), round(x["d"] * 100), round(PIC_BOX * 100))})
        elif x.get("c", 1) < CARD_MIN:
            out.append({**x, "why": "صورة «%s» صغيرة في بطاقتها (%d%% — الحد %d%%)" % (x.get("nm", ""), round(x["c"] * 100), round(CARD_MIN * 100))})
    return out


# 🧾 ما قِيس صغيرًا في هذه التشغيلة — tyrun يكتبه آخرَ سجلّ المصنع (لا يُرفع للخادم بعد — D-653).
#   ملاحظة المراجع (WP-1367): الصورةُ object-fit:contain بعرض وطول 100% ⇒ `d` قريبٌ دائمًا من 1 بعد القصّ؛ الفاصلُ الحقيقيّ `c` (60% من البطاقة).
SMALL = []


def note(where, smalls):
    """يضيف الصور الصغيرة لتصميمٍ واحد (لا يمنع الرفع — قراره 2026-11-30 «مابي شي يطيح» Q2042) ⇒ نصوصُها بالعربي."""
    out = ["%s: %s" % (where, x["why"]) for x in (smalls or [])]
    SMALL.extend(out)
    return out
