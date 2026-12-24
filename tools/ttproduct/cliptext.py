# -*- coding: utf-8 -*-
"""🔤 WP-1773 (D-991 · Q2669) — هل على فيديو المنتج كتابة؟ (ترجمةٌ أو دعايةٌ إنجليزية/صينية محروقة فوق اللقطة)

لقطاتٌ من **نفس الجزء ونفس القصّ** اللي يظهر في المقطع (run.py) تُقرأ بـrapidocr (إنجليزي وصيني، نموذجُه داخل الحزمة).
الكتابةُ المحسوبة: سطرٌ واضح (ثقة ≥ MIN_CONF) كبيرٌ بما يُقرأ في الجوّال. شعارُ المنتج الصغير على جسمه ما يُحسب.
"""
import subprocess, os
FRAMES = 8          # لقطاتٌ موزّعة على الجزء المستعمل
MIN_CONF = 0.75     # ثقةُ القراءة
MIN_H = 0.028       # ارتفاعُ السطر من ارتفاع اللقطة — تحته شعارٌ أو رقمٌ على جهاز
MAX_SHARE = 0.25    # كتابةٌ في أكثر من ربع اللقطات ⇒ مرفوض

_ocr = None
def engine():
    global _ocr
    if _ocr is None:
        from rapidocr_onnxruntime import RapidOCR
        _ocr = RapidOCR()
    return _ocr

def ready():
    """(شغّال؟، السبب) — بلا قارئٍ ما ينزل فيديو ما انفحص."""
    try: engine(); return True, None
    except Exception as e: return False, repr(e)[:160]

def _letters(t):
    """حروفٌ تُقرأ كلامًا: ٤ لاتينية فأكثر أو حرفان صينيان فأكثر (الأرقامُ وحدها على شاشة الجهاز ما تُحسب)."""
    lat = sum(1 for c in t if c.isascii() and c.isalpha()); cjk = sum(1 for c in t if "\u4e00" <= c <= "\u9fff")
    return lat >= 4 or cjk >= 2

def frame_lines(path):
    """أسطرُ الكتابة المحسوبة في لقطة."""
    from PIL import Image
    H = Image.open(path).height
    res, _ = engine()(path)
    out = []
    for box, text, conf in res or []:
        ys = [p[1] for p in box]
        if float(conf) >= MIN_CONF and (max(ys) - min(ys)) >= MIN_H * H and _letters(str(text)): out.append(str(text))
    return out

def scan(src, tmp, start, span, crop):
    """(نظيف؟، النسبة، عيّنة) — crop قصُّ ffmpeg نفسُه اللي في الرسم."""
    for i in range(FRAMES):
        at = start + span * (i + 0.5) / FRAMES
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{at:.2f}", "-i", src, "-frames:v", "1", "-vf", crop, os.path.join(tmp, f"t{i}.png")], capture_output=True)
    fr = [os.path.join(tmp, f"t{i}.png") for i in range(FRAMES) if os.path.exists(os.path.join(tmp, f"t{i}.png"))]
    if len(fr) < FRAMES // 2: return False, 1.0, "ما انقرت لقطاتُه"
    hit = [l for l in (frame_lines(f) for f in fr) if l]
    share = len(hit) / len(fr)
    return share <= MAX_SHARE, share, (hit[0][0][:40] if hit else "")
