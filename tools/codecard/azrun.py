#!/usr/bin/env python3
# 🏭🏷️ ═══ WP-962 (D-259) — مصنعُ تصميم تجميعة ماركات أمازون (GitHub Actions · az-cards.yml) ═══
#   ① GET  /api/azbrands/card/todo   ⇐ القائمةُ المحسومة اليوم (قبل 18:30 بنصف ساعة) بصفحاتها + بصمتُها
#      🛒 WP-966: ثمّ /api/azgrocery/card/todo — تجميعةُ بقالة أمازون (قبل 15:00 بنصف ساعة) بقالب ag1
#      🏷️ WP-967: ثمّ /api/aebrands/card/todo — ماركاتُ علي إكسبريس (قبل 10:30 بنصف ساعة) بقالب ae1
#      📺 WP-969: ثمّ /api/aeguide/card/todo — دليلُ شراء علي إكسبريس (قبل 23:30 بنصف ساعة)
#   ② ليست ببصمة اليوم ⇐ تُرسم كلُّ صفحة (azcard.py · كروم) ⇐ JPEG 2160×2700
#   ③ POST /api/azbrands/card/upload ⇐ صفحةً صفحة (تُقبل ببصمة القائمة وحدها)
#   ✈️ WP-1603: ثمّ /api/flightday/card/todo — تصميمُ منشور التذاكر (الخلطة ~17:10 · النشر 18:00) بـPillow (fdcard.py)
#   📱 WP-1312: ثمّ /api/dayapp/card/todo — تصميمُ «تطبيق اليوم» (الاختيار 20:45 · النشر 22:00) بـPillow (dacard.py)
#   🖼️ WP-973: قبل الرفع يُصغَّر العنوانُ حتى يدخل (أو سطرين) وتضيق البطاقاتُ درجةً إن طالت · وأيُّ عيبٍ باقٍ ⇐ لا رفع
# ⚖️ لا ينشر شيئًا. التجميعةُ تأخذ التصميمَ إن اكتمل، وإلّا صورَ المنتجات كما كانت. السرّ TT_BOT_KEY نفسُه.
import base64, os, sys, time
from run import api, api_post, say

DRY = "--dry" in sys.argv


# 🛒 WP-966: المصنعُ نفسُه يرسم تجميعتين — ماركات أمازون (18:00) وبقالة أمازون (14:30) — كلٌّ ببابها وقالبها
# (الأبوابُ مكتوبةً بحرفها — test_wp360 يقرأ كلَّ api(...) ويقارنه بأبواب المفتاح المسمّاة)
KINDS = [("azbrands", lambda: api("/api/azbrands/card/todo"), lambda b: api_post("/api/azbrands/card/upload", b), "🏷️", "az"),
         ("azgrocery", lambda: api("/api/azgrocery/card/todo"), lambda b: api_post("/api/azgrocery/card/upload", b), "🛒", "ag"),
         # 🏷️ WP-967: ماركاتُ علي إكسبريس (10:00 الحسم · 10:30 النشر) بقالب ae1
         ("aebrands", lambda: api("/api/aebrands/card/todo"), lambda b: api_post("/api/aebrands/card/upload", b), "🏷️", "ae"),
         # 📺 WP-969: دليلُ شراء علي إكسبريس (23:00 الحسم · 23:30 النشر) بقالب ae1 وعنوان الدليل
         ("aeguide", lambda: api("/api/aeguide/card/todo"), lambda b: api_post("/api/aeguide/card/upload", b), "📺", "ag2"),
         # 📗 WP-1207: دليلُ شراء أمازون (16:00 الحسم · 16:30 النشر) بقالب gd2
         ("azguide", lambda: api("/api/azguide/card/todo"), lambda b: api_post("/api/azguide/card/upload", b), "📗", "zg"),
         # 🧮 WP-1870: «احسبها صح… وفّر صح» (17:00 الحسم · 17:30 النشر) بقالب sz1
         ("azsize", lambda: api("/api/azsize/card/todo"), lambda b: api_post("/api/azsize/card/upload", b), "🧮", "sz"),
         # 🆚 WP-1951: المقارنة اليومية (11:00 الحسم · 11:30 النشر) بقالب vs1
         ("azvs", lambda: api("/api/azvs/card/todo"), lambda b: api_post("/api/azvs/card/upload", b), "🆚", "vs"),
         # ➕ WP-995: بطاقاتُ المرافق (الصيدة + ما يكمّلها) بقالب cp1 — عدّةُ بطاقاتٍ في الدورة (لكلِّ صيدةٍ بطاقة)
         ("companion", lambda: api("/api/companion/card/todo"), lambda b: api_post("/api/companion/card/upload", b), "➕", "cp"),
         # 🖼️ WP-1005 (D-295): بطاقةُ التجميعة المخلوطة (الصبح 10:00 · المغرب 19:00) بقالب mx1 — بندٌ لكلِّ خانة ببصمة خطّتها
         ("mixcard", lambda: api("/api/mixcard/card/todo"), lambda b: api_post("/api/mixcard/card/upload", b), "🧺", "mx")]


# 🖼️ WP-1015: الأبوابُ التي تقبل «صفحة انمنعت» (lib/azcard.js acUpload · blocked) — فيعرف الخادمُ فورًا أنّ التصميمَ ناقصٌ وسببَه،
#   فتنزل الصفحاتُ السليمة تصميمًا والممنوعةُ بصور منتجاتها، ويرنّ الجرس «card_short». المرافقُ والمخلوطةُ لهما أبوابٌ غيرُها.
#   🖼️ WP-1208: ومع البلاغ أرقامُ بطاقات المنتجات الصغيرة فعلًا (`small`) ⇒ الخادمُ يطلّعها من القائمة ويدخل بديلُها ويُنادى المصنعُ من جديد.
#   🖼️ WP-1210: وبطاقةُ المخلوطة/متجر اليوم (mixcard) تبلّغ كذلك بخانتها — صورةٌ ما نزلت ⇒ منتجُها يطلع ويدخل بديلُه من منتجات المتجر نفسِه.
BLOCK_REPORT = {"azbrands", "azgrocery", "aebrands", "aeguide", "azguide", "azsize", "azvs", "mixcard", "companion"}   # 🖼️ WP-1363: والمرافقُ — ممنوعةٌ تنحفظ بسببها وما تنطلب كلَّ دورة


def one(route, todo, upload, icon, pre):
    st, t = todo()
    if st != 200 or not t.get("ok"):
        say(f"⛔ {route}/card/todo ردّ", st, t); return None
    items = t.get("items") or []
    if not items:
        say(f"{icon} لا تصميمَ مطلوب الآن:", t.get("why") or "—"); return (0, 0)
    # ➕ WP-995: كلُّ بندٍ ينتظر يُرسم (التجميعاتُ بندٌ واحدٌ كما كانت · والمرافقُ بطاقةٌ لكلِّ صيدة)
    todo_items = [x for x in items if not x.get("fresh")]
    if not todo_items:
        say(f"{icon} تصميمُ اليوم مرسومٌ ببصمته", items[0].get("sig")); return (0, 0)
    from azcard import render_az
    up = fail = held = 0
    for it in todo_items:
      say(f"{icon} {it.get('hl')} · {sum(len(p['items']) for p in it['pages'])} منتجات · {len(it['pages'])} صفحة · التصميم {t.get('layout')}")
      for page, jpg, broken, over, small in render_az(it):
        tag = f"صفحة {page}/{len(it['pages'])} · {len(jpg)//1024}KB" + (f" · ⚠️ {broken} صورة ما نزلت" if broken else "")
        # 🖼️ WP-973: صفحةٌ فيها عيبٌ يراه القارئ (عنوانٌ طالع برّا · حرفٌ مقصوص · بطاقةٌ أطولُ من مكانها) لا تُرفع
        #   ⇐ التجميعةُ تنزل بصور المنتجات (احتياطُ WP-962) بدل صورةٍ مقصوصة. السببُ مكتوبٌ في السجلّ بكلماته.
        acc = [p for pg in it["pages"] if pg.get("page") == page for p in pg["items"] if p.get("_acc") and p.get("pid")]   # 🖼️🗂️ WP-1950: صورُ علي إكسبريس المقبولة ⇒ ذاكرةُ الخادم
        pics = {}
        if acc:
            from azcard import acc_pics
            pics = {"pics": acc_pics(acc)}
        if over:
            for why in over: say("   🚫", tag, "·", why)
            if not DRY:
                # 🖼️📱 WP-1380 (قوله «١ بشكل جذري» 6/12): صفحةٌ انمنعت **ووصل بلاغُها** = الخادمُ عرف وتصرّف (بديل · الاحتياط · جرس card_short — Q1290)
                #   ⇒ ما تنحسب «فشل» يطيّح التشغيلة (كانت: 3 إيميلات حمرا 5/12 و3 في 6/12 والمصنعُ سليم). البلاغُ ما وصل أو بابٌ بلا بلاغ ⇒ فشلٌ كما كان.
                reached = False
                if route in BLOCK_REPORT:
                    ban = next((p.get("_banner_at") for p in it["pages"] if p.get("page") == page), None)   # 🧽 WP-1445: أيُّ «الصغيرة» صورتُها بنر
                    brk = next((p.get("_broken_at") for p in it["pages"] if p.get("page") == page), None)   # 🖼️ WP-1520: وأيُّها صورتُها فاضية أو ما نزلت
                    st3, r3 = upload({"sig": it["sig"], "page": page, "blocked": " · ".join(over)[:300], **pics, **({"small": small} if small else {}), **({"banner": ban} if ban else {}), **({"broken": brk} if brk else {}), **({"slot": it["slot"]} if it.get("slot") else {})})
                    reached = st3 == 200 and bool(r3.get("ok"))
                    say("   📮 بلّغ الخادم إن الصفحة انمنعت:", "وصل" if reached else (st3, r3.get("why") or r3))
                    if r3.get("swap"): say("   🔁 الخادم:", r3["swap"])
                if reached: held += 1
                else: fail += 1
                continue
        if DRY:
            os.makedirs("out", exist_ok=True)
            open(os.path.join("out", f"{pre}_{str(it.get('sig') or '')[:6]}_{page}.jpg" if len(todo_items) > 1 else f"{pre}_{page}.jpg"), "wb").write(jpg)
            say("   🖌️", tag, "(جافّ)"); continue
        # 🖼️ WP-1005: بطاقةُ المخلوطة ترفع خانتَها (am · pm) — والبقيّةُ كما كانت حرفًا
        # 🧽 WP-1234: موديلاتُ الدليل اللي ما لقت صورةً بلا كتابة تُبلَّغ مع الرفع (الخادمُ يكتبها ملاحظةً والجرسُ يرن وقت النشر)
        from azcard import CP_TPLS   # 🖼️ WP-1363: نسخةُ قالب المرافق — بس لو هذا المصنعُ يرسمها فعلًا
        st2, r = upload({"sig": it["sig"], "page": page, "jpg": base64.b64encode(jpg).decode(), **pics, **({"slot": it["slot"]} if it.get("slot") else {}),
                         **({"tpl": it["tpl"]} if it.get("tpl") in CP_TPLS else {}),
                         **({"dirty": it["_dirty"]} if it.get("_dirty") else {}),
                         **({"dirty_at": it["_dirty_at"]} if it.get("_dirty_at") else {})})   # 🖼️ WP-1400: ترتيبُ الموديل الناقص
        if st2 == 200 and r.get("ok"): up += 1; say("   ✅", tag)
        else: fail += 1; say("   ❌", tag, st2, r.get("why") or r)
    say(f"🧾 {route}: رُفعت {up} · فشلت {fail}" + (f" · انمنعت وانبلّغ عنها {held}" if held else ""))
    return (up, fail)


# 📱🖼️ WP-1312 (Q2061): تصميمُ «تطبيق اليوم» — بندٌ واحد (تطبيقُ الليلة) يُرسم بـPillow (dacard.py) لا بالكروم
def one_da():
    st, t = api("/api/dayapp/card/todo")
    if st != 200 or not t.get("ok"):
        say("⛔ dayapp/card/todo ردّ", st, t); return None
    items = [x for x in (t.get("items") or []) if not x.get("fresh")]
    if not items:
        say("📱 لا تصميمَ تطبيقٍ مطلوب الآن:", t.get("why") or "مرسومٌ ببصمته"); return (0, 0)
    try:
        from dacard import render_da, fetch_icon   # 🧐 المراجع: عطلُه (لا raqm · خطّ ناقص) ما يطيّح باقي المصنع
    except Exception as e:
        say("⛔ dacard.py ما اشتغل:", repr(e)[:120]); return (0, 1)
    up = fail = 0
    for it in items:
        icon = fetch_icon(it.get("icon"), say)
        say(f"📱 {it.get('name')} · أيقونة: {'✅' if icon is not None else '— بالاسم'} · التصميم {t.get('layout')}")
        jpg, over = render_da(it, icon)
        if over:
            for why in over: say("   🚫", why)
            fail += 1; continue
        if DRY:
            os.makedirs("out", exist_ok=True); open(os.path.join("out", "da_1.jpg"), "wb").write(jpg)
            say("   🖌️", f"{len(jpg)//1024}KB (جافّ)"); continue
        st2, r = api_post("/api/dayapp/card/upload", {"sig": it["sig"], "jpg": base64.b64encode(jpg).decode()})
        if st2 == 200 and r.get("ok"): up += 1; say("   ✅", f"{len(jpg)//1024}KB")
        else: fail += 1; say("   ❌", st2, r.get("why") or r)
    say(f"🧾 dayapp: رُفعت {up} · فشلت {fail}")
    return (up, fail)


# ✈️🖼️ WP-1603 (Q2438): تصميمُ منشور التذاكر — بندٌ واحد (خلطةُ اليوم) يُرسم بـPillow (fdcard.py)
def one_fd():
    st, t = api("/api/flightday/card/todo")
    if st != 200 or not t.get("ok"):
        say("⛔ flightday/card/todo ردّ", st, t); return None
    items = [x for x in (t.get("items") or []) if not x.get("fresh")]
    if not items:
        say("✈️ لا تصميمَ تذاكر مطلوب الآن:", t.get("why") or "مرسومٌ ببصمته"); return (0, 0)
    try:
        from fdcard import render_fd   # عطلُه ما يطيّح باقي المصنع
    except Exception as e:
        say("⛔ fdcard.py ما اشتغل:", repr(e)[:120]); return (0, 1)
    up = fail = 0
    for it in items:
        say(f"✈️ تذاكر {it.get('day')} · التصميم {t.get('layout')}")
        jpg, over = render_fd(it)
        if over:
            for why in over: say("   🚫", why)
            fail += 1; continue
        if DRY:
            os.makedirs("out", exist_ok=True); open(os.path.join("out", "fd_1.jpg"), "wb").write(jpg)
            say("   🖌️", f"{len(jpg)//1024}KB (جافّ)"); continue
        st2, r = api_post("/api/flightday/card/upload", {"sig": it["sig"], "jpg": base64.b64encode(jpg).decode()})
        if st2 == 200 and r.get("ok"): up += 1; say("   ✅", f"{len(jpg)//1024}KB")
        else: fail += 1; say("   ❌", st2, r.get("why") or r)
    say(f"🧾 flightday: رُفعت {up} · فشلت {fail}")
    return (up, fail)


# ✈️🖼️ WP-1757: بطاقةُ منشور السفر (الخطّة 19:00 · النشر 20:30) لمّا ما له صورُ باقات — Pillow (tdcard.py)
def one_td():
    st, t = api("/api/travelday/card/todo")
    if st != 200 or not t.get("ok"):
        say("⛔ travelday/card/todo ردّ", st, t); return None
    items = [x for x in (t.get("items") or []) if not x.get("fresh")]
    if not items:
        say("✈️ لا بطاقةَ سفرٍ مطلوبة الآن:", t.get("why") or "مرسومةٌ ببصمتها"); return (0, 0)
    from tdcard import render_td
    up = fail = 0
    for it in items:
        say(f"✈️ سفر {it.get('day')} · {it.get('kind')} · التصميم {t.get('layout')}")
        jpg, over = render_td(it)
        if over:
            for why in over: say("   🚫", why)
            fail += 1; continue
        if DRY:
            os.makedirs("out", exist_ok=True); open(os.path.join("out", "td_1.jpg"), "wb").write(jpg)
            say("   🖌️", f"{len(jpg)//1024}KB (جافّ)"); continue
        st2, r = api_post("/api/travelday/card/upload", {"sig": it["sig"], "jpg": base64.b64encode(jpg).decode()})
        if st2 == 200 and r.get("ok"): up += 1; say("   ✅", f"{len(jpg)//1024}KB")
        else: fail += 1; say("   ❌", st2, r.get("why") or r)
    say(f"🧾 travelday: رُفعت {up} · فشلت {fail}")
    return (up, fail)


# 🖼️🛟 WP-1410 (قوله 2026-12-08 «١ ابنه جذري»): فحصُ صور مرشّحي دليل علي إكسبريس **بدري** (بعد قراءة التابلت ~20:10) — بلا رسم.
#   الخادمُ يشيل اللي صورتُه ناقصة ويعوّضه من نتائج البحث، أو ينقل للفئة اللي بعدها نفس الليلة — بدل ما نعرف بعد التصميم 23:01.
def one_pics():
    st, t = api("/api/aeguide/pics/todo")
    if st != 200 or not t.get("ok"):
        say("⛔ aeguide/pics/todo ردّ", st, t); return None
    items = t.get("items") or []
    if not items:
        say("🔎 لا فحصَ صورٍ بدري مطلوب الآن:", t.get("why") or "—"); return (0, 0)
    from azcard import check_guide_pics
    say(f"🔎 فحصُ صور الدليل البدري · {len(items)} موديل · البصمة {t.get('sig')}")
    res = check_guide_pics(items, say=say)
    for r in res: say("   ", "✅" if r["ok"] else ("⚠️" if r["ok"] is False else "❔"), r["pid"], "·", r.get("why") or ("بقي %d%%" % round((r.get("kept") or 0) * 100)))
    if DRY: say("   (جافّ — ما رفعت)"); return (0, 0)
    st2, r2 = api_post("/api/aeguide/pics/upload", {"sig": t.get("sig"), "res": res})
    if st2 == 200 and r2.get("ok"): say("🧾 فحصُ الصور البدري: وصل الخادم", r2.get("n")); return (1, 0)
    say("❌ فحصُ الصور البدري ما وصل:", st2, r2.get("why") or r2); return (0, 1)


def main():
    say(f"⏱️ {time.strftime('%Y-%m-%d %H:%M:%SZ', time.gmtime())} · {os.environ.get('GITHUB_EVENT_NAME', 'local')}")
    res = [one(*k) for k in KINDS]
    res.append(one_da())   # 📱🖼️ WP-1312
    try: res.append(one_fd())   # ✈️🖼️ WP-1603 — عطلُه ما يطيّح باقي المصنع
    except Exception as e: say("⛔ تصميمُ التذاكر تعثّر:", repr(e)[:160]); res.append((0, 1))
    try: res.append(one_td())   # ✈️🖼️ WP-1757 — عطلُه ما يطيّح باقي المصنع
    except Exception as e: say("⛔ بطاقةُ السفر تعثّرت:", repr(e)[:160]); res.append((0, 1))
    try: res.append(one_pics())   # 🖼️🛟 WP-1410 — عطلُه ما يطيّح باقي المصنع
    except Exception as e: say("⛔ فحصُ الصور البدري تعثّر:", repr(e)[:160]); res.append((0, 1))
    if all(r is None for r in res): sys.exit(1)
    if any(r and r[1] and not r[0] for r in res): sys.exit(1)


if __name__ == "__main__":
    main()
