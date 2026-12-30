#!/usr/bin/env python3
# 🎵 WP-1937 — رسّام منشورات تيك توك من وصفةٍ (JSON): ألبوم 1080×1440 (×1.5) أو فيديو 1080×1920.
# 🎬 WP-1976: الفيديو = مقطعُ المنتج الحقيقيّ (clip.mp4) وفوقه السطرُ والسعرُ وكودُ المنتج — لا فيديو من صورٍ ثابتة.
#   python3 ttrender.py spec.json مجلّد_الصور مجلّد_الإخراج   ⇒ 1.jpg … N.jpg أو video.mp4 + sheet.jpg
# الصورُ صورُ المنتج نفسِه (لا مولَّدة). خلفيّتُها بيضاء ⇒ بطاقةٌ بيضاء كاملة المنتج · مشهد ⇒ تملأ مكانها.
import html, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "codecard", "fonts")
COLORS = ["#ffd84d", "#a9d4ff", "#ff9ec4", "#8fe0c0", "#ff8a5c", "#c9b6ff"]
INK = "#141414"
CLIP_MAX, HOOK = 22, 3.2      # أطولُ مقطعٍ بالثواني · متى يتبدّل السطر
NOON_MAX, QUIET = 21, -35     # 8.75ث × 2.4 = الجزءُ المفحوص في الشورتس · أهدأُ من كذا = همسٌ ما يستاهل ينرفع (مقيسٌ 29/12: المسموعُ -10…-23، والهمسُ -39…-51)
_EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200d\u2B00-\u2BFF]")

def T(s):
    """نصٌّ آمن: بلا إيموجي (خطُّ المصنع ما يرسمها) · السطرُ الجديد <br>."""
    s = re.sub(r"[ \t]+", " ", _EMOJI.sub("", str(s or ""))).strip()
    return html.escape(s).replace("\n", "<br>")

def money(p):
    p = round(float(p), 2)
    return str(int(p)) if p == int(p) else ("%.2f" % p)

def tag(x):
    return ("<small>من</small> " if x.get("from") else "") + money(x["price"]) + "<small>ريال</small>"

def is_white(path):
    from PIL import Image
    im = Image.open(path).convert("RGB"); w, h = im.size
    pts = [(2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3), (w // 2, 2), (2, h // 2), (w - 3, h // 2)]
    return sum(min(im.getpixel(p)) > 238 for p in pts) >= 5

def url(path): return "file://" + os.path.abspath(path)

CSS = """@font-face{font-family:P;src:url("%s");font-weight:400}@font-face{font-family:P;src:url("%s");font-weight:700}
*{box-sizing:border-box;margin:0}body{font-family:P;direction:rtl;overflow:hidden;position:relative;color:#141414}
.fit{overflow-wrap:break-word}.im{position:absolute;overflow:hidden;background:#fff}.im img{width:100%%;height:100%%;display:block}
.pr{position:absolute;background:#141414;color:#fff;font-weight:700;line-height:1;white-space:nowrap}.pr small{font-weight:400;margin-right:.22em;font-size:.48em}
""" % (url(os.path.join(FONTS, "plexfull-400.ttf")), url(os.path.join(FONTS, "plexfull-700.ttf")))
# النصُّ يصغر لين يدخل مكانه (سطورٌ وعرض) — وما دخل عند أصغر مقاسٍ ⇒ الرسمُ يوقف بسببه
FIT = """<script>window.fit=()=>{const bad=[];if(![...document.fonts].some(f=>f.status==='loaded'))bad.push('الخطُّ ما تحمّل');for(const e of document.querySelectorAll('.fit')){let s=parseFloat(getComputedStyle(e).fontSize),m=+e.dataset.min||34;
const over=()=>e.scrollHeight>e.clientHeight+2||e.scrollWidth>e.clientWidth+2;while(over()&&s>m){s-=2;e.style.fontSize=s+'px'}if(over())bad.push(e.innerText.slice(0,40))}return bad}</script>"""

def pic(path, box, white, r=0, extra=""):
    x, y, w, h = box
    fitcss = "object-fit:contain;padding:%dpx" % int(min(w, h) * .035) if white else "object-fit:cover"
    return f'<div class="im" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:{r}px;{extra}"><img src="{url(path)}" style="{fitcss}"></div>'

def slide(s, i, spec, img):
    bg = COLORS[(int(spec.get("color", 0)) + i) % len(COLORS)]
    p = img(s.get("img")) if s.get("img") else None
    k = s.get("t", "item")
    note = T(spec.get("price_note"))
    if k == "cover":
        return bg, (f'<div style="position:absolute;right:60px;top:56px;background:{INK};color:#fff;font-weight:700;font-size:44px;padding:8px 26px 14px;border-radius:16px">{T(s.get("tag"))}</div>'
            f'<div class="fit" data-min="70" style="position:absolute;right:60px;left:60px;top:158px;height:300px;font-weight:700;font-size:118px;line-height:1.17">{T(s["h"])}</div>'
            + pic(p[0], (90, 500, 900, 780), p[1], 40, "transform:rotate(-2deg);box-shadow:0 18px 0 #141414")
            + f'<div style="position:absolute;left:44px;top:1284px;background:{INK};color:#fff;font-weight:700;font-size:50px;padding:14px 32px 20px;border-radius:20px">{T(s.get("foot") or "اسحب")}</div>')
    if k == "end":
        return bg, (f'<div class="fit" data-min="70" style="position:absolute;right:60px;left:60px;top:80px;height:430px;font-weight:700;font-size:120px;line-height:1.19">{T(s["h"])}</div>'
            + (pic(p[0], (190, 560, 700, 620), p[1], 40, "transform:rotate(-3deg);box-shadow:0 18px 0 #141414") if p else "")
            + f'<div style="position:absolute;right:60px;left:60px;top:1236px;font-size:42px;line-height:1.5"><b>{T(s.get("foot") or "اكتبها في التعليقات")}</b><br>{note}</div>')
    if k == "duo":   # منتجان جنب بعض، كلُّ واحدٍ بسطرٍ وسعر
        out = f'<div class="fit" data-min="56" style="position:absolute;right:60px;left:60px;top:48px;height:230px;font-weight:700;font-size:84px;line-height:1.2">{T(s["h"])}</div>'
        for n, it in enumerate(s["items"][:2]):
            q = img(it["img"]); y = 300 + n * 570
            out += pic(q[0], (400, y, 680, 560), q[1])
            out += f'<div class="fit" data-min="34" style="position:absolute;left:24px;width:352px;top:{y+110}px;height:190px;font-weight:700;font-size:54px;line-height:1.3">{T(it["s"])}</div>'
            out += f'<div class="pr fit" data-min="36" style="left:24px;width:352px;text-align:center;top:{y+330}px;font-size:66px;padding:22px 14px 28px;border-radius:24px;transform:rotate(-3deg)">{tag(it)}</div>'
            if it.get("code"): out += f'<div style="position:absolute;left:24px;width:352px;text-align:center;top:{y+470}px;font-size:34px;line-height:1.3">كود المنتج<br><b dir="ltr" style="font-size:46px">{T(it["code"])}</b></div>'
        return bg, out
    out = (f'<div class="fit" data-min="56" style="position:absolute;right:60px;left:60px;top:44px;height:{118 if s.get("s") else 330}px;font-weight:700;font-size:84px;line-height:1.24">{T(s["h"])}</div>'
        f'<div class="fit" data-min="36" style="position:absolute;right:60px;left:60px;top:176px;height:214px;font-size:47px;line-height:1.42">{T(s.get("s"))}</div>')
    # 📈 WP-1939: السعرُ في شريطٍ تحت الصورة — كان فوقها ويغطّي جزءًا من المنتج
    if p: out += pic(p[0], (0, 420, 1080, 810 if s.get("price") else 1020), p[1])
    if s.get("big"):   # رقمٌ أو عبارةٌ كبيرة بدل الصورة
        out += f'<div class="fit" data-min="90" style="position:absolute;right:60px;left:60px;top:470px;height:880px;background:#fff;border-radius:44px;box-shadow:0 18px 0 {INK};font-weight:700;font-size:190px;line-height:1.2;display:flex;align-items:center;justify-content:center;text-align:center;padding:30px">{T(s["big"])}</div>'
    if s.get("price"): out += f'<div class="pr" style="{"left" if s.get("side") == "l" else "right"}:48px;top:1258px;font-size:92px;padding:26px 40px 34px;border-radius:26px;transform:rotate(-3deg)">{tag(s)}</div>'
    if s.get("code"): out += f'<div style="position:absolute;{"right" if s.get("side") == "l" else "left"}:48px;top:1262px;background:#fff;border:6px solid {INK};border-radius:26px;padding:10px 30px 16px;text-align:center;font-size:36px;line-height:1.3">كود المنتج في شي إن<br><b dir="ltr" style="font-size:64px;line-height:1.1">{T(s["code"])}</b></div>'
    return bg, out

def doc(w, h, bg, body): return f'<!doctype html><meta charset="utf-8"><style>{CSS}body{{width:{w}px;height:{h}px;background:{bg}}}</style><body>{body}{FIT}</body>'

def imager(d):
    cache = {}
    def f(name):
        if name not in cache:
            p = os.path.join(d, re.sub(r"[^\w.-]", "_", str(name)))
            if not os.path.exists(p): raise SystemExit("⛔ صورةٌ ناقصة: " + str(name))
            cache[name] = (p, is_white(p))
        return cache[name]
    return f

def album(spec, img, out):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(); g = b.new_page(viewport={"width": 1080, "height": 1440}, device_scale_factor=1.5)
        for i, s in enumerate(spec["slides"]):
            bg, body = slide(s, i, spec, img); f = os.path.join(out, f"_{i+1}.html")
            open(f, "w", encoding="utf-8").write(doc(1080, 1440, bg, body)); g.goto(url(f)); g.evaluate("document.fonts.ready")
            bad = g.evaluate("fit()")
            if bad: raise SystemExit("⛔ نصٌّ ما يدخل في الشريحة %d: %s" % (i + 1, bad))
            g.screenshot(path=os.path.join(out, f"{i+1}.jpg"), type="jpeg", quality=92)
        b.close()
    return [os.path.join(out, f"{i+1}.jpg") for i in range(len(spec["slides"]))]

def band(spec):
    """شريطُ نون الأصفر: كلمةُ البحث وكودُ الخصم — بلا سعر (المقطعُ لنوع المنتج مو لبائعٍ واحد)."""
    c = spec["clip"]
    return (f'<div style="position:absolute;left:210px;right:70px;top:1290px;height:270px;background:#fee900;border-radius:36px;color:{INK};text-align:center;padding-top:16px;box-sizing:border-box">'
        f'<div style="font-size:34px;line-height:1.3">في {T(spec["store"])} اكتب</div>'
        f'<div class="fit" data-min="36" style="height:84px;margin:0 30px;font-weight:700;font-size:58px;line-height:1.35;white-space:nowrap;display:flex;align-items:center;justify-content:center"><span>{T(c["search"])}</span></div>'
        f'<div style="display:inline-block;background:{INK};color:#fee900;border-radius:24px;font-weight:700;font-size:52px;line-height:1.4;padding:4px 40px 8px">كود الخصم: <span dir="ltr">{T(c["code"])}</span></div></div>')

def overlay(spec, h, png, g, tmp):
    """طبقةٌ شفّافة فوق المقطع: السطرُ فوق، والسعرُ وكودُ المنتج تحت (فوق أزرار تيك توك)."""
    c = spec["clip"]
    top = f'<div class="fit" data-min="62" style="position:absolute;right:70px;left:70px;top:170px;height:290px;background:#fff;border-radius:36px;box-shadow:0 14px 0 {INK};font-weight:700;font-size:96px;line-height:1.22;display:flex;align-items:center;justify-content:center;text-align:center;padding:6px 30px 20px"><span>{T(h)}</span></div>'
    low = band(spec) if "search" in c else (f'<div style="position:absolute;left:210px;right:70px;top:1330px;height:190px;background:{INK};border-radius:36px;color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 40px">'
        f'<div style="font-size:34px;line-height:1.35">كود المنتج في {T(spec["store"])}<br><b dir="ltr" style="font-size:66px;line-height:1.1;color:#ffd84d">{T(c["code"])}</b></div>'
        f'<div style="font-size:34px;line-height:1.35;text-align:center">السعر<br><b class="pr" style="position:static;background:none;font-size:76px">{tag(c)}</b></div></div>'
        f'<div style="position:absolute;left:210px;right:70px;top:1532px;color:#fff;font-size:30px;text-align:center;text-shadow:0 2px 8px #000">{T(spec.get("price_note"))}</div>')
    open(tmp, "w", encoding="utf-8").write(doc(1080, 1920, "transparent", top + low)); g.goto(url(tmp)); g.evaluate("document.fonts.ready")
    bad = g.evaluate("fit()")
    if bad: raise SystemExit("⛔ نصٌّ ما يدخل في المقطع: %s" % bad)
    g.screenshot(path=png, omit_background=True)

def bars(log):
    """حوافٌّ سوداء داخل المقطع نفسه (كثيرٌ في مقاطع شي إن) ⇒ قصُّها. آخرُ سطرٍ من cropdetect = أوسعُ ما بان في كلّ اللقطات؛ ولقطةٌ معتمة تاكل أكثر من ٦٠٪ ⇒ بلا قصّ."""
    c, z = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", log), re.search(r"Video:.*?, (\d+)x(\d+)", log)
    if not c or not z: return ""
    w, h, x, y = map(int, c[-1]); W, H = int(z[1]), int(z[2])
    return f"crop={w}:{h}:{x}:{y}," if .4 * W * H <= w * h < .97 * W * H else ""

def voice(log):
    """🔊 صوتُ المقطع نفسِه (قولُه «نفس صوت المقطع»): فيه صوتٌ يُسمع ⇒ يُعدَّل مستواه · بلا صوتٍ أو همسُ خلفيّة ⇒ صامت."""
    m = re.search(r"mean_volume: (-?[\d.]+) dB", log)
    return bool(m) and float(m[1]) > QUIET

def clip(spec, imgs, out):
    import imageio_ffmpeg
    from playwright.sync_api import sync_playwright
    ff, src = imageio_ffmpeg.get_ffmpeg_exe(), os.path.join(imgs, "clip.mp4")
    info = subprocess.run([ff, "-i", src], capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info)
    full = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else 0
    noon, at, dur = "search" in spec["clip"], 0, min(CLIP_MAX, full)
    if noon: at = max(0, min(full * .2, full - NOON_MAX)); dur = min(NOON_MAX, full - at)   # نفسُ الجزء والإطار اللي انفحصت كتابتُه في مصنع الشورتس (yt_cut · yt_clean)
    if dur < 4: raise SystemExit("⛔ مقطعُ المنتج قصير أو ما انقرأ")
    t, b = (spec["clip"].get(k) or 0 for k in ("top", "bottom")); trim = f"crop=iw:ih*{(100 - t - b) / 100}:0:ih*{t / 100}," if t or b else ""   # ✂️ WP-1986: كتابةُ البائع في الأطراف
    look = subprocess.run([ff, "-ss", str(at), "-i", src, "-t", str(dur), "-vf", trim + "fps=4,cropdetect=24:2:0", "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    cut = "crop='if(gt(iw,ih),iw,min(iw,ih*9/16))':'if(gt(iw,ih),ih*0.86,min(ih,iw*16/9))':'(iw-ow)/2':'if(gt(iw,ih),0,(ih-oh)/2)'," if noon else trim + bars(look)
    png = [os.path.join(out, f"_o{i}.png") for i in (0, 1)]
    with sync_playwright() as pw:
        b = pw.chromium.launch(); g = b.new_page(viewport={"width": 1080, "height": 1920})
        for h, p in zip(spec["hooks"], png): overlay(spec, h, p, g, os.path.join(out, "_o.html"))
        b.close()
    mp4, t = os.path.join(out, "video.mp4"), str(round(dur, 2))
    flt = (f"[0:v]{cut}split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:2,eq=brightness=-0.08[bg];"
        f"[b]scale=1080:1920:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,fps=30[v0];"
        f"[v0][1:v]overlay=0:0:enable='lt(t,{HOOK})'[v1];[v1][2:v]overlay=0:0:enable='gte(t,{HOOK})',format=yuv420p[v]")
    aud = f";[0:a]loudnorm=I=-16:TP=-1.5,afade=t=in:d=0.2,afade=t=out:st={max(0, dur - 0.6):.2f}:d=0.6,apad[a1]" if voice(look) else ";[3:a]anull[a1]"
    subprocess.run([ff, "-y", "-loglevel", "error", "-ss", str(at), "-i", src, "-i", png[0], "-i", png[1], "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
        "-filter_complex", flt + aud, "-map", "[v]", "-map", "[a1]", "-t", t, "-c:v", "libx264", "-crf", "21", "-maxrate", "4500k", "-bufsize", "9000k", "-preset", "medium",
        "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2", "-movflags", "+faststart", mp4], check=True)
    shots = []
    for i in range(8):   # لقطاتٌ من أوّله لآخره ⇒ المراجعُ يشوف المقطعَ كلَّه
        f = os.path.join(out, f"_s{i}.jpg"); subprocess.run([ff, "-y", "-loglevel", "error", "-ss", str(round(dur * (i + .4) / 8, 2)), "-i", mp4, "-frames:v", "1", "-q:v", "3", f], check=True); shots.append(f)
    return [mp4], shots

def sheet(files, out):
    from PIL import Image
    ims = [Image.open(f).convert("RGB") for f in files]
    for m in ims: m.thumbnail((420, 720))
    c = min(4, len(ims)); w, h = max(m.width for m in ims) + 10, max(m.height for m in ims) + 10
    W = Image.new("RGB", (c * w, -(-len(ims) // c) * h), "white")
    for i, m in enumerate(ims): W.paste(m, (i % c * w, i // c * h))
    p = os.path.join(out, "sheet.jpg"); W.save(p, quality=86); return p

def render(spec, imgs, out):
    os.makedirs(out, exist_ok=True); img = imager(imgs)
    if spec["kind"] == "album": files = album(spec, img, out); return files, sheet(files, out)
    files, shots = clip(spec, imgs, out); return files, sheet(shots, out)

if __name__ == "__main__":
    files, sh = render(json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2], sys.argv[3])
    print("✅", len(files), "ملف ·", sum(os.path.getsize(f) for f in files) // 1024, "KB ·", sh)
