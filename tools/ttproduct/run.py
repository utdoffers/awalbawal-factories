# -*- coding: utf-8 -*-
"""🎬 مصنعُ مقاطع المنتجات — WP-684 (2026-10-12)

قراره: «لازم كل شي يصير بدون تدخل مني» — بعد فحص الحسابات الناجحة: المنتجُ لا الخصم،
مقطعٌ حقيقيٌّ ٧–١٠ ثوانٍ، جملةٌ تقول وش يسوي، والكودُ آخرًا.

  ① GET  /api/tt/product/state   ← الخاناتُ الفاضية + ما نزل + كودُه (من سجلّه لا من هنا)
  ② يختار نوعًا من kinds.json لم ينزل خلال «أيام الراحة»
  ③ يصطاد من علي إكسبريس منتجًا من النوع **له فيديو** وينزّله
  ④ يرسم: الفيديو + جملةُ الافتتاح فوق + شريطُ نون (اكتب في البحث · الكود) + موسيقى مولَّدة
  ⑤ POST /api/tt/vid/upload  ثمّ  POST /api/tt/product/add   ← ونحلةُ تيك توك تنشره في موعده

قواعدُه: لا يخترع سعرًا ولا خصمًا · كلُّ تخطٍّ يقول سببَه · ما لم يُفهم لا يُرسم · لا يكتب كودًا بيده.
"""
import os, re, sys, json, base64, random, argparse, subprocess, datetime, urllib.request, urllib.error, tempfile, shutil
try:   # 🔢 WP-1355: «لا عدد لما في المنشور» قبل أيِّ رسم — مرّةً لكلِّ المصانع (codecard/nocount.py · حارس check-nocount)
    import nocount
except ImportError:
    import sys as _sys_nc, os as _os_nc; _sys_nc.path.insert(0, _os_nc.path.join(_os_nc.path.dirname(_os_nc.path.abspath(__file__)), "..", "codecard")); import nocount
nocount.install()

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ.get("OS_BASE", "https://os.awalbawal.com").rstrip("/")
TT_KEY = os.environ.get("TT_BOT_KEY", "")
UA_SELF = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
           "(KHTML, like Gecko) Chrome/127.0 Safari/537.36 AwalbawalTTProduct/1.0")
UA_WEB = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36"
W, H = 720, 1280
MAX_B64 = 1_350_000          # سقفُ الخادم 1.4 مليون حرف (lib/ttvideo.js) — وهامشٌ صغير
REPORT = []

def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); REPORT.append(s)

def _req(path, body=None):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method="POST" if data is not None else "GET")
    req.add_header("User-Agent", UA_SELF); req.add_header("Accept", "application/json")
    if data is not None: req.add_header("Content-Type", "application/json")
    if TT_KEY: req.add_header("x-tt-key", TT_KEY)
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        b = ""
        try: b = e.read().decode("utf-8", "replace")[:300]
        except Exception: pass
        raise RuntimeError(f"HTTP {e.code} على {path} — {b}") from None

def api(path): return _req(path)
def api_post(path, body): return _req(path, body)

# ═══ 🛒 علي إكسبريس: بحثٌ ⇐ صفحةُ منتج ⇐ رابطُ الفيديو ⇐ تنزيل ═══
def search_ids(q):
    """قِيس 2026-10-12: صفحةُ البحث تُقرأ من GitHub بـcurl (٧٢ منتجًا) — وصفحةُ المنتج لا."""
    # WP-693 (قراره 2026-10-13 «نفذ»): «الأكثر طلبًا» — منتجاتٌ مجرّبة لها فيديو (قِيس ٥ من ٦ مقابل ٠ من ٣)
    url = "https://www.aliexpress.com/w/wholesale-" + re.sub(r"\s+", "-", q.strip()) + ".html?SortType=total_tranpro_desc"
    try:
        r = subprocess.run(["curl", "-sSL", "-m", "40", "-A", UA_WEB, "-H", "Accept-Language: en-US,en;q=0.9", url], capture_output=True, timeout=60)
        h = r.stdout.decode("utf-8", "ignore")
    except Exception: h = ""
    ids = list(dict.fromkeys(re.findall(r"item/(\d{13,})\.html", h)))
    say(f"   🔎 «{q}»: {len(ids)} منتجًا ({len(h)//1000}k)")
    return ids

def tab_search(k):
    """📱 WP-691 (قراره 2026-10-13 «نفذ»): علي إكسبريس حجب بحثَ GitHub (صفحةٌ فاضية) ⇐ كرومُ التابلت يبحث
    ويصفّ المنتجاتِ بنفسه، ونحن ننتظره من ميزانية الدورة كما ننتظر الفيديو."""
    try:
        r = api_post("/api/tt/product/aeq", {"kind": k["kind"], "q": k["q"]})
        say(f"   📱 «{k['kind']}»: البحثُ انحجب هنا ⇐ طُلب من التابلت ({r.get('search') or r.get('why')})")
    except Exception as e:
        say("   ⚠️ ما وصل طلبُ البحث للتابلت:", e)
WAIT_BUDGET = [900]   # ⏱️ ١٥ دقيقةً انتظارٌ للتابلت في الدورة كلِّها — لا لكلِّ نوع (قِيس: ٣٠ دقيقة انقضت في نوعين)

def prequeue(kinds):
    """📱 نصفّ أرقامَ عدّة أنواعٍ دفعةً واحدة — فيقرأها التابلتُ معًا بينما ننتظر."""
    for k in kinds:
        have = api("/api/tt/product/ae?kind=" + k["kind"])
        if (have.get("videos") and len(have["videos"]) >= 2) or have.get("waiting"): continue
        ids = search_ids(k["q"])
        if ids:
            r = api_post("/api/tt/product/aeq", {"kind": k["kind"], "ids": ids[:10]})
            say(f"   📱 «{k['kind']}»: صُفّ للتابلت {r.get('queued')} من {r.get('of')}")
        else:
            tab_search(k)

def find_videos(kind, q, want=3):
    """روابطُ الفيديو يقرؤها كرومُ التابلت (tyapp/ae). ما قرأه سابقًا يُستعمل فورًا؛ وإلّا ننتظر من ميزانية الدورة."""
    import time
    got = api("/api/tt/product/ae?kind=" + kind)
    if not got.get("videos") and not got.get("waiting"):
        ids = search_ids(q)
        if ids: api_post("/api/tt/product/aeq", {"kind": kind, "ids": ids[:10]})
        else: tab_search({"kind": kind, "q": q})
        got = api("/api/tt/product/ae?kind=" + kind)
    while got.get("waiting") and len(got.get("videos") or []) < want and WAIT_BUDGET[0] > 0:
        if (got.get("block") or {}).get("paused"):   # 🧩 WP-697: التابلتُ واقفٌ عند صفحة التحقق ⇒ لا ننتظر عبثًا
            say(f"   🧩 التابلتُ محجوبٌ في علي إكسبريس لين {got['block'].get('until')} — ما بقي ينتظر للدورة القادمة")
            WAIT_BUDGET[0] = 0; break
        time.sleep(30); WAIT_BUDGET[0] -= 30
        got = api("/api/tt/product/ae?kind=" + kind)
    v = got.get("videos") or []
    say(f"   🎞️ «{kind}» له فيديو: {len(v)} · ينتظر التابلت: {got.get('waiting')} · بلا فيديو: {got.get('none')} · بقي للانتظار {WAIT_BUDGET[0]}ث")
    return v

def download(url, dst):
    r = subprocess.run(["curl", "-sSL", "-m", "120", "-o", dst, "-w", "%{http_code}", url], capture_output=True, timeout=150)
    code = r.stdout.decode().strip()
    return code == "200" and os.path.exists(dst) and os.path.getsize(dst) > 200_000

def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height:format=duration", "-of", "json", path], capture_output=True)
    try:
        j = json.loads(r.stdout); s = j["streams"][0]
        return int(s["width"]), int(s["height"]), float(j["format"]["duration"])
    except Exception: return None

# ═══ 🖼️ الطبقةُ فوق الفيديو ═══
def overlay(png, l1, l2, search, code, y0=1440, top="في نون اكتب"):   # 🔁👗 WP-1509: «top» سطرُ الشريط الصغير (شي إن: طريقةُ تفعيل الكود)
    from PIL import Image, ImageDraw, ImageFont
    # نرسم على 1080×1920 ثمّ نصغّر إلى مقاس المقطع — حروفٌ أنعم
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); Y = (254, 238, 0); INK = (16, 16, 16)
    f = ImageFont.truetype(os.path.join(HERE, "fonts", "plexfull-700.ttf"), 66)
    w = max(d.textlength(l1, font=f), d.textlength(l2, font=f)) + 90
    d.rounded_rectangle((540 - w / 2, 150, 540 + w / 2, 365), 36, fill=(255, 255, 255, 245))
    d.text((540, 205), l1, font=f, fill=INK, anchor="mm"); d.text((540, 305), l2, font=f, fill=INK, anchor="mm")
    d.rounded_rectangle((60, y0, 1020, y0 + 330), 40, fill=Y + (250,))
    d.text((540, y0 + 62), top, font=ImageFont.truetype(os.path.join(HERE, "fonts", "plexfull-400.ttf"), 44), fill=INK, anchor="mm")
    fs = 64
    while fs > 40 and d.textlength(search, font=ImageFont.truetype(os.path.join(HERE, "fonts", "plexfull-700.ttf"), fs)) > 900: fs -= 4
    d.text((540, y0 + 135), search, font=ImageFont.truetype(os.path.join(HERE, "fonts", "plexfull-700.ttf"), fs), fill=INK, anchor="mm")
    d.rounded_rectangle((290, y0 + 200, 790, y0 + 300), 28, fill=INK)
    d.text((540, y0 + 250), "كود " + code, font=ImageFont.truetype(os.path.join(HERE, "fonts", "plexfull-700.ttf"), 60), fill=Y, anchor="mm")
    im.resize((W, H), Image.LANCZOS).save(png)

def render(src, png, wav, out, wid, hei, dur):
    """٨٫٧٥ ثانية: نتخطّى بداية الفيديو (غالبًا كرتون التغليف) ونسرّع ×٢٫٤ إن اتّسع."""
    span = 21.0
    start = max(0.0, min(dur * 0.2, dur - span))
    speed = max(1.0, min(2.4, (dur - start) / 8.75))
    vert = hei >= wid
    if vert:
        vf = f"setpts=PTS/{speed},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},eq=contrast=1.06:saturation=1.12"
        fc = f"[0:v]{vf}[v];[v][1:v]overlay=0:0,format=yuv420p[o]"
    else:
        ch = int(hei * 0.86)   # نقصّ أسفلَ الفيديو العرضيّ — هناك تسكن ترجماتُهم غالبًا
        fc = (f"[0:v]setpts=PTS/{speed},crop={wid}:{ch}:0:0,split[a][b];"
              f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=20:2,eq=brightness=-0.15[bg];"
              f"[b]scale={int(W*1.28)}:-2,crop={W}:ih,eq=contrast=1.06:saturation=1.1[fg];[bg][fg]overlay=0:(H-h)/2-40[v];"
              f"[v][1:v]overlay=0:0,format=yuv420p[o]")
    for br in ("850k", "700k", "560k"):
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.2f}", "-i", src, "-i", png, "-i", wav,
               "-filter_complex", fc, "-map", "[o]", "-map", "2:a", "-t", "8.75", "-r", "30",
               "-c:v", "libx264", "-preset", "slow", "-b:v", br, "-maxrate", br, "-bufsize", "1200k",
               "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", out]
        r = subprocess.run(cmd, capture_output=True)
        if r.returncode != 0: return None, r.stderr.decode()[-300:]
        b64 = base64.b64encode(open(out, "rb").read()).decode()
        if len(b64) <= MAX_B64: return b64, None
    return None, "المقطعُ أكبرُ من سقف الخادم حتى بأقلّ جودة"

# ═══ ▶️ يوتيوب شورتس — WP-878 (قوله «مقطعين - يوتيوب مباشر - ما نحط علامه») ═══
# المصنعُ نفسُه: الصيدُ والرسمُ كما هما · المقاسُ 1080×1920 بجودةٍ أعلى (لا يمرّ المقطعُ بالقاعدة فلا سقفَ ١ ميغا)
# · الشريطُ الأصفر أعلى (يوتيوب يغطّي أسفلَ الشاشة باسم القناة والعنوان) · النصُّ يُحجز من الخادم (`yt/claim`)
# بكوده وبوّابته · الرفعُ مباشرةً بـYouTube Data API بـ`publishAt` (يوتيوب ينشره في دقيقته — موعدُ GitHub يتأخّر ساعات).
YT_UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"
YT_BAND_Y = 1180
YT_SCANS = 24   # 🔤 WP-1773: أقصى فيديوهاتٍ تُفحص كتابتُها في الدورة

def yt_token():
    """🔑 مفتاحُ رفعٍ قصير (ساعة) من خادمنا — سرُّ القناة الطويل لا يغادر الخادم ولا يسكن GitHub."""
    try: t = api("/api/yt/token")
    except Exception as e: raise RuntimeError(f"ما وصل مفتاحُ يوتيوب من الخادم: {e}") from None
    if not t.get("ok") or not t.get("access_token"): raise RuntimeError(t.get("why") or "الخادم ما أعطى مفتاحَ يوتيوب")
    return t["access_token"]

def yt_upload(path, claim):
    """رفعٌ على دفعتين (resumable): الوصفُ أوّلًا ثمّ الملفّ. يُرجع رقمَ الفيديو."""
    tok = yt_token()
    status = {"selfDeclaredMadeForKids": False, "containsSyntheticMedia": False}
    if claim.get("publish_at"): status.update(privacyStatus="private", publishAt=claim["publish_at"])
    else: status["privacyStatus"] = "public"
    meta = {"snippet": {"title": claim["title"], "description": claim["description"], "tags": claim.get("tags") or [],
                        "categoryId": claim.get("category") or "26", "defaultLanguage": "ar", "defaultAudioLanguage": "ar"},
            "status": status}
    size = os.path.getsize(path)
    req = urllib.request.Request(YT_UPLOAD_URL, data=json.dumps(meta, ensure_ascii=False).encode("utf-8"), method="POST")
    req.add_header("Authorization", "Bearer " + tok); req.add_header("Content-Type", "application/json; charset=UTF-8")
    req.add_header("X-Upload-Content-Type", "video/mp4"); req.add_header("X-Upload-Content-Length", str(size))
    try:
        with urllib.request.urlopen(req, timeout=60) as r: loc = r.headers.get("Location")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"يوتيوب رفض بدء الرفع ({e.code}): {e.read().decode('utf-8','replace')[:300]}") from None
    if not loc: raise RuntimeError("يوتيوب ما أعطى رابطَ الرفع")
    up = urllib.request.Request(loc, data=open(path, "rb").read(), method="PUT")
    up.add_header("Authorization", "Bearer " + tok); up.add_header("Content-Type", "video/mp4")
    try:
        with urllib.request.urlopen(up, timeout=600) as r: j = json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"يوتيوب رفض الملف ({e.code}): {e.read().decode('utf-8','replace')[:300]}") from None
    if not j.get("id"): raise RuntimeError("يوتيوب ما أعطى رقمَ الفيديو")
    return j["id"], (j.get("status") or {}).get("uploadStatus")

def yt_cut(dur):
    """وين يبدأ الجزءُ المستعمل وكم يتسرّع — مرجعٌ واحد للرسم وفحص الكتابة (WP-1773)."""
    start = max(0.0, min(dur * 0.2, dur - 21.0))
    return start, max(1.0, min(2.4, (dur - start) / 8.75))

def yt_clean(src, tmp, wid, hei, dur):
    """🔤 WP-1773: هل الجزءُ اللي بيظهر من الفيديو نظيفٌ من الكتابة؟ — نفسُ قصّ render_yt."""
    import cliptext
    start, speed = yt_cut(dur)
    crop = "scale=540:960:force_original_aspect_ratio=increase,crop=540:960" if hei >= wid else f"crop={wid}:{int(hei * 0.86)}:0:0"
    return cliptext.scan(src, tmp, start, min(8.75 * speed, dur - start), crop)

def render_yt(src, png, wav, out, wid, hei, dur):
    """مثل render لكن 1080×1920 بمعدّلٍ أعلى ويُرجع الملفّ لا base64."""
    start, speed = yt_cut(dur)
    if hei >= wid:
        fc = f"[0:v]setpts=PTS/{speed},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},eq=contrast=1.06:saturation=1.12[v];[v][1:v]overlay=0:0,format=yuv420p[o]"
    else:
        ch = int(hei * 0.86)
        fc = (f"[0:v]setpts=PTS/{speed},crop={wid}:{ch}:0:0,split[a][b];"
              f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=20:2,eq=brightness=-0.15[bg];"
              f"[b]scale={int(W*1.28)}:-2,crop={W}:ih,eq=contrast=1.06:saturation=1.1[fg];[bg][fg]overlay=0:(H-h)/2-140[v];"
              f"[v][1:v]overlay=0:0,format=yuv420p[o]")
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.2f}", "-i", src, "-i", png, "-i", wav,
           "-filter_complex", fc, "-map", "[o]", "-map", "2:a", "-t", "8.75", "-r", "30",
           "-c:v", "libx264", "-preset", "slow", "-b:v", "3500k", "-maxrate", "4500k", "-bufsize", "7000k",
           "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0 or not os.path.exists(out): return None, r.stderr.decode()[-300:]
    return out, None

def yt_sheet(path):
    """👀 WP-2053: 8 لقطات من المقطع كما بينزل — يشوفها المراجعُ في الخادم قبل الحجز."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", "fps=8/8.75,scale=405:720,tile=4x2:padding=10:color=white", "-frames:v", "1", "-q:v", "3", "-f", "image2pipe", "-c:v", "mjpeg", "-"], capture_output=True)
    return base64.b64encode(r.stdout).decode("ascii")

def yt_code_slot(a, slot, code, day, rnd):
    """🎟️ WP-931: خانةُ «قائمة أكواد» أو «بطاقة متجر» — مادّتُها من الخادم، تُرسم هنا وتُرفع. يُرجع 1 إن رُفع."""
    import hashlib, ytcodes
    m, t = slot.get("material") or {}, slot.get("type")
    tmp = tempfile.mkdtemp(prefix="ytc")
    wav, out = os.path.join(tmp, "m.wav"), os.path.join(tmp, "out.mp4")
    say(f"▶️ خانة يوتيوب {slot['day']} {slot['hm']} ← " + ("قائمة أكواد · " + str(m.get("cat") or "") if t == "codes" else "بطاقة " + str(m.get("store") or "")))
    try:
        subprocess.run([sys.executable, os.path.join(HERE, "music.py"), str(ytcodes.DUR), str(rnd.randint(1, 10**6)), wav], check=True, capture_output=True)
        if t == "codes":
            items = [{"store": "نون", "code": m.get("code") or code}] + list(m.get("items") or [])
            path, err = ytcodes.frames_mp4(ytcodes.codes_frames(items, m.get("cat")), wav, out, tmp)
            ckeys = [x["ckey"] for x in (m.get("items") or [])]
        else:
            path, err = ytcodes.still_mp4(ytcodes.card_jpg(m.get("fields") or {}), wav, out, tmp)
            ckeys = [m.get("ckey")]
    except Exception as e:
        path, err = None, repr(e)[:200]
    if not path: say("   ⚠️ تعذّر الرسم:", err); return 0
    key = f"YS-{day}-{t}-" + hashlib.md5(str(slot["at"]).encode()).hexdigest()[:6]
    if a.dry:
        dd = os.environ.get("YT_DRY_OUT") or tempfile.gettempdir(); os.makedirs(dd, exist_ok=True)   # خارج المستودع (لا يُزامَن للمصانع)
        keep = os.path.join(dd, key + ".mp4"); shutil.copy(path, keep)
        say(f"   🧪 جافّ: {key} · {os.path.getsize(path)//1000}KB · {str(m.get('title') or '')[:90]}"); return 1
    cl = api_post("/api/yt/claim", {"key": key, "type": t, "ckeys": ckeys, "at": slot["at"]})
    if not cl.get("ok"):
        say("   ⚠️ الخادم ما حجز:", cl.get("why") or cl)
        if cl.get("stop"): raise YtStop(cl.get("why"))
        return 0
    try:
        vid, ust = yt_upload(path, cl)
    except Exception as e:
        d = api_post("/api/yt/done", {"key": key, "why": str(e)[:280]}); say("   ⛔ تعذّر الرفع ليوتيوب:", e)
        if (d or {}).get("stop"): raise YtStop("يوتيوب أوقف الرفع لحدّه — الباقي ينتظر مقعدًا")
        return 0
    api_post("/api/yt/done", {"key": key, "video_id": vid})
    yt_keep(key, path)   # 🎞️ WP-1102
    say(f"   ✅ رُفع: https://www.youtube.com/shorts/{vid} ({ust}) ← {cl.get('publish_at') or 'الآن'}")
    return 1

def yt_xvid_slot(a, slot, item, code, day, rnd):
    """▶️ WP-1084 (قوله «٢»): خانةُ «مقطع المنتج» من طابور إكس — فيديو البائع، بشكل مقطع المنتج نفسه
    (جملتان فوق · «في نون اكتب» · كودُ نون) وصوتُه يُستبدل بالموسيقى المولّدة. يُرجع 1 إن رُفع، 0 إن تعذّر (فيكمل علي إكسبريس)."""
    say(f"▶️ خانة يوتيوب {slot['day']} {slot['hm']} ← مقطعُ إكس «{item.get('l1')} {item.get('l2')}» · نون: {item.get('search')}")
    tmp = tempfile.mkdtemp(prefix="ytx")
    src = os.path.join(tmp, "src.mp4")
    if not download(item["video"], src): say("   ⚠️ ما نزل فيديو إكس"); return 0
    p = probe(src)
    if not p or p[2] < 6: say("   ⚠️ فيديو إكس قصيرٌ أو تالف"); return 0
    png, wav, out = os.path.join(tmp, "ov.png"), os.path.join(tmp, "m.wav"), os.path.join(tmp, "out.mp4")
    overlay(png, item["l1"], item["l2"], item["search"], code, y0=YT_BAND_Y)
    subprocess.run([sys.executable, os.path.join(HERE, "music.py"), "8.75", str(rnd.randint(1, 10**6)), wav], check=True, capture_output=True)
    path, err = render_yt(src, png, wav, out, *p)
    if not path: say("   ⚠️ تعثّر الرسم:", err); return 0
    key = f"YS-{day}-x-{str(item['id'])[-10:]}"
    if a.dry:
        dd = os.environ.get("YT_DRY_OUT") or tempfile.gettempdir(); os.makedirs(dd, exist_ok=True)
        shutil.copy(path, os.path.join(dd, key + ".mp4"))
        say(f"   🧪 جافّ: {key} · {os.path.getsize(path)//1000}KB · {p[0]}x{p[1]} {p[2]:.0f}ث"); return 1
    # النصُّ وكلمةُ البحث يعيدهما الخادمُ من الطابور (src_id) — لا يكتبهما المصنع
    cl = api_post("/api/yt/claim", {"key": key, "type": "product", "src_id": "x:" + str(item["id"]), "at": slot["at"], "sheet": yt_sheet(path)})
    if not cl.get("ok"):
        say("   ⚠️ الخادم ما حجز:", cl.get("why") or cl)
        if cl.get("stop"): raise YtStop(cl.get("why"))
        return 0
    try:
        vid, ust = yt_upload(path, cl)
    except Exception as e:
        d = api_post("/api/yt/done", {"key": key, "why": str(e)[:280]}); say("   ⛔ تعذّر الرفع ليوتيوب:", e)
        if (d or {}).get("stop"): raise YtStop("يوتيوب أوقف الرفع لحدّه — الباقي ينتظر مقعدًا")
        return 0
    api_post("/api/yt/done", {"key": key, "video_id": vid})
    yt_keep(key, path)   # 🎞️ WP-1102
    say(f"   ✅ رُفع (من إكس): https://www.youtube.com/shorts/{vid} ({ust}) ← {cl.get('publish_at') or 'الآن'}")
    return 1

# ═══ 🔁👗 WP-1509 (Q2328 · Q2329 «٢ منتجات التابلت»): يومُ شي إن — منتجٌ حقيقيٌّ من رفّ التابلت بصورته ═══
# الخادمُ يختار المنتجَ ويبني النصّ بكود الدعوة (`yt/state` ⇐ slot.sh · `yt/claim` بـ src_id «sh:<رقمه>») — المصنعُ يرسم ويرفع بس.
IMG_WHY = [""]   # 🏭 WP-1889: ليش ما نزلت آخرُ صورة — يروح للخادم مع البلاغ
def download_img(url, dst):
    try: r = subprocess.run(["curl", "-sSL", "-m", "60", "-A", UA_WEB, "-o", dst, "-w", "%{http_code}", url], capture_output=True, timeout=90)
    except Exception as e: IMG_WHY[0] = "تعذّر التنزيل: " + repr(e)[:80]; return False
    code, size = r.stdout.decode().strip(), os.path.getsize(dst) if os.path.exists(dst) else 0
    IMG_WHY[0] = "" if code == "200" and size > 5_000 else f"HTTP {code or '000'} · {size} بايت"
    return not IMG_WHY[0]

def render_img_yt(img, png, wav, out):
    """صورةُ المنتج: خلفيّةٌ مغبّشةٌ منها + المنتجُ في الوسط بتقريبٍ بطيء · ٨٫٧٥ ثانية · 1080×1920."""
    fc = (f"[0:v]scale=1600:1600:force_original_aspect_ratio=decrease,pad=1600:1600:(ow-iw)/2:(oh-ih)/2:white,split[a][b];"
          f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=24:2,eq=brightness=-0.12[bg];"
          f"[b]zoompan=z='min(zoom+0.0009,1.16)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=263:s=1000x1000:fps=30[fg];"
          f"[bg][fg]overlay=(W-w)/2:(H-h)/2-70[v];[v][1:v]overlay=0:0,format=yuv420p[o]")
    cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-i", img, "-i", png, "-i", wav,
           "-filter_complex", fc, "-map", "[o]", "-map", "2:a", "-t", "8.75", "-r", "30",
           "-c:v", "libx264", "-preset", "slow", "-b:v", "3500k", "-maxrate", "4500k", "-bufsize", "7000k",
           "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0 or not os.path.exists(out): return None, r.stderr.decode()[-300:]
    return out, None

def sh_lines(title, price, was):
    """سطران فوق: اسمُ المنتج مختصرًا · وسعرُه كما في صفحته."""
    t = re.sub(r"\s+", " ", str(title or "")).strip()
    if len(t) > 24:
        cut = t[:24].rsplit(" ", 1)[0] if " " in t[:24] else t[:24]
        t = cut.strip()
    money = lambda x: ("%g" % round(float(x or 0), 2))
    l2 = "بـ" + money(price) + " ريال" + ((" بدل " + money(was)) if was and float(was) > float(price) else "")
    return t, l2

def yt_shein_slot(a, slot, sh, day, rnd):
    """يُرجع 1 إن رُفع، 0 إن تعذّر (فتكمل الخانةُ بنون)."""
    say(f"▶️ خانة يوتيوب {slot['day']} {slot['hm']} ← 👗 شي إن «{str(sh.get('title') or '')[:40]}» · {sh.get('price')} ريال")
    tmp = tempfile.mkdtemp(prefix="yts")
    img = os.path.join(tmp, "p.jpg")
    if not download_img(sh.get("img") or "", img): say("   ⚠️ ما نزلت صورةُ منتج شي إن"); return 0
    png, wav, out = os.path.join(tmp, "ov.png"), os.path.join(tmp, "m.wav"), os.path.join(tmp, "out.mp4")
    l1, l2 = sh_lines(sh.get("title"), sh.get("price"), sh.get("was"))
    # 👗🎬 WP-1554: الكودُ في الشريط كودُ المنتج (sh.code = pcode من الخادم) — يُلصق في بحث شي إن فيفتح المنتج نفسه · لا كود دعوة ولا نسبة
    if not sh.get("code"): say("   ⚠️ منتج شي إن بلا كود منتج"); return 0
    overlay(png, l1, l2, "يفتح لك المنتج نفسه", sh.get("code") or "", y0=YT_BAND_Y, top="انسخ الكود والصقه في بحث شي إن")
    subprocess.run([sys.executable, os.path.join(HERE, "music.py"), "8.75", str(rnd.randint(1, 10**6)), wav], check=True, capture_output=True)
    path, err = render_img_yt(img, png, wav, out)
    if not path: say("   ⚠️ تعثّر الرسم:", err); return 0
    key = f"YS-{day}-sh-" + re.sub(r"[^A-Za-z0-9]", "", str(sh.get("id") or ""))[-12:]
    if a.dry:
        dd = os.environ.get("YT_DRY_OUT") or tempfile.gettempdir(); os.makedirs(dd, exist_ok=True)
        shutil.copy(path, os.path.join(dd, key + ".mp4"))
        say(f"   🧪 جافّ: {key} · {os.path.getsize(path)//1000}KB"); return 1
    cl = api_post("/api/yt/claim", {"key": key, "type": "product", "src_id": "sh:" + str(sh.get("id")), "at": slot["at"]})
    if not cl.get("ok"):
        say("   ⚠️ الخادم ما حجز:", cl.get("why") or cl)
        if cl.get("stop"): raise YtStop(cl.get("why"))
        return 0
    try:
        vid, ust = yt_upload(path, cl)
    except Exception as e:
        d = api_post("/api/yt/done", {"key": key, "why": str(e)[:280]}); say("   ⛔ تعذّر الرفع ليوتيوب:", e)
        if (d or {}).get("stop"): raise YtStop("يوتيوب أوقف الرفع لحدّه — الباقي ينتظر مقعدًا")
        return 0
    api_post("/api/yt/done", {"key": key, "video_id": vid})
    yt_keep(key, path)   # 🎞️ WP-1102
    say(f"   ✅ رُفع (شي إن): https://www.youtube.com/shorts/{vid} ({ust}) ← {cl.get('publish_at') or 'الآن'}")
    return 1

# ═══ 🛍️🎬 WP-1605 (D-836 · Q2441 · Q2443 «الست كلها»): منتجٌ بسعره الحين وبعد كوده — من كل متاجرنا بالدور ═══
# الخادمُ يختار المتجرَ والمنتجَ ويفحص السعرَ والكودَ والتوفير (`yt/state` ⇐ slot.pp · `yt/claim` بـ src_id «pp:<رقمه>»)
# المصنعُ يرسم البطاقة (شكلُ العينات 18/12: المنتج · الحين · وبالكود) ويرفع بس — لا يكتب سعرًا أو كودًا من عنده.
def pp_money(x):
    v = round(float(x or 0), 2)
    return ("{:,.2f}".format(v)).rstrip("0").rstrip(".")

def pp_hook(title, n=22):
    """اسمُ المنتج سطرين بالكثير (كلمات كاملة)."""
    words, lines, cur = re.sub(r"\s+", " ", str(title or "")).strip().split(" "), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n and cur:
            lines.append(cur); cur = w
            if len(lines) == 2: break
        else: cur = (cur + " " + w).strip()
    if cur and len(lines) < 2: lines.append(cur)
    STOP = {"مع", "و", "من", "في", "على", "عن", "الى", "إلى", "ل", "-", "|", "،", "بـ"}
    lines = [" ".join(l.split(" ")[:-1]) if len(l.split(" ")) > 1 and l.split(" ")[-1] in STOP else l for l in lines[:2]]   # ما يعلّق آخرُ السطر بحرف جر
    return lines or [str(title or "")[:n]]

def flat_white(im):
    """صورةُ متجرٍ شفافة ⇒ على أبيض (WP-1750: convert("RGB") وحدها تقلب الشفاف أسود — مقاطع جو سبورت 22 و23/12)."""
    from PIL import Image
    im = im.convert("RGBA"); b = Image.new("RGBA", im.size, (255, 255, 255, 255)); b.alpha_composite(im); return b.convert("RGB")

PP_A = 1240   # ارتفاعُ مساحة الصورة فوق — وتحتها شريطُ السعر (فوق ما يغطّيه يوتيوب باسم القناة)

def pp_edge(im):
    """لونُ أطراف الصورة (وسيطُ الزوايا) — تنحطّ عليه لو ما ملأت المساحة، فلا يبان لها إطار."""
    w, h = im.size
    px = [im.getpixel(c) for c in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3))]
    return tuple(sorted(p[i] for p in px)[1] for i in range(3))

def pp_trim(im, bg):
    """يقصّ الفراغَ حول المنتج فيكبر في مكانه (درس «ليش دايم الصور صغيره» Q2124) — صورةٌ بخلفيّةٍ حقيقيّة تبقى كما هي."""
    from PIL import Image, ImageChops
    box = ImageChops.difference(im, Image.new("RGB", im.size, bg)).convert("L").point(lambda v: 255 if v > 14 else 0).getbbox()
    if not box or (box[2] - box[0]) < im.width * .1 or (box[3] - box[1]) < im.height * .1: return im
    m = int(max(im.size) * .015)
    return im.crop((max(0, box[0] - m), max(0, box[1] - m), min(im.width, box[2] + m), min(im.height, box[3] + m)))

def pp_shot(im, bg, z, top):
    """لقطةٌ 1080×PP_A: top (وين ينتهي شريطُ الاسم) ⇒ المنتجُ كامل تحته ما ينقصّ منه شي · وإلّا مقرّبةٌ (بالكثير 1.5 مرّة، فالطويلُ النحيف ما يضيع). z = التقريب."""
    from PIL import Image
    fit = min(1040 / im.width, (PP_A - 40 - (top or 250)) / im.height)
    k = fit * min(z, 1.0) if top else min(max(1080 / im.width, PP_A / im.height), fit * 1.5) * z
    cx, cy = 540, (top + 15 + PP_A - 25) / 2 if top else PP_A / 2 + 40
    w, h = im.width * k, im.height * k
    x0, y0 = max(0, cx - w / 2), max(0, cy - h / 2); x1, y1 = min(1080, cx + w / 2), min(PP_A, cy + h / 2)
    src = (max(0.0, (x0 - cx + w / 2) / k), max(0.0, (y0 - cy + h / 2) / k), min(im.width, (x1 - cx + w / 2) / k), min(im.height, (y1 - cy + h / 2) / k))
    o = Image.new("RGB", (1080, PP_A), bg)
    o.paste(im.resize((max(1, round(x1 - x0)), max(1, round(y1 - y0))), Image.BICUBIC, box=src), (round(x0), round(y0))); return o

def pp_frames(imgs, pp, dur, fps=30):
    """🎬 WP-1773 (Q2669 · العيّنةُ المعتمدة 24/12): لقطاتُ المنتج تتحرّك، والسعرُ ينكشف بالتدريج:
    «قبل» وينشطب ⇐ «الحين» ⇐ شريطُ «وبكود» والسعرُ بعده. يعطي صورةً صورة (1080×1920)."""
    from PIL import Image, ImageDraw, ImageFont
    import math
    FF = {}
    def F(sz, b=True):
        k = (sz, b)
        if k not in FF: FF[k] = ImageFont.truetype(os.path.join(HERE, "fonts", "plexfull-700.ttf" if b else "plexfull-400.ttf"), sz)
        return FF[k]
    INK, WH, GR, Y = (20, 20, 20), (255, 255, 255), (175, 175, 175), (254, 238, 0)
    ims, bgs = [], []
    for p in imgs:
        im = flat_white(Image.open(p)); bgs.append(pp_edge(im)); im = pp_trim(im, bgs[-1]); k = 1240 / max(im.size)
        ims.append(im.resize((max(8, int(im.width * k)), max(8, int(im.height * k))), Image.LANCZOS))
    n = len(ims)
    # (الصورة · من · إلى · تقريبُ البداية · النهاية · كاملة؟) — أوّلُ لقطةٍ وآخرُها المنتجُ كامل، وبصورةٍ وحدة تتحرّك اللقطةُ عليها
    shots = [(0, 0.0, 2.2, 0.90, 1.0, True), (1 % n, 2.2, 4.0, 1.18, 1.04, False), (2 % n, 4.0, 5.6, 1.0, 1.14, False), (0, 5.6, dur + 1, 0.92, 1.0, True)]
    pic = lambda s, t: pp_shot(ims[s[0]], bgs[s[0]], s[3] + (s[4] - s[3]) * min(1, (t - s[1]) / (s[2] - s[1])), 90 + hh if s[5] else 0)
    ease = lambda t: 1 - (1 - max(0.0, min(1.0, t))) ** 3
    probe_d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    fit = lambda tx, sz, mx, lo=34, b=True: next((z for z in range(sz, lo, -2) if probe_d.textlength(tx, font=F(z, b)) <= mx), lo)
    head = pp_hook(pp.get("title"), 26); store = "من " + str(pp.get("store") or "")
    hz = min(fit(l, 58, 900) for l in head); sz = fit(store, 40, 900, 28, False)
    hw = max([probe_d.textlength(l, font=F(hz)) for l in head] + [probe_d.textlength(store, font=F(sz, False))]) + 80
    hh = len(head) * (hz + 16) + sz + 44
    price, was = float(pp.get("price") or 0), float(pp.get("was") or 0)
    was_t = "قبل " + pp_money(was) + " ريال" if was > price else ""
    now_t = "الحين " + pp_money(price) + " ريال"; code = str(pp.get("code") or ""); at = pp_money(pp.get("after"))
    cz, az = fit(code, 76, 400), fit(at, 112, 360, 56)
    foot = "اكتب الكود عند الدفع" + (" · لأول طلب" if pp.get("first") else "") + " · أول بأول"
    for i in range(int(dur * fps)):
        t = i / fps; im = Image.new("RGB", (1080, 1920), INK)
        j = next(k for k, s in enumerate(shots) if s[1] <= t < s[2]); s = shots[j]
        q = pic(s, t)
        if j and t - s[1] < .25: q = Image.blend(pic(shots[j - 1], s[1]), q, (t - s[1]) / .25)
        im.paste(q, (0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((540 - hw / 2, 90, 540 + hw / 2, 90 + hh), 36, fill=INK); y = 90 + 22
        for l in head: d.text((540, y + hz // 2), l, font=F(hz), fill=WH, anchor="mm"); y += hz + 16
        d.text((540, y + sz // 2), store, font=F(sz, False), fill=GR, anchor="mm")
        if was_t:
            d.text((980, 1318), was_t, font=F(52), fill=GR, anchor="rm"); e = ease((t - .7) / .4); w = d.textlength(was_t, font=F(52))
            if e > 0: d.line((980 - w * e, 1322, 980, 1322), fill=(235, 70, 60), width=8)
        e = ease((t - (1.2 if was_t else .5)) / .4)
        if e > 0: d.text((100 if was_t else 540, 1318 + int(40 * (1 - e))), now_t, font=F(58), fill=WH, anchor="lm" if was_t else "mm")
        e = ease((t - 2.6) / .45)
        if e > 0:
            y = 1390 + int(530 * (1 - e)); d.rounded_rectangle((60, y, 1020, y + 210), 44, fill=Y)
            d.text((960, y + 62), "وبكود", font=F(46, False), fill=INK, anchor="rm"); d.text((960, y + 142), code, font=F(cz), fill=INK, anchor="rm")
            pop = 1 + .12 * math.sin(max(0, min(1, (t - 3.0) / .4)) * math.pi)
            d.text((110, y + 105), at, font=F(int(az * pop)), fill=INK, anchor="lm")
            d.text((128 + d.textlength(at, font=F(az)), y + 125), "ريال", font=F(46), fill=INK, anchor="lm")
            d.text((540, y + 250), foot, font=F(38, False), fill=GR, anchor="mm")
        yield im

def pp_mp4(imgs, pp, wav, out, dur, keep=None):
    """يرسم ويضغط مباشرة (بلا ملفّات لقطات). keep ⇒ يحفظ لقطةَ السعر صورةً للمعاينة. ⇒ (المسار، الخطأ)."""
    import threading
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-i", wav,
                          "-t", f"{dur}", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-pix_fmt", "yuv420p", "-b:v", "3500k", "-maxrate", "4500k", "-bufsize", "7000k",
                          "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    errs = []; th = threading.Thread(target=lambda: errs.append(p.stderr.read())); th.start()
    try:
        for i, im in enumerate(pp_frames(imgs, pp, dur)):
            if keep and i == int(dur * 30) - 1: im.save(keep, "JPEG", quality=90)
            p.stdin.write(im.tobytes())
        p.stdin.close()
    except BrokenPipeError: pass
    except Exception: p.kill(); p.wait(); th.join(); raise
    p.wait(); th.join()
    if p.returncode != 0 or not os.path.exists(out): return None, (errs[0].decode("utf-8", "replace")[-300:] if errs else "") or "ffmpeg طاح"
    return out, None

YT_PP_TRIES = 4   # منتجاتٌ بالكثير للخانة في التشغيل الواحد

def yt_fail(a, at, stage, why, pp=None):
    """🏭📣 WP-1889: يبلّغ الخادمَ وش طاح وليش ⇒ ردُّه (next: منتجُ متجرٍ ثاني · wait: الخانةُ تنتظر التابلت). تعذّرُ البلاغ ينقال وما يوقف الدفعة."""
    if a.dry: return {}
    pp = pp or {}
    try: return api_post("/api/yt/fail", {"at": at, "stage": stage, "why": str(why)[:160], "id": pp.get("id"), "src": pp.get("src"), "store": pp.get("store"), "img": pp.get("img")}) or {}
    except Exception as e: say("   ⚠️ ما وصل البلاغ:", repr(e)[:120]); return {}

def last_warn(n0):
    """آخرُ تحذيرٍ كتبه المصنعُ من بعد السطر n0 — سببُ الطيحة بكلماته للبلاغ."""
    w = [x for x in REPORT[n0:] if "⚠️" in x or "⛔" in x]
    return re.sub(r"^[\s⚠️⛔]+", "", w[-1])[:150] if w else "بلا سبب مكتوب"

def yt_pp_fill(a, slot, day, rnd, later):
    """🛍️ WP-1889: يعبّي خانةَ «السعر بعد الكود» — طاح منتج ⇒ يبلّغ وياخذ غيرَه من متجرٍ ثاني. ⇒ "done" · "noon" (ما بقي منتج) · "wait" (الخانةُ تنتظر التابلت)."""
    pp, seen = slot["pp"], set()
    for _ in range(YT_PP_TRIES):
        if not pp or pp.get("id") in seen: return "noon"
        seen.add(pp.get("id"))
        fail = yt_pp_slot(a, slot, pp, day, rnd)
        if not fail: return "done"
        r = yt_fail(a, slot["at"], fail[0], fail[1], pp)
        for s in later:   # الخادمُ بدّل ⇒ باقي الخانات بمادّتها الجديدة (ما يتكرّر متجرٌ بينها)
            if s.get("at") in (r.get("pps") or {}): s["pp"] = r["pps"][s["at"]]
        if r.get("wait"): say("   ⏱️", r["wait"]); return "wait"
        pp = r.get("next")
        if pp: say("   🔁 منتجٌ ثاني للخانة")
    return "noon"

def yt_mix(card, img, out, jpg, tmp):
    """🎬🔀 WP-1894: يرسم خلطةَ الخادم (lib/ytmix.js) ⇒ (المسار، مفتاحُها، None) · وإن تعذّر ⇒ (None، None، السبب)."""
    try:
        sys.path.insert(0, os.path.join(HERE, "mix")); import mix
        def prep(p):
            from PIL import Image
            im = flat_white(Image.open(p)); bg = pp_edge(im); im = pp_trim(im, bg); im.thumbnail((1100, 1100)); return im, bg
        fs = [img]
        for i, it in enumerate(card["items"][1:]):
            f = os.path.join(tmp, f"p{i + 2}.jpg")
            if not download_img(it.get("img") or "", f): return None, None, "صورةُ المنتج الثاني: " + IMG_WHY[0]
            fs.append(f)
        path, err = mix.mix_mp4(fs, card, out, prep, keep=jpg)
        if not path: return None, None, str(err)[-140:]
        say(f"   🎬🔀 الخلطة: {card['key']}"); return path, card["key"], None
    except Exception as e: return None, None, repr(e)[:140]

def yt_pp_slot(a, slot, pp, day, rnd):
    """يُرجع None إن رُفع، وإلّا (المرحلة، السبب) — WP-1889: السببُ يوصل الخادم."""
    import ytcodes
    say(f"▶️ خانة يوتيوب {slot['day']} {slot['hm']} ← 🛍️ {pp.get('store')} «{str(pp.get('title') or '')[:40]}» · {pp.get('price')} ⇐ {pp.get('after')} بكود {pp.get('code')}")
    tmp = tempfile.mkdtemp(prefix="ypp")
    img = os.path.join(tmp, "p.jpg")
    if not download_img(pp.get("img") or "", img): say("   ⚠️ ما نزلت صورةُ المنتج:", IMG_WHY[0]); return ("img", IMG_WHY[0])
    if not pp.get("code") or not pp.get("after"): say("   ⚠️ بلا كود أو سعر بعد الكود"); return ("claim", "بلا كود أو سعر بعد الكود")
    wav, out, jpg = os.path.join(tmp, "m.wav"), os.path.join(tmp, "out.mp4"), os.path.join(tmp, "last.jpg")
    path, mix, mix_why = yt_mix(pp.get("mix"), img, out, jpg, tmp) if pp.get("mix") else (None, None, pp.get("mix_why"))   # 🎬🔀 WP-1894
    if mix_why: say("   ⚠️ الخلطة ما انرسمت:", mix_why, "— ينزل بالشكل السابق")
    if not path:
        try:
            subprocess.run([sys.executable, os.path.join(HERE, "music.py"), str(ytcodes.DUR), str(rnd.randint(1, 10**6)), wav], check=True, capture_output=True)
            path, err = pp_mp4([img], pp, wav, out, ytcodes.DUR, keep=jpg)   # 🎬 WP-1773: متحرّك بدل الصورة الثابتة
        except Exception as e:
            path, err = None, repr(e)[:200]
    if not path: say("   ⚠️ تعثّر الرسم:", err); return ("render", str(err)[:140])
    key = f"YS-{day}-pp-" + re.sub(r"[^A-Za-z0-9]", "", str(pp.get("id") or ""))[-12:]
    if a.dry:
        dd = os.environ.get("YT_DRY_OUT") or tempfile.gettempdir(); os.makedirs(dd, exist_ok=True)
        shutil.copy(path, os.path.join(dd, key + ".mp4")); shutil.copy(jpg, os.path.join(dd, key + ".jpg"))
        say(f"   🧪 جافّ: {key} · {os.path.getsize(path)//1000}KB"); return None
    cl = api_post("/api/yt/claim", {"key": key, "type": "product", "src_id": "pp:" + str(pp.get("id")), "at": slot["at"], "mix": mix, "mix_why": mix_why})
    if not cl.get("ok"):
        say("   ⚠️ الخادم ما حجز:", cl.get("why") or cl)
        if cl.get("stop"): raise YtStop(cl.get("why"))
        return ("claim", str(cl.get("why") or "بلا سبب")[:140])
    try:
        vid, ust = yt_upload(path, cl)
    except Exception as e:
        d = api_post("/api/yt/done", {"key": key, "why": str(e)[:280]}); say("   ⛔ تعذّر الرفع ليوتيوب:", e)
        if (d or {}).get("stop"): raise YtStop("يوتيوب أوقف الرفع لحدّه — الباقي ينتظر مقعدًا")
        return ("upload", str(e)[:140])
    api_post("/api/yt/done", {"key": key, "video_id": vid})
    yt_keep(key, path)   # 🎞️ WP-1102
    say(f"   ✅ رُفع (السعر بعد الكود · {pp.get('store')}): https://www.youtube.com/shorts/{vid} ({ust}) ← {cl.get('publish_at') or 'الآن'}")
    return None

def yt_keep(key, path):
    """🎞️ WP-1102 (D-361 · قوله «٢»): نسخةُ الشورت المرفوع تُرسل للخادم فتُحفظ في R2 وتنزل ريلًا في إنستقرام
    في دقيقة الشورت نفسِها. تعذّرُها لا يمسّ يوتيوب (الشورتُ رُفع) — يُقال سببُه فقط."""
    try:
        size = os.path.getsize(path)
        if size > 60_000_000: say(f"   ⚠️ نسخةُ الريل أكبر من 60 ميقا ({size//1000000}) — ما أُرسلت"); return 0
        b = base64.b64encode(open(path, "rb").read()).decode("ascii")
        r = api_post("/api/yt/media", {"key": key, "b64": b})
        if r.get("ok"): say(f"   🎞️ نسخةُ الريل محفوظة ({size//1000}KB)"); return 1
        say("   ⚠️ ما انحفظت نسخةُ الريل:", r.get("why") or r)
    except Exception as e:
        say("   ⚠️ ما انحفظت نسخةُ الريل:", e)
    return 0

class YtStop(Exception):
    """⏳ WP-981: الخادمُ أو يوتيوب قال «لا مقعد» — تقف الدفعةُ كلُّها بلا رسمٍ ولا رفعٍ ضائع."""

def main_youtube(a):
    global W, H
    W, H = 1080, 1920
    if not a.dry:   # 🔑 لا نحجز خانةً بلا مفتاح رفع — نتأكّد قبل الصيد والرسم
        try: yt_token()
        except Exception as e: say("⛔", e, "— ما أحجز خانةً بلا رفع"); yt_fail(a, None, "run", "مفتاحُ الرفع: " + str(e)); sys.exit(1)
    st = api("/api/yt/state")
    if not st.get("ok"): say("⛔ ما وصل حالُ الخادم:", st); yt_fail(a, None, "run", "ما وصل حالُ الخادم: " + str(st)[:100]); sys.exit(1)
    if st.get("why"): say("⏸️", st["why"]); return
    free, code = st.get("free") or [], st.get("code") or ""
    if not free: say("✅ لا خانةَ فاضيةَ ليوتيوب في اليومين القادمين — ما في شغل"); return
    cfg = st.get("cfg") or {}; rest = int(cfg.get("rest_days") or 21)
    # 🧮 WP-981: لا يرفع أكثر من مقاعد الـ٢٤ ساعة (سقفُ خانات يومك) — الخادمُ يقولها في room
    rm = st.get("room") or {}
    if rm.get("room") is not None and int(rm["room"]) < a.max:
        say(f"🧮 مقاعدُ يوتيوب في آخر ٢٤ ساعة: {rm['room']} (رُفع {rm.get('used')} · السقف {rm.get('cap')})")
        a.max = max(0, int(rm["room"]))
    kinds = json.load(open(os.path.join(HERE, "kinds.json"), encoding="utf-8"))["kinds"]
    cutoff = (datetime.datetime.utcnow() - datetime.timedelta(days=rest)).isoformat()
    recent = st.get("recent") or []
    used_recent = {r.get("kind") for r in recent if str(r.get("slot_at") or "") >= cutoff}
    # 🚫🔁 WP-1773: كلُّ اللي نزل من الخادم (لا آخر 200) — برقم المنتج وبرقم ملفّ الفيديو · واللي عليه كتابة
    clips = st.get("clips")
    used_src = {str(x) for x in (clips or {}).get("ids") or []} | set((clips or {}).get("bad") or {})
    used_vid = {str(x) for x in (clips or {}).get("vids") or []}
    vid_key = lambda u: (re.search(r"/(\d{6,})\.mp4(?:$|\?)", str(u)) or [None, str(u)])[1]
    scans = [YT_SCANS]   # سقفُ ما يُفحص في الدورة (الوقت)
    off = st.get("off")   # 🗓️ WP-2057: كلماتُ اللي برّا موسمه من الخادم (lib/goodseason.js) — ما يُصطاد ولا يُرسم
    pool = [k for k in kinds if k["kind"] not in used_recent and not (off and re.search(off, k["search"]))]
    # 🔀 WP-931: خاناتُ الأكواد لا تحتاج أنواعًا — فخلوُّ الأنواع يوقف مقاطعَ المنتج وحدها لا الدورة
    is_code = lambda s: s.get("type") in ("codes", "card") and s.get("material")
    is_sh = lambda s: s.get("store") == "shein" and s.get("sh")   # 🔁👗 WP-1509: خانةُ شي إن مادّتُها من الخادم
    is_pp = lambda s: s.get("store") == "pp" and s.get("pp")      # 🛍️🎬 WP-1605: منتجٌ بسعره بعد الكود — مادّتُه من الخادم
    n_prod = sum(1 for s in free[: a.max] if not is_code(s) and not is_sh(s) and not is_pp(s))
    if not pool and n_prod: say("⏸️ كلُّ الأنواع نزلت على يوتيوب خلال أيام الراحة — أضِف أنواعًا لـ kinds.json (خاناتُ المنتج تفضى)")
    if n_prod or any(is_pp(s) for s in free[: a.max]):   # بلا سجلّ اللي نزل أو بلا قارئ كتابة ⇒ ما ينزل فيديو نون ما انفحص (الجرسُ يقول الخانةُ فاضية)
        import cliptext
        ok_t, why_t = cliptext.ready()
        if clips is None or not ok_t: say("⛔ مقاطعُ نون موقوفةٌ هالدورة:", "ما وصل سجلُّ اللي نزل" if clips is None else "قارئُ الكتابة ما اشتغل — " + str(why_t)); pool = []
    day = datetime.datetime.utcnow().strftime("%Y%m%d")
    rnd = random.Random("yt" + day)
    rnd.shuffle(pool)
    n_ae = max(0, n_prod - len(st.get("xvids") or []))   # ▶️ WP-1084: خاناتٌ يملؤها طابورُ إكس لا تُصطاد لها علي إكسبريس مسبقًا
    if pool and n_ae: prequeue(pool[: min(len(pool), 2 * n_ae + 2)])
    made = 0
    xq = list(st.get("xvids") or [])   # ▶️ WP-1084: مقاطعُ إكس أوّلًا في خانات المنتج (الأقدمُ أوّلًا)
    if xq: say(f"🐦 مقاطعُ إكس في الطابور: {len(xq)}")
    try:
        for i, slot in enumerate(free[: a.max]):
            if is_code(slot):
                n0 = len(REPORT); up = yt_code_slot(a, slot, code, day, rnd); made += up
                if not up: yt_fail(a, slot["at"], "other", last_warn(n0))   # 🏭 WP-1889
                continue
            if slot.get("why"): say("   ", slot["why"])
            if is_pp(slot):
                got_pp = yt_pp_fill(a, slot, day, rnd, free[i + 1:])
                if got_pp == "done": made += 1; continue
                if got_pp == "wait": continue
                say("   ↪️ مقطعُ السعر بعد الكود تعذّر — الخانةُ تاخذ مقطع منتج نون")
            if is_sh(slot):
                n0 = len(REPORT)
                if yt_shein_slot(a, slot, slot["sh"], day, rnd): made += 1; continue
                say("   ↪️ مقطعُ شي إن تعذّر — الخانةُ تاخذ نون"); yt_fail(a, slot["at"], "other", "شي إن: " + last_warn(n0))
            done, nwhy = False, {}   # 🏭 WP-1889: ليش طاحت مقاطعُ نون لهالخانة (سبب ⇒ كم مرّة)
            no = lambda w: nwhy.__setitem__(w, nwhy.get(w, 0) + 1)
            while xq and not done:
                n0 = len(REPORT)
                if yt_xvid_slot(a, slot, xq.pop(0), code, day, rnd): made += 1; done = True
                else: no("مقطعُ إكس: " + last_warn(n0)[:60])
            while pool and not done:
                k = pool.pop(0)
                say(f"▶️ خانة يوتيوب {slot['day']} {slot['hm']} ← النوع «{k['kind']}»")
                try:
                    cands = [c for c in find_videos(k["kind"], k["q"]) if str(c["id"]) not in used_src and vid_key(c["video"]) not in used_vid]
                except Exception as e:
                    say("   ⚠️ تعثّر الصيد:", e); no("تعثّر الصيد"); continue
                if not cands: no("نوعٌ بلا فيديو جديد")
                got = []
                for c in cands:
                    if scans[0] <= 0: break
                    tmp = tempfile.mkdtemp(prefix="yt")
                    src = os.path.join(tmp, "src.mp4")
                    if not download(c["video"], src): say("   ⚠️ ما نزل الفيديو"); no("الفيديو ما نزل"); continue
                    p = probe(src)
                    if not p or p[2] < 6:
                        say("   ⚠️ فيديو قصيرٌ أو تالف"); no("فيديو قصير أو تالف")
                        if p and not a.dry:   # 🏭 WP-1889: القصيرُ ما يطول ⇒ ما ينفحص كلَّ تشغيل (التالفُ يمكن تنزيلُه انقطع)
                            try: api_post("/api/yt/clip", {"id": str(c["id"]), "why": f"قصير ({p[2]:.0f}ث)"})
                            except Exception as e: say("   ⚠️ ما انحفظ حكمُه:", repr(e)[:80])
                        continue
                    scans[0] -= 1
                    try: clean, share, sample = yt_clean(src, tmp, *p)
                    except Exception as e: say("   ⚠️ ما انفحصت كتابتُه:", repr(e)[:120]); no("ما انفحصت كتابتُه"); continue
                    if not clean:
                        say(f"   🔤 عليه كتابة ({share:.0%} من لقطاته «{sample}») — ما ينزل"); no("فيديو عليه كتابة")
                        if not a.dry:
                            try: api_post("/api/yt/clip", {"id": str(c["id"]), "why": f"عليه كتابة ({share:.0%})"})
                            except Exception as e: say("   ⚠️ ما انحفظ حكمُه:", repr(e)[:80])
                        continue
                    got.append((c, tmp, src, p))
                    if p[1] >= p[0] or len(got) >= 2: break
                got.sort(key=lambda g: (0 if g[3][1] >= g[3][0] else 1))
                for c, tmp, src, p in got:
                    hook = rnd.choice(k["hooks"])
                    png = os.path.join(tmp, "ov.png"); wav = os.path.join(tmp, "m.wav"); out = os.path.join(tmp, "out.mp4")
                    overlay(png, hook[0], hook[1], k["search"], code, y0=YT_BAND_Y)
                    subprocess.run([sys.executable, os.path.join(HERE, "music.py"), "8.75", str(rnd.randint(1, 10**6)), wav], check=True, capture_output=True)
                    path, err = render_yt(src, png, wav, out, *p)
                    if not path: say("   ⚠️ تعثّر الرسم:", err); no("تعثّر الرسم"); continue
                    key = f"YS-{day}-{k['kind']}-{c['id'][-6:]}"
                    title = hook[0] + " " + hook[1]
                    if a.dry:
                        say(f"   🧪 جافّ: {key} · {os.path.getsize(path)//1000}KB · {p[0]}x{p[1]} {p[2]:.0f}ث"); done = True; break
                    cl = api_post("/api/yt/claim", {"key": key, "type": "product", "kind": k["kind"], "title": title, "search": k["search"],
                                                    "tags": k.get("tags") or [], "src_id": c["id"], "at": slot["at"], "sheet": yt_sheet(path)})
                    if cl.get("bad"): say("   👀", cl.get("why")); no("المراجع رفض الفيديو"); continue   # WP-2053: الثاني يتجرّب
                    if not cl.get("ok"):
                        say("   ⚠️ الخادم ما حجز:", cl.get("why") or cl)
                        if cl.get("stop"): raise YtStop(cl.get("why"))
                        yt_fail(a, slot["at"], "noon", cl.get("why") or "الخادم ما حجز")
                        done = True; break
                    try:
                        vid, ust = yt_upload(path, cl)
                    except Exception as e:
                        d = api_post("/api/yt/done", {"key": key, "why": str(e)[:280]})
                        say("   ⛔ تعذّر الرفع ليوتيوب:", e)
                        if (d or {}).get("stop"): raise YtStop("يوتيوب أوقف الرفع لحدّه — الباقي ينتظر مقعدًا")
                        yt_fail(a, slot["at"], "upload", str(e))
                        done = True; break
                    api_post("/api/yt/done", {"key": key, "video_id": vid})
                    used_src.add(str(c["id"])); used_vid.add(vid_key(c["video"]))
                    yt_keep(key, path)   # 🎞️ WP-1102
                    say(f"   ✅ رُفع: https://www.youtube.com/shorts/{vid} ({ust}) ← {cl.get('publish_at') or 'الآن'}")
                    made += 1; done = True; break
                if not done: say(f"   ↪️ «{k['kind']}» بلا فيديو صالح — النوعُ التالي")
            if not done: yt_fail(a, slot["at"], "noon", " · ".join(f"{w} ({n})" for w, n in sorted(nwhy.items(), key=lambda x: -x[1])[:3]) or "ما بقي نوعٌ يتجرّب")
    except YtStop as e:
        say("⏳", e, "— وقفتُ الدفعة؛ الخاناتُ الباقيةُ فاضيةٌ والخادمُ يوقظني حين يتحرّر مقعد")
    say(f"🏁 يوتيوب: رُفع {made} من {min(len(free), a.max)}")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dry", action="store_true"); ap.add_argument("--max", type=int, default=2)
    ap.add_argument("--to", choices=["tiktok", "youtube"], default="tiktok")   # ▶️ WP-878
    a = ap.parse_args()
    if not TT_KEY: say("⛔ لا مفتاحَ مقاطع (TT_BOT_KEY)"); sys.exit(1)
    if a.to == "youtube": return main_youtube(a)
    st = api("/api/tt/product/state")
    if not st.get("ok"): say("⛔ ما وصل حالُ الخادم:", st); sys.exit(1)
    if st.get("why"): say("⏸️", st["why"]); return
    free, code = st.get("free") or [], st.get("code") or ""
    if not free: say("✅ لا خانةَ فاضيةَ في اليومين القادمين — ما في شغل"); return
    cfg = st.get("cfg") or {}; rest = int(cfg.get("rest_days") or 21)
    kinds = json.load(open(os.path.join(HERE, "kinds.json"), encoding="utf-8"))["kinds"]
    cutoff = (datetime.datetime.utcnow() - datetime.timedelta(days=rest)).isoformat()
    recent = st.get("recent") or []
    used_recent = {r.get("kind") for r in recent if str(r.get("slot_at") or "") >= cutoff}
    used_src = {str(r.get("src_id")) for r in recent}
    pool = [k for k in kinds if k["kind"] not in used_recent]
    if not pool: say("⏸️ كلُّ الأنواع نزلت خلال أيام الراحة — أضِف أنواعًا لـ kinds.json"); return
    day = datetime.datetime.utcnow().strftime("%Y%m%d")
    rnd = random.Random(day)
    rnd.shuffle(pool)
    prequeue(pool[: min(len(pool), 2 * a.max + 2)])
    made = 0
    for slot in free[: a.max]:
        done = False
        while pool and not done:
            k = pool.pop(0)
            say(f"🎯 خانة {slot['day']} {slot['hm']} ← النوع «{k['kind']}»")
            try:
                cands = [c for c in find_videos(k["kind"], k["q"]) if c["id"] not in used_src]
            except Exception as e:
                say("   ⚠️ تعثّر الصيد:", e); continue
            # 📐 نُنزّل حتى أربعة ونفضّل الطوليّ: العرضيُّ يصغر في الشاشة وقد تتسرّب ترجمتُه
            got = []
            for c in cands[:6]:
                tmp = tempfile.mkdtemp(prefix="tp")
                src = os.path.join(tmp, "src.mp4")
                if not download(c["video"], src): say("   ⚠️ ما نزل الفيديو"); continue
                p = probe(src)
                if not p or p[2] < 6: say("   ⚠️ فيديو قصيرٌ أو تالف"); continue
                got.append((c, tmp, src, p))
                if p[1] >= p[0] or len(got) >= 4: break
            got.sort(key=lambda g: (0 if g[3][1] >= g[3][0] else 1))
            for c, tmp, src, p in got:
                hook = rnd.choice(k["hooks"])
                png = os.path.join(tmp, "ov.png"); wav = os.path.join(tmp, "m.wav"); out = os.path.join(tmp, "out.mp4")
                overlay(png, hook[0], hook[1], k["search"], code)
                subprocess.run([sys.executable, os.path.join(HERE, "music.py"), "8.75", str(rnd.randint(1, 10**6)), wav], check=True, capture_output=True)
                b64, err = render(src, png, wav, out, *p)
                if not b64: say("   ⚠️ تعثّر الرسم:", err); continue
                key = f"PR-{day}-{k['kind']}-{c['id'][-6:]}"
                title = hook[0] + " " + hook[1]
                if a.dry:
                    say(f"   🧪 جافّ: {key} · {len(b64)//1000}k حرف · {p[0]}x{p[1]} {p[2]:.0f}ث"); done = True; break
                up = api_post("/api/tt/vid/upload", {"key": key, "mp4": "data:video/mp4;base64," + b64})
                if not (up.get("ok") or up.get("id")): say("   ⚠️ رفض الإيداع:", up.get("error") or up); continue
                add = api_post("/api/tt/product/add", {"key": key, "kind": k["kind"], "title": title, "search": k["search"],
                                                       "tags": k.get("tags") or [], "src_id": c["id"], "at": slot["at"]})
                if not add.get("ok"): say("   ⚠️ ما دخل الطابور:", add.get("why") or add); continue
                say(f"   ✅ دخل الطابور: {title} ← {add.get('day')} {add.get('hm')}")
                made += 1; done = True; break
            if not done: say(f"   ↪️ «{k['kind']}» بلا فيديو صالح — النوعُ التالي")
    say(f"🏁 رُسم وأُدخل {made} من {min(len(free), a.max)}")

if __name__ == "__main__":
    main()
