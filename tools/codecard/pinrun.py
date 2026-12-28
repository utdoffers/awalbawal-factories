#!/usr/bin/env python3
# 📌🏭 ═══ WP-1803 — خطوةُ بنترست في مصنع ty-cards ═══
#   ① GET /api/pinterest/card/todo ⇐ الصورُ اللي تنتظر الرسم ببصمتها ② pincard.render_pin ③ POST /api/pinterest/card/upload
#   عيبٌ مقيس (صورةُ منتجٍ ما نزلت · نصٌّ طالع) ⇒ POST /api/pinterest/card/reject بسببه، والخادمُ يجهّز غيرها.
#   عطبُ كودٍ أو انقطاع ⇒ «فشل» عشان إعادةُ النداء (lib/nidaa.js) ترجّعها. لا ينشر شيئًا. السرّ TT_BOT_KEY نفسُه.
import base64, os, sys, time
from run import api, api_post, fetch_img, say

DRY = "--dry" in sys.argv


def post(send):
    """نداءُ رفعٍ بإعادةٍ وحدة عند 5xx أو الانقطاع."""
    for n in (1, 2):
        try: st, r = send()
        except Exception as e: st, r = 0, {"why": repr(e)[:160]}
        if (st == 0 or st >= 500) and n == 1: time.sleep(10); continue
        return st, (r if isinstance(r, dict) else {})


def main():
    st, t = api("/api/pinterest/card/todo?ideas=1")   # 💡 WP-1944: ideas=1 = «أعرف شكلَي الأفكار» — المصنعُ الأقدم ما يقولها فما يستلمها
    if st != 200 or not t.get("ok"): say("⛔ pinterest/card/todo ردّ", st, t); return 1
    items = t.get("items") or []
    if not items: say("📌 بنترست: لا صورة تنتظر الرسم"); return 0
    bad = 0
    for it in items:
        tag = "%s · %s" % (it.get("head"), " + ".join(p.get("name") or "" for p in it.get("items") or []))
        try:
            from pincard import render_pin
            jpg, why, item = render_pin(it, fetch_img)
        except Exception as e:
            bad += 1; say("   ❌ 📌", tag, "رسمُها تعذّر:", repr(e)[:200]); continue
        if DRY:
            if jpg: os.makedirs("out", exist_ok=True); open(os.path.join("out", "pin_%s.jpg" % it["id"]), "wb").write(jpg)
            say("   🖌️ 📌", tag, why or "%dKB (جافّ)" % (len(jpg) // 1024)); continue
        if why:
            body = {"id": it["id"], "sig": it["sig"], "why": why, **({"item": item} if item is not None else {})}
            st2, r = post(lambda: api_post("/api/pinterest/card/reject", body))
            say("   🚫 📌", tag, "·", why, "" if st2 in (200, 409) else "(الردّ ما وصل %s)" % st2)
            if st2 not in (200, 409): bad += 1
            continue
        st2, r = post(lambda: api_post("/api/pinterest/card/upload", {"id": it["id"], "sig": it["sig"], "jpg": base64.b64encode(jpg).decode()}))
        if st2 == 200 and r.get("ok"): say("   ✅ 📌", tag, "%dKB" % (len(jpg) // 1024))
        elif st2 == 409: say("   ⏭️ 📌", tag, r.get("why") or "ما عادت تنتظر")
        else: bad += 1; say("   ❌ 📌", tag, st2, r.get("why") or r)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
