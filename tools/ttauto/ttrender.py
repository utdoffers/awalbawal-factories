#!/usr/bin/env python3
# 🎵 WP-1937 — رسّام منشورات تيك توك من وصفةٍ (JSON): ألبوم 1080×1440 (×1.5) أو فيديو 1080×1920 (30 إطار).
#   python3 ttrender.py spec.json مجلّد_الصور مجلّد_الإخراج   ⇒ 1.jpg … N.jpg أو video.mp4 + sheet.jpg
# الصورُ صورُ المنتج نفسِه (لا مولَّدة). خلفيّتُها بيضاء ⇒ بطاقةٌ بيضاء كاملة المنتج · مشهد ⇒ تملأ مكانها.
import html, json, os, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "codecard", "fonts")
COLORS = ["#ffd84d", "#a9d4ff", "#ff9ec4", "#8fe0c0", "#ff8a5c", "#c9b6ff"]
INK = "#141414"
FPS = 30
_EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200d\u2B00-\u2BFF]")

def T(s):
    """نصٌّ آمن: بلا إيموجي (خطُّ المصنع ما يرسمها) · السطرُ الجديد <br>."""
    s = re.sub(r"[ \t]+", " ", _EMOJI.sub("", str(s or ""))).strip()
    return html.escape(s).replace("\n", "<br>")

def money(p):
    p = round(float(p), 2)
    return str(int(p)) if p == int(p) else ("%.2f" % p)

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
            out += f'<div class="pr fit" data-min="36" style="left:24px;width:352px;text-align:center;top:{y+330}px;font-size:66px;padding:22px 14px 28px;border-radius:24px;transform:rotate(-3deg)">{money(it["price"])}<small>ريال</small></div>'
        return bg, out
    out = (f'<div class="fit" data-min="56" style="position:absolute;right:60px;left:60px;top:44px;height:{118 if s.get("s") else 330}px;font-weight:700;font-size:84px;line-height:1.24">{T(s["h"])}</div>'
        f'<div class="fit" data-min="36" style="position:absolute;right:60px;left:60px;top:176px;height:214px;font-size:47px;line-height:1.42">{T(s.get("s"))}</div>')
    # 📈 WP-1939: السعرُ في شريطٍ تحت الصورة — كان فوقها ويغطّي جزءًا من المنتج
    if p: out += pic(p[0], (0, 420, 1080, 810 if s.get("price") else 1020), p[1])
    if s.get("big"):   # رقمٌ أو عبارةٌ كبيرة بدل الصورة
        out += f'<div class="fit" data-min="90" style="position:absolute;right:60px;left:60px;top:470px;height:880px;background:#fff;border-radius:44px;box-shadow:0 18px 0 {INK};font-weight:700;font-size:190px;line-height:1.2;display:flex;align-items:center;justify-content:center;text-align:center;padding:30px">{T(s["big"])}</div>'
    if s.get("price"): out += f'<div class="pr" style="{"left" if s.get("side") == "l" else "right"}:48px;top:1258px;font-size:92px;padding:26px 40px 34px;border-radius:26px;transform:rotate(-3deg)">{money(s["price"])}<small>ريال</small></div>'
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

def video_html(spec, img):
    body, tl, t = "", [], 0.0
    for i, s in enumerate(spec["scenes"]):
        bg = s.get("bg") or COLORS[(int(spec.get("color", 0)) + i) % len(COLORS)]
        d = float(s.get("sec", 2.4)); k = s.get("t", "shot"); x = ""
        if k == "end":
            bg = INK
            x = f'<div class="tt fit" data-min="80" style="position:absolute;right:70px;left:70px;top:380px;height:480px;color:#fff;font-weight:700;font-size:130px;line-height:1.2">{T(s["h"])}</div><div style="position:absolute;right:70px;left:70px;top:900px;color:#fff;font-size:58px;line-height:1.6">{T(s.get("foot") or "اكتبها في التعليقات")}<br><span style="font-size:42px;opacity:.8">{T(spec.get("price_note"))}</span></div>'
        else:
            x = f'<div class="tt fit" data-min="70" style="position:absolute;right:70px;left:70px;top:{150 if s.get("sub") else 220}px;height:{140 if s.get("sub") else 280 if k=="price" else 400}px;font-weight:700;font-size:106px;line-height:1.2">{T(s["h"])}</div>'
            if s.get("sub"): x += f'<div class="fit" data-min="40" style="position:absolute;right:70px;left:70px;top:296px;height:150px;font-size:56px;line-height:1.3">{T(s["sub"])}</div>'
            if s.get("imgs"):
                for n, it in enumerate(s["imgs"][:2]):
                    q = img(it["img"]); y = 650 + n * 530
                    x += pic(q[0], (50, y, 510, 510), q[1], 36) + f'<div class="fit" data-min="44" style="position:absolute;right:50px;width:440px;top:{y+150}px;height:210px;font-weight:700;font-size:84px;line-height:1.2;display:flex;align-items:center;justify-content:center;text-align:center;background:{INK};color:#fff;border-radius:30px;padding:0 16px 14px">{T(it["s"])}</div>'
            elif s.get("img"):
                q = img(s["img"]); g = k == "guess"; y, z = (470, 960) if g else (660, 1080)
                x += f'<div class="zm" style="position:absolute;left:0;top:0;width:1080px;height:1920px;clip-path:inset({y}px {(1080-z)//2}px {1920-y-z}px {(1080-z)//2}px)">' + pic(q[0], ((1080 - z) // 2, y, z, z), q[1]) + "</div>"
            if k == "guess":
                for n, o in enumerate(s["options"][:3]):
                    x += f'<div class="op" data-n="{n}" style="position:absolute;right:{70+n*320}px;top:1480px;width:300px;text-align:center;background:{INK};color:#fff;font-weight:700;font-size:96px;line-height:1;padding:30px 0 42px;border-radius:30px">{T(o)}</div>'
            if k == "price":
                x += f'<div class="pp pr" style="right:70px;top:{470 if s.get("sub") else 430}px;font-size:{150 if s.get("sub") else 180}px;padding:34px 54px 46px;border-radius:44px">{money(s["price"])}<small>ريال</small></div>'
        body += f'<div class="sc" style="position:absolute;inset:0;background:{bg};visibility:hidden">{x}</div>'
        tl.append([t, t + d]); t += d
    js = "<script>const L=%s,S=[...document.querySelectorAll('.sc')],e=x=>1-Math.pow(1-Math.max(0,Math.min(1,x)),3);window.at=t=>{S.forEach((q,i)=>{const[a,z]=L[i],v=t>=a&&(t<z||i==S.length-1);q.style.visibility=v?'visible':'hidden';if(!v)return;const u=t-a;const h=q.querySelector('.tt');if(h&&i)h.style.transform=`translateX(${(1-e(u/.3))*120}px)`;for(const m of q.querySelectorAll('.zm img'))m.style.transform=`scale(${1+u*.03})`;for(const o of q.querySelectorAll('.op')){const y=e((u-.25-o.dataset.n*.35)/.25);o.style.transform=`scale(${y})`}const p=q.querySelector('.pp');if(p)p.style.transform=`rotate(-3deg) scale(${1.5-.5*e(u/.25)})`})}</script>" % json.dumps(tl)
    return doc(1080, 1920, "#fff", body + js), t

def _part(a):
    f, frames, rng = a
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(); g = b.new_page(viewport={"width": 1080, "height": 1920}); g.goto(url(f)); g.evaluate("document.fonts.ready")
        bad = g.evaluate("fit()")
        if bad: return bad
        for i in rng:
            g.evaluate(f"at({i / FPS})"); g.screenshot(path=os.path.join(frames, f"{i:04d}.jpg"), type="jpeg", quality=92)
        b.close()
    return []

def video(spec, img, out):
    import imageio_ffmpeg
    h, dur = video_html(spec, img); f = os.path.join(out, "_video.html"); open(f, "w", encoding="utf-8").write(h)
    frames = os.path.join(out, "_frames"); os.makedirs(frames, exist_ok=True)
    n, w = int(dur * FPS), max(2, min(6, os.cpu_count() or 2))
    with ProcessPoolExecutor(w) as x: bad = [b for r in x.map(_part, [(f, frames, range(k, n, w)) for k in range(w)]) for b in r]
    if bad: raise SystemExit("⛔ نصٌّ ما يدخل في المقطع: %s" % bad)
    mp4 = os.path.join(out, "video.mp4")
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(frames, "%04d.jpg"),
        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", str(round(dur, 2)), "-c:v", "libx264", "-crf", "19", "-preset", "medium",
        "-vf", "scale=in_range=pc:out_range=tv,format=yuv420p", "-color_range", "tv", "-c:a", "aac", "-movflags", "+faststart", mp4], check=True)
    ts, t = [], 0.0
    for s in spec["scenes"]: d = float(s.get("sec", 2.4)); ts.append(min(n - 1, int((t + d * .8) * FPS))); t += d
    return [mp4], [os.path.join(frames, f"{i:04d}.jpg") for i in ts]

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
    files, shots = video(spec, img, out); return files, sheet(shots, out)

if __name__ == "__main__":
    files, sh = render(json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2], sys.argv[3])
    print("✅", len(files), "ملف ·", sum(os.path.getsize(f) for f in files) // 1024, "KB ·", sh)
