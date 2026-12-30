#!/usr/bin/env python3
# 🎞️ WP-1986 — لقطاتُ فيديوهاتِ المرشّحين (من البحث بالصورة) ⇐ شريطٌ لكلِّ فيديو: 6 لقطات، ومعه طولُه وحركتُه وصوتُه. ما يحكم على شي.
import base64, io, re, subprocess

def look(path):
    """⇒ {jpg(b64), sec, still, voice} · still = نصيبُ اللحظات الواقفة (صورٌ ثابتة ⇒ قريبٌ من 1)."""
    import imageio_ffmpeg
    from PIL import Image
    ff = imageio_ffmpeg.get_ffmpeg_exe(); N = 48 * 48
    p = subprocess.run([ff, "-hide_banner", "-i", path, "-vf", "fps=6,scale=48:48,format=gray", "-map", "0:v:0", "-f", "rawvideo", "-", "-map", "0:a:0?", "-af", "volumedetect", "-f", "null", "/dev/null"], capture_output=True, timeout=90)
    log = p.stderr.decode("utf-8", "ignore"); m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", log)
    sec = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else 0
    g = [p.stdout[i:i + N] for i in range(0, len(p.stdout) - N + 1, N)]
    if sec < 4 or len(g) < 12: raise ValueError("مقطعٌ قصير أو ما انقرأ")
    d = [sum(abs(a - b) for a, b in zip(x, y)) / N for x, y in zip(g, g[1:])]
    W = Image.new("RGB", (3 * 384, 2 * 384), "white")
    for i in range(6):
        b = subprocess.run([ff, "-v", "error", "-ss", "%.2f" % (sec * (i + .5) / 6), "-i", path, "-frames:v", "1", "-f", "image2pipe", "-c:v", "mjpeg", "-"], capture_output=True, timeout=40).stdout
        if b:
            im = Image.open(io.BytesIO(b)).convert("RGB"); im.thumbnail((380, 380)); W.paste(im, (i % 3 * 384, i // 3 * 384))
    o = io.BytesIO(); W.save(o, "JPEG", quality=82); v = re.search(r"mean_volume: (-?[\d.]+) dB", log)
    return {"jpg": base64.b64encode(o.getvalue()).decode(), "sec": round(sec, 1), "still": round(sum(x < .25 for x in d) / len(d), 2), "vol": float(v[1]) if v else None}
