#!/usr/bin/env python3
# 🧡🖼️ ═══ WP-1859 — صورةُ عرض تيمو بأرقام لوحته اليوم ═══
# كانت صورةً جاهزةً مكتوبًا فيها «800» (WP-985)، ولوحةُ تيمو صارت 400 ⇒ المنشورُ نزل بلا صورة من 16/12.
# الحين: temu_base.jpg = صورةُ تيمو الرسمية نفسُها (الصندوقُ والشعارُ بلا تعديل) بلا كلام، والأرقامُ تُكتب هنا
# من cc/todo (`temu`) حرفًا — لا رقمَ ولا كودَ في هذا الملف. تغيّرت الأرقام ⇒ تغيّرت البصمة ⇒ تنرسم من جديد.
import os
from PIL import Image, ImageDraw, ImageFilter
import nocount; nocount.install()   # 🔢 WP-1355: «لا عدد لما في المنشور» قبل أيِّ رسم
from render import HERE, font, txt, to_jpeg

BROWN, ORANGE, WHITE = (109, 35, 0), (233, 90, 11), (255, 255, 255)
BASE_IMG = os.path.join(HERE, "temu_base.jpg")
W, H = 2160, 2700   # 4:5 ×2 (Q1112)

def runs(d, cx, y, parts, size, maxw):
    """سطرٌ من اليمين لليسار بقطعٍ ملوّنة — كلُّ قطعةٍ باتجاهٍ واحد ⇒ لا ينقلب رقم."""
    while True:
        f = font(True, size); gap = d.textlength(" ", font=f)
        ws = [d.textlength(t, font=f, direction="rtl" if r else "ltr") for t, _, r in parts]
        total = sum(ws) + gap * (len(parts) - 1)
        if total <= maxw or size <= 60: break
        size -= 4
    x = cx + total / 2
    for (t, col, r), w in zip(parts, ws):
        d.text((x, y), t, font=f, fill=col, anchor="rs", direction="rtl" if r else "ltr")
        x -= w + gap

def render_temu(it, max_b64=None):
    """it: {code, bundle, off, off_min, off_max} — كلُّها نصوصٌ/أرقامٌ من اللوحة · off_min/off_max قد يغيبان"""
    im = Image.open(BASE_IMG).convert("RGB")
    assert im.size == (W, H), "مقاسُ القالب تغيّر"
    d = ImageDraw.Draw(im); cx = W // 2
    txt(d, (cx, 285), "باقة كوبونات", True, 190, BROWN, maxw=1800)
    runs(d, cx, 520, [("بقيمة", BROWN, True), (str(it["bundle"]), ORANGE, False), ("ريال", BROWN, True)], 190, 1800)
    runs(d, cx, 715, [("وخصم", BROWN, True), (str(it["off"]) + "%", ORANGE, False), ("على أول طلب", BROWN, True)], 118, 1800)
    # شريطُ الكود
    x0, y0, x1, y1 = 420, 790, 1740, 985
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 14, x1, y1 + 14), 98, fill=70)
    im.paste(Image.new("RGB", im.size, ORANGE), (0, 0), sh.filter(ImageFilter.GaussianBlur(22)))
    d = ImageDraw.Draw(im); d.rounded_rectangle((x0, y0, x1, y1), 98, fill=(255, 102, 10))
    runs(d, cx, 920, [("اكتب الكود:", WHITE, True), (str(it["code"]), WHITE, False)], 92, 1180)
    y = 1090
    terms = []
    if it.get("off_min"): terms += [("أقل سلة", BROWN, True), (str(it["off_min"]), ORANGE, False), ("ريال", BROWN, True)]
    if it.get("off_min") and it.get("off_max"): terms += [("·", BROWN, True)]
    if it.get("off_max"): terms += [("أقصى خصم", BROWN, True), (str(it["off_max"]), ORANGE, False), ("ريال", BROWN, True)]
    if terms: runs(d, cx, y, terms, 78, 1800); y += 105
    txt(d, (cx, y), "للمستخدم الجديد في التطبيق", False, 70, ORANGE, maxw=1700)
    return to_jpeg(im, 88, max_b64)
