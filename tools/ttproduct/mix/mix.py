#!/usr/bin/env python3
# 🎬🔀 WP-1894 — رسمُ خلطة المقطع: mix.html لقطةً لقطة بكروم ⇐ أصواتٌ خفيفة بلا موسيقى ⇐ mp4.
#   mix_mp4(imgs, card, out) ⇒ (المسار، الخطأ) · والعاملُ: python3 mix.py <ملف البيانات> <مجلد اللقطات> <حصة> <عدد>
import base64, io, json, os, pathlib, subprocess, sys, tempfile, wave
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
try:   # 🔢 WP-1355: «لا عدد لما في المنشور» قبل أيِّ رسم (codecard/nocount.py)
    import nocount
except ImportError:
    sys.path.insert(0, os.path.join(HERE, "..", "..", "codecard")); import nocount
nocount.install()

def _page(p):
    b = p.chromium.launch(args=["--allow-file-access-from-files"])
    g = b.new_page(viewport={"width": 1080, "height": 1920}); g.goto(pathlib.Path(HERE, "mix.html").as_uri()); return b, g

def work(data, out, i, n):
    from playwright.sync_api import sync_playwright
    d = json.load(open(data, encoding="utf-8"))
    with sync_playwright() as p:
        b, g = _page(p); r = g.evaluate("d=>init(d)", d)
        if i == 0: json.dump(r, open(os.path.join(out, "snd.json"), "w"))
        for k in range(i, int(r["dur"] * FPS), n):
            g.evaluate("t=>render(t)", k / FPS); g.screenshot(path=os.path.join(out, f"{k:05d}.jpg"), type="jpeg", quality=92)
        b.close()

def sound(ev, dur, path, sr=44100):
    import numpy as np
    r = np.random.default_rng(3); T = lambda d: np.arange(int(d * sr)) / sr
    def band(n, a, b):
        X = np.fft.rfft(r.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / sr)
        return np.fft.irfft(X * np.exp(-((np.log(np.maximum(f, 1)) - np.log((a * b) ** .5)) / (np.log(b / a) / 2)) ** 2), n)
    edge = lambda t, d, e: np.minimum(1, np.minimum(t, d - t) / e)
    def mk(k, d):
        if k == "thud": t = T(.3); return np.sin(2 * np.pi * (80 * t + 2 * (1 - np.exp(-t * 30)))) * np.exp(-t * 18) * np.minimum(1, t / .005)
        if k == "tap": t = T(.06); return band(len(t), 700, 2500) * np.exp(-t * 90)
        if k == "pop": t = T(.12); return np.sin(2 * np.pi * (420 * t + 1500 * t * t)) * np.exp(-t * 30) * np.minimum(1, t / .004)
        if k == "ding": t = T(.7); return (np.sin(2 * np.pi * 660 * t) + .6 * np.sin(2 * np.pi * 990 * t)) * np.exp(-t * 7) * np.minimum(1, t / .008)
        t = T(d or .5); D = d or .5
        if k == "pen": return band(len(t), 1200, 4500) * (.35 + .65 * np.abs(np.sin(t * 21))) * edge(t, D, .04)
        return band(len(t), 500, 2200) * (.25 + .75 * (np.sin(2 * np.pi * 16 * t) > 0)) * edge(t, D, .03)
    m = np.zeros(int(dur * sr))
    for t, k, g, d in ev:
        x = mk(k, d); i = int(t * sr); x = (x / np.abs(x).max() * g)[: max(0, len(m) - i)]; m[i:i + len(x)] += x
    w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((np.repeat(np.clip(m, -.95, .95)[:, None], 2, 1) * 32767).astype("<i2").tobytes()); w.close()

def _img(path, prep):
    im, bg = prep(path); b = io.BytesIO(); im.save(b, "JPEG", quality=92)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode(), "rgb(%d,%d,%d)" % tuple(bg)

def mix_mp4(imgs, card, out, prep, keep=None, ffmpeg="ffmpeg", workers=None):
    """imgs: ملفُّ صورةٍ لكلِّ منتجٍ في card["items"] · prep(path) ⇒ (صورةٌ مقصوصة، لونُ خلفيّتها)."""
    if len(imgs) != len(card["items"]): return None, "صورُ الخلطة ناقصة"
    tmp = tempfile.mkdtemp(prefix="mix"); fr = os.path.join(tmp, "f"); os.makedirs(fr)
    d = dict(card, items=[dict(it, **dict(zip(("img", "bg"), _img(p, prep)))) for it, p in zip(card["items"], imgs)])
    data = os.path.join(tmp, "d.json"); json.dump(d, open(data, "w", encoding="utf-8"), ensure_ascii=False)
    n = workers or max(2, min(4, os.cpu_count() or 2))
    ps = [subprocess.Popen([sys.executable, os.path.abspath(__file__), data, fr, str(i), str(n)], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE) for i in range(n)]
    errs = []
    for p in ps:
        try: e = p.communicate(timeout=420)[1]
        except subprocess.TimeoutExpired:
            for q in ps: q.kill()
            return None, "الرسم تجاوز 7 دقائق"
        if p.returncode: errs.append(e.decode("utf-8", "replace")[-300:])
    if errs: return None, errs[0]
    s = json.load(open(os.path.join(fr, "snd.json"))); wav = os.path.join(tmp, "s.wav"); sound(s["sounds"], s["dur"], wav)
    r = subprocess.run([ffmpeg, "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(fr, "%05d.jpg"), "-i", wav, "-t", str(s["dur"]), "-c:v", "libx264", "-preset", "medium", "-pix_fmt", "yuv420p",
                        "-b:v", "3500k", "-maxrate", "4500k", "-bufsize", "7000k", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], capture_output=True)
    if r.returncode or not os.path.exists(out): return None, r.stderr.decode("utf-8", "replace")[-300:] or "ffmpeg طاح"
    if keep: os.replace(os.path.join(fr, f"{int(s['dur'] * FPS) - 1:05d}.jpg"), keep)
    return out, None

if __name__ == "__main__": work(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
