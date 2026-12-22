#!/usr/bin/env python3
# 🏭🖼️ ═══ WP-732(٨) — مصنعُ بطاقات حملات ترينديول «قبل وبعد» (GitHub Actions) ═══
#   ① GET  /api/tycamp/cards/todo   ⇐ حملاتُ اليوم بمنتجها (قرأه التابلت من بحث trendyol.sa) + بصمتُه
#   ② ما ليس ببصمة اليوم ⇐ ينزّل صورة المنتج (cdn.dsmcdn.com) ⇐ يرسم (render_ty) ⇐ JPEG
#   ③ POST /api/tycamp/cards/upload  ⇐ تُقبل ببصمة اليوم وحدها
# ⚖️ لا ينشر شيئًا. منشورُ العصر يأخذ البطاقات إن وُجدت، وإلّا نصًّا كما كان. السرّ TT_BOT_KEY نفسُه.
# 🧡 WP-980: وصورةُ التجميعة الواحدة (أقوى ٤ منتجات) — `pack` في ردّ todo ⇐ tcpack.py ⇐ upload cid=pack
# 🏷️ WP-960: ومعها تصميمُ تجميعة ماركات ترينديول — /api/tybrands/card/todo ⇐ tbcard.py (كروم) ⇐ /api/tybrands/card/upload
import base64, os, sys, time
from render import render_ty
from run import api, api_post, fetch_img, say

DRY = "--dry" in sys.argv

# 🔁 WP-1245 (طلبه 2026-11-25 «افتح سجل التشغيلة وصلّح المصنع»): قِيس 101 تشغيلة من 17/11 — 3 «فشلت» وما ضاع تصميم:
#   مرّتين ردّ الرفع 409 «البصمةُ تغيّرت أثناء الرسم — تُعاد في الدورة القادمة» (23/11 12:15 و 24/11 00:35 رياض)
#   ومرّة 500 «D1_ERROR: Network connection lost» (20/11 09:14) — وكلُّها رسمتها إعادةُ النداء (WP-1037) بعد 6–7 دقايق.
#   فالـ409 ما عاد «فشل»: يُسحب todo من جديد ويُرسم اللي تغيّر في نفس التشغيلة (ROUNDS جولات)، والـ5xx/الانقطاع يُعاد رفعُه مرّة.
#   وإن ما ثبتت البصمةُ بعد آخر جولة ⇒ تطلع «فشل» كما كانت، عشان حارسُ إعادة النداء (lib/nidaa.js) يرجّعها — شبكةُ الأمان باقية.
STALE = []                 # ما ردّ 409 في الجولة الحاليّة
ROUNDS = 3                 # جولةٌ أولى + إعادتان
WAIT_S = (30, 60)          # الانتظارُ قبل الإعادة الأولى ثمّ الثانية (ثوانٍ)
UP_RETRY_S = 10            # الانتظارُ قبل إعادة رفعٍ ردّ 5xx أو انقطع

def upload(send, tag):
    """رفعٌ واحد — `send` نداءُ api_post نفسُه (بمساره مكتوبًا عند المنادي: حارسُ test_wp360 يقرأ الأبواب من نصّ الملفّ) ⇒ (حكم, st, r): True رُفع · None البصمةُ تغيّرت (يُسجَّل في STALE — لا فشل) · False فشلٌ حقيقيّ.
    5xx أو انقطاع ⇒ إعادةٌ مرّةً واحدة بعد UP_RETRY_S."""
    for n in (1, 2):
        try:
            st2, r = send()
        except Exception as e:
            st2, r = 0, {"why": repr(e)[:160]}
        r = r if isinstance(r, dict) else {}
        if st2 == 200 and r.get("ok"): return True, st2, r
        if st2 == 409: STALE.append(tag); return None, st2, r
        if n == 1 and (st2 == 0 or st2 >= 500):
            say("   ↻", tag, st2, str(r.get("why") or r.get("error") or "")[:120], f"— أعيد الرفع بعد {UP_RETRY_S} ث")
            time.sleep(UP_RETRY_S); continue
        return False, st2, r

def main():
    # WP-732(٩): متى ولماذا شُغّل (والعنوانُ يصل مبسَّطًا: بلا حروفٍ تركيّة لا يرسمها الخطّ) — قِيس 2026-10-16 أنّ البطاقة رُسمت 18:33 رياضًا والمنشورُ 16:00 (جدولةُ GitHub تتأخّر)
    say(f"⏱️ {time.strftime('%Y-%m-%d %H:%M:%SZ', time.gmtime())} · {os.environ.get('GITHUB_EVENT_NAME', 'local')} · {os.environ.get('GITHUB_EVENT_SCHEDULE', '')}")
    up = 0; crash = 0   # 🧱 WP-1723: crash = بطاقاتٌ انهار رسمُها (عطبُ كود) — تطلع «فشل» ولو انرفع غيرُها
    for rnd in range(1, ROUNDS + 1):   # 🔁 WP-1245: الجولةُ الثانية والثالثة ترسم بس اللي ما صار «fresh» (اللي انرفع يرجع fresh من todo)
        del STALE[:]
        tb_ok = brands()
        st, t = api("/api/tycamp/cards/todo")
        if st != 200 or not t.get("ok"):
            # 🔁 WP-1245 (المراجع ⚠️): في جولة إعادة = فيه 409 ما انرسم ⇒ فشل عشان إعادة النداء ترجّعها (لا نجاح كاذب)
            say("⛔ tycamp/cards/todo ردّ", st, t); sys.exit(0 if (tb_ok and not STALE and rnd == 1) else 1)
        th_ok = thread_cards(t.get("lead"), t.get("rest"))   # 🧵 WP-986: صورتا الثريد أوّلًا — هما اللي تنزلان يوم فيه ماركةُ اليوم
        td_ok = td_cards(t.get("td") or [])   # 🖼️ WP-1063: خاناتُ يوم ترينديول (7:30 · 8:30 · 1:30 · 5:00)
        pk_ok = pack(t.get("pack"))   # 🧡 WP-980: صورةُ التجميعة — تنزل يوم بلا ماركة اليوم
        items = t.get("items") or []
        need = [i for i in items if not i.get("fresh")]
        say(f"🟠 حملات اليوم بمنتج: {len(items)} · تحتاج رسمًا: {len(need)} · التصميم {t.get('layout')}")
        fail = 0
        for it in need:
            p = fetch_img(it.get("img"))
            if p is None:
                fail += 1; say("   ❌", it.get("store"), "صورةُ المنتج لم تُنزَّل — لا بطاقة"); continue
            try: jpg = render_ty(it, product=p)
            except Exception as e:   # 🧱 WP-1723: بطاقةٌ ما انرسمت تنعدّ فشلًا بسببها — والباقي يكمل (كانت تطيّح التشغيلةَ كلَّها)
                fail += 1; crash += 1; say("   ❌", it.get("store"), "رسمُ البطاقة تعذّر:", repr(e)[:200]); continue
            tag = f"{it.get('store')} · {it.get('now')}/{it.get('was')}"
            if DRY:
                os.makedirs("out", exist_ok=True)
                open(os.path.join("out", "ty_" + str(abs(hash(it["cid"]))) + ".jpg"), "wb").write(jpg)
                say("   🖌️", tag, f"{len(jpg)//1024}KB (جافّ)"); continue
            res, st2, r = upload(lambda: api_post("/api/tycamp/cards/upload", {"cid": it["cid"], "sig": it["sig"], "jpg": base64.b64encode(jpg).decode()}), tag)
            if res: up += 1; say("   ✅", tag, f"{len(jpg)//1024}KB")
            elif res is None: say("   🔁", tag, st2, r.get("why") or r)
            else: fail += 1; say("   ❌", tag, st2, r.get("why") or r)
            time.sleep(0.3)
        if not STALE: break
        if rnd < ROUNDS:
            w = WAIT_S[min(rnd - 1, len(WAIT_S) - 1)]
            say(f"🔁 البصمةُ تغيّرت أثناء رسم {' · '.join(STALE)} — أسحب من جديد وأرسم بعد {w} ث (جولة {rnd + 1}/{ROUNDS})")
            time.sleep(w)
    say(f"🧾 رُسمت ورُفعت {up} · فشلت {fail}")
    try:   # 🖼️ WP-1367: صورُ المنتجات اللي ما ملأت مكانها بعد القصّ — تنكتب ولا توقف المنشور (Q2042 «مابي شي يطيح»)
        import tyimg
        if tyimg.SMALL: say("🖼️ صور صغيرة بعد القياس:\n   " + "\n   ".join(tyimg.SMALL))
        else: say("🖼️ كلُّ صور المنتجات تملأ مكانها")
    except Exception as e:
        say("   ⚠️ ملخّص الصور:", repr(e)[:120])
    if STALE:
        say(f"⚠️ البصمةُ ما ثبتت بعد {ROUNDS} جولات ({' · '.join(STALE)}) — أطلع «فشل» عشان إعادةُ النداء ترجّعها"); sys.exit(1)
    if crash or (fail and not up) or not pk_ok or not th_ok or not td_ok: sys.exit(1)

def td_cards(items):
    """🖼️ WP-1063 — تصاميمُ خانات يوم ترينديول ببصمة نصّها (cid=td_am1 · td_am2 · td_rest · td_gen):
    «lead» ⇒ قالبُ ماركة اليوم · «rest» ⇒ قائمةُ العروض. أيُّ عيبٍ مقيس ⇒ لا رفع (تنزل بصور منتجاتها لا بصورةٍ غلط)."""
    if not items: return True
    try:
        from tclead import render_lead, render_rest, render_grid   # 🧱 WP-1297
    except Exception as e:
        say("   ❌ 🖼️ tclead تعذّر:", repr(e)[:200]); return False
    ok = True
    for it in items:
        cid = it.get("cid")
        if it.get("fresh"): say(f"🖼️ {cid}: مرسومةٌ ببصمة نصّها"); continue
        try:
            k = it.get("kind")
            jpg, why = render_grid(it, fetch_img) if k == "grid" else render_lead(it, fetch_img) if k == "lead" else render_rest(it, fetch=fetch_img)   # 🧱 WP-1297 · 🖼️ WP-1064
        except Exception as e:
            say(f"   ❌ 🖼️ {cid}:", repr(e)[:200]); ok = False; continue
        tag = (it.get("brand") or "") + f" · {len(it.get('items') or it.get('rows') or it.get('cells') or [])}"
        if why: say(f"   🚫 🖼️ {cid}", tag, "·", why); ok = False; continue
        if DRY:
            os.makedirs("out", exist_ok=True); open(os.path.join("out", f"{cid}.jpg"), "wb").write(jpg)
            say(f"   🖌️ 🖼️ {cid}", tag, f"{len(jpg)//1024}KB (جافّ)"); continue
        res, st2, r = upload(lambda: api_post("/api/tycamp/cards/upload", {"cid": cid, "sig": it["sig"], "jpg": base64.b64encode(jpg).decode()}), f"🖼️ {cid}")
        if res: say(f"   ✅ 🖼️ {cid}", tag, f"{len(jpg)//1024}KB")
        elif res is None: say(f"   🔁 🖼️ {cid}", tag, st2, r.get("why") or r)
        else: say(f"   ❌ 🖼️ {cid}", tag, st2, r.get("why") or r); ok = False
    return ok

def thread_cards(lead, rest):
    """🧵 WP-986 — صورتا ثريد حملات ترينديول ببصمة اليوم (cid=lead · rest). أيُّ عيبٍ مقيس ⇒ لا رفع (التغريدةُ بلا صورة لا بصورةٍ غلط)."""
    if not lead: say("🧵 ماركةُ اليوم: ما فيه ماركة معروفة بثلاثة أقسام مقروءة — تنزل التجميعة"); return True
    ok = True
    try:
        from tclead import render_lead, render_rest
    except Exception as e:
        say("   ❌ 🧵 tclead تعذّر:", repr(e)[:200]); return False
    for cid, it, fn in (("lead", lead, lambda x: render_lead(x, fetch_img)), ("rest", rest, render_rest)):
        if not it: continue
        if it.get("fresh"): say(f"🧵 {cid}: مرسومةٌ ببصمة اليوم"); continue
        try:
            jpg, why = fn(it)
        except Exception as e:
            say(f"   ❌ 🧵 {cid}:", repr(e)[:200]); ok = False; continue
        tag = (it.get("brand") or "") + f" · {len(it.get('items') or it.get('rows') or [])}"
        if why: say(f"   🚫 🧵 {cid}", tag, "·", why); ok = False; continue
        if DRY:
            os.makedirs("out", exist_ok=True); open(os.path.join("out", f"tc{cid}.jpg"), "wb").write(jpg)
            say(f"   🖌️ 🧵 {cid}", tag, f"{len(jpg)//1024}KB (جافّ)"); continue
        res, st2, r = upload(lambda: api_post("/api/tycamp/cards/upload", {"cid": cid, "sig": it["sig"], "jpg": base64.b64encode(jpg).decode()}), f"🧵 {cid}")
        if res: say(f"   ✅ 🧵 {cid}", tag, f"{len(jpg)//1024}KB")
        elif res is None: say(f"   🔁 🧵 {cid}", tag, st2, r.get("why") or r)
        else: say(f"   ❌ 🧵 {cid}", tag, st2, r.get("why") or r); ok = False
    return ok

def pack(it):
    """🧡 WP-980 — صورةُ تجميعة الحملات (أقوى ٤) ببصمة اليوم. أيُّ عيبٍ مقيس ⇒ لا رفع والمنشورُ بالبطاقات كما كان. True إن لم يفشل شيء."""
    if not it: say("🧡 التجميعة: ما فيه منتجين من ماركتين مقروءين بعد"); return True
    if it.get("fresh"): say("🧡 التجميعة: مرسومةٌ ببصمة اليوم"); return True
    try:
        from tcpack import render_pack
        jpg, why = render_pack(it, fetch_img)
    except Exception as e:
        say("   ❌ 🧡 رسمُ التجميعة تعذّر:", repr(e)[:200]); return False
    tag = " · ".join(f"{p.get('brand')} {p.get('now')}/{p.get('was')}" for p in (it.get("items") or []))
    if why:
        say("   🚫 🧡", tag, "·", why); return False
    if DRY:
        os.makedirs("out", exist_ok=True); open(os.path.join("out", "tcpack.jpg"), "wb").write(jpg)
        say("   🖌️ 🧡", tag, f"{len(jpg)//1024}KB (جافّ)"); return True
    res, st2, r = upload(lambda: api_post("/api/tycamp/cards/upload", {"cid": "pack", "sig": it["sig"], "jpg": base64.b64encode(jpg).decode()}), "🧡 التجميعة")
    if res: say("   ✅ 🧡", tag, f"{len(jpg)//1024}KB"); return True
    if res is None: say("   🔁 🧡", tag, st2, r.get("why") or r); return True   # 🔁 WP-1245: STALE تعيد الجولة
    say("   ❌ 🧡", tag, st2, r.get("why") or r); return False

def brands():
    """🏷️ تصميمُ تجميعة ماركات ترينديول — 12:00 ومساراتُ «الماركة الثانية» (WP-1330): كلُّ ما ما انرسم ببصمته. يعيد True إن لم يكن فيه فشل."""
    ok = True
    for _ in range(6):   # 🏷️ WP-1330: todo يرجع أوّلَ تصميمٍ ما انرسم — 12:00 ثمّ ② ③ ④ ⑤
        r = brand_one()
        if r is None: return ok
        ok = ok and r
        if r is False: return False
    return ok

def brand_one():
    """تصميمٌ واحد ⇒ True رُسم · False فشل · None ما بقي شيء."""
    st, t = api("/api/tybrands/card/todo")
    if st != 200 or not t.get("ok"):
        say("⛔ tybrands/card/todo ردّ", st, t); return False
    it = t.get("item")
    if not it: say("🏷️ تجميعة الماركات:", t.get("why") or "لا شيء اليوم"); return None
    if t.get("fresh"): say("🏷️ تجميعة الماركات: مرسومةٌ ببصمة اليوم"); return None
    try:
        from tbcard import render_tb
        jpgs, broken, why = render_tb(it, fetch_img)   # 🖼️ WP-1367: صفحاتٌ 4:5 · صورُها مقصوصة على المنتج (tyimg)
    except Exception as e:
        say("   ❌ رسمُ تصميم الماركات تعذّر:", repr(e)[:200]); return False
    if why or not jpgs:
        say("   🚫 🏷️", it.get("key") or it.get("day"), "·", why or "ما انرسمت صفحة"); return False   # لا رفع ⇒ تنزل بصور منتجاتها (tbJobImages)
    jpg = jpgs[0]
    tag = f"{it.get('key') or it.get('day')} · {it.get('hl')} · {len(it.get('items') or [])} منتجات · صورٌ ما حمّلت {broken}"   # nocount: سجل — يُطبع في سجلّ المصنع بس (say) ولا يُرسم
    if DRY:
        os.makedirs("out", exist_ok=True)
        for n, j in enumerate(jpgs, 1): open(os.path.join("out", f"tybrands-{it.get('key') or 'main'}-p{n}.jpg"), "wb").write(j)
        say("   🖌️", tag, f"{len(jpgs)} صفحة (جافّ)"); return None
    res, st2, r = upload(lambda: api_post("/api/tybrands/card/upload", {"sig": it["sig"], "jpg": base64.b64encode(jpg).decode(),
                                                                         "more": [base64.b64encode(j).decode() for j in jpgs[1:]]}), "🏷️ الماركات")
    if res: say("   ✅ 🏷️", tag, f"{len(jpgs)} صفحة · {sum(len(j) for j in jpgs)//1024}KB"); return True
    if res is None: say("   🔁 🏷️", tag, st2, r.get("why") or r); return None   # 🔁 WP-1245: STALE تعيد الجولة
    say("   ❌ 🏷️", tag, st2, r.get("why") or r); return False

if __name__ == "__main__":
    main()
