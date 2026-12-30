#!/usr/bin/env python3
# 🎵🏭 WP-1937 — مصنعُ منشورات تيك توك (GitHub Actions · tt-auto.yml)
#   ① GET tt/auto/todo ⇐ وصفةُ كلِّ منشورٍ ينتظر الرسم ② تنزل صورُه ⇐ يُرسم (ttrender.py)
#   ③ POST tt/auto/upload ⇐ يُقبل ببصمته وحدها · ما انرسم ⇒ tt/auto/reject بسببه (نصٌّ ما يدخل · صورةٌ ما تنزل)
# ⚖️ لا ينشر شيئًا: المرفوعُ مسوّدةٌ تنتظر المراجعة.
import base64, io, os, re, sys, tempfile, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "codecard"))
from run import api, api_post, say, UA_WEB
import ttrender, ttmatch

def pull(url, path):
    if not str(url).startswith("https://"): raise ValueError("رابطُ صورةٍ ما يصلح")
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA_WEB}), timeout=40) as r: b = r.read(8_000_000)
    from PIL import Image
    im = Image.open(io.BytesIO(b)).convert("RGB")
    if min(im.size) < 200: raise ValueError("صورةٌ صغيرة %dx%d" % im.size)
    im.save(path, "JPEG", quality=95)

def pull_clip(url, path):
    if not str(url).startswith("https://"): raise ValueError("رابطُ مقطعٍ ما يصلح")
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA_WEB}), timeout=90) as r: b = r.read(60_000_001)
    if len(b) > 60_000_000 or b[4:8] != b"ftyp": raise ValueError("مقطعُ المنتج ما انقرأ")
    open(path, "wb").write(b)

def b64(p): return base64.b64encode(open(p, "rb").read()).decode()

def one(it):
    spec = it["spec"]
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(d + "/in")
        try:
            for n, u in (spec.get("imgs") or {}).items(): pull(u, os.path.join(d, "in", re.sub(r"[^\w.-]", "_", n)))
            if spec.get("clip"): pull_clip(spec["clip"]["url"], d + "/in/clip.mp4")
            files, sheet = ttrender.render(spec, d + "/in", d + "/out")
        except (Exception, SystemExit) as e:
            say("   ❌", it["id"], str(e)[:200]); api_post("/api/tt/auto/reject", {"id": it["id"], "sig": it["sig"], "why": str(e)[:150]}); return False
        st, r = api_post("/api/tt/auto/upload", {"id": it["id"], "sig": it["sig"], "files": [b64(f) for f in files], "sheet": b64(sheet)})
        say("   ✅" if st == 200 and r.get("ok") else "   ❌", it["id"], len(files), "ملف", "" if r.get("ok") else (st, r.get("why")))
        return bool(r.get("ok"))

def looks(j):
    """🎞️ WP-1986: فيديوهاتُ المرشّحين لمنتجٍ واحد ⇐ لقطاتُها للخادم (هو اللي يقارن)."""
    out = []
    with tempfile.TemporaryDirectory() as d:
        for i, u in enumerate(j["vids"]):
            try: pull_clip(u, d + "/v.mp4"); out.append({"i": i, **ttmatch.look(d + "/v.mp4")})
            except Exception as e: say("   ⚠️", j["gid"], i, str(e)[:120])
    st, r = api_post("/api/tt/auto/look", {"gid": j["gid"], "looks": out})
    say("   🎞️", j["gid"], len(out), "فيديو ⇐", st, "مطابق" if r.get("match") else r.get("why"))

def main():
    st, t = api("/api/tt/auto/todo")
    if st != 200 or not t.get("ok"): say("⛔ tt/auto/todo ردّ", st, t); sys.exit(1)
    items = t.get("items") or []; say("🎵 تنتظر الرسم:", len(items))
    done = [one(i) for i in items]
    for j in t.get("looks") or []: looks(j)
    if done and not any(done): sys.exit(1)

if __name__ == "__main__": main()
