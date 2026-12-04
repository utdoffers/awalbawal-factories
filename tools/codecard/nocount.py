# -*- coding: utf-8 -*-
"""🔢 ═══ WP-1355 — «لا عدد لما في المنشور» في كلِّ تصميم (قاعدتُه Q1945 · Q1679) ═══

قولُه 2026-11-22 «اكتبها بشكل جذري»: «العميل ما يهمه تنظيم التغريده يهمه محتوى».
ثمّ 2026-12-04 «ابني» على الحلّ الجذري بعد تغريدة المغرب 2128884854687166774: بطاقةُ المخلوطة كتبت
«2 أكواد متحقَّقة اليوم · 3 متاجر برابط مباشر» — WP-1234 شال العدد من قالبٍ واحد وفات غيرُه.

⇒ الفحصُ هنا **مرّةً لكلِّ المصانع** — قبل أيِّ رسم:
  · كلُّ صفحة HTML قبل لقطتها (playwright: Page.screenshot)  · وكلُّ كلامٍ يرسمه PIL (ImageDraw.text).
  `install()` يلفّهما مرّةً في العمليّة، وكلُّ ملفٍّ يرسم يناديه أوّلَ ما يُستورد (الحارسُ tools/check-nocount.mjs يتأكّد —
  فالقالبُ الجديد ما يقدر يتجاوزه).
يشيل **الرقم** بس ويبقى الكلام: «2 أكواد متحقَّقة اليوم» ⇐ «أكواد متحقَّقة اليوم» · «3 ماركات ثانية» ⇐ «ماركات ثانية».
ويبقى رقمُ العرض نفسه: «اشتري 3 منتجات بـ100» · «3 بـ175» · «كرتون 12 قطعة» · «250 مل» · «باقي يومين».
"""
import re

# الأسماءُ اللي العددُ قبلها «عددُ ما في المنشور» (مو عرض ولا سعر ولا حجم)
COUNT_NOUNS = ("أكواد|كودات|كوبونات|كود|كوبون|متاجر|متجر|منتجات|منتجًا|منتجا|منتج|ماركات|ماركة|براندات|عروض|عرضًا|عرض|"
               "موديلات|موديل|أنواع|نوع|أصناف|صنف|تطبيقات|تطبيق|صيدات|صيدة|خيارات|اختيارات")
# 🧐 المراجع (WP-1355 ⚠️): الرقمُ الملزوق بحرفٍ لاتينيّ أو شرطة جزءٌ من كودٍ أو موديل (SAVE20 · PS5) ⇒ ما يُلمس
COUNT_SRC = r"(?<![\dA-Za-z٠-٩.,٫_\-])([0-9٠-٩]+)\s*(?=(?:" + COUNT_NOUNS + r")(?![ء-ي]))"
NUM_ONLY = r"^\s*[0-9٠-٩]+\s*$"   # عقدةٌ فيها الرقمُ وحده (<b>3</b> منتجات) ⇒ تُقرأ مع اللي بعدها
NOUN_HEAD = r"^\s*(?:" + COUNT_NOUNS + r")(?![ء-ي])"
COUNT_RE = re.compile(COUNT_SRC)
# قبل الرقم ⇒ عرض (اشتري 3 … · خذ 2 …) · بعد الاسم ⇒ عرض (… بـ100 · بسعر · مجانًا · والثالث)
# … وما قبله «مجموعة/طقم/عبوة …» ⇒ حجمُ المنتج نفسه لا عددُ ما في المنشور (المراجع WP-1355 ⚠️)
OFFER_BEFORE = re.compile(r"(اشتر[يِ]?|اشترِ|خذ|اختر|أي|لأي|عند شراء|شراء|مجموعة|مجموعه|طقم|باكج|بكج|حزمة|عبوة|كرتون|بوكس|سيت)\s*$")
OFFER_AFTER = re.compile(r"^\s*(?:" + COUNT_NOUNS + r")\s*(بـ|ب\s*[0-9٠-٩]|بسعر|مقابل|مجان|والثالث|والرابع|بالسعر|ب\s*ريال)")


def _keep(s, m):
    return bool(OFFER_BEFORE.search(s[max(0, m.start() - 14):m.start()]) or OFFER_AFTER.search(s[m.end():m.end() + 30]))


def strip_counts(s):
    """⇒ (النصّ بلا عدد ما في المنشور، [المشال]). نقيّة."""
    if not isinstance(s, str) or not s:
        return s, []
    gone = []

    def rep(m):
        if _keep(s, m):
            return m.group(0)
        gone.append(m.group(0).strip() + " " + re.match(r"\S+", s[m.end():]).group(0))
        return ""
    out = COUNT_RE.sub(rep, s)
    return (re.sub(r"[ \t]{2,}", " ", out).strip() if gone else s), gone


def has_count(s):
    return bool(strip_counts(s)[1])


# نفسُ القاعدة داخل الصفحة: يمشي كلَّ نصٍّ ظاهر ويشيل الرقم (الحرفُ نفسه من COUNT_SRC — ما فيه نسخةٌ ثانية)
NO_COUNT_JS = r"""(a) => {
  const re = new RegExp(a.src, 'gu'), before = new RegExp(a.before, 'u'), after = new RegExp(a.after, 'u'), gone = [];
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const all = []; for (let n = w.nextNode(); n; n = w.nextNode()) all.push(n);
  const only = new RegExp(a.only, 'u'), head = new RegExp(a.head, 'u');
  for (let i = 0; i < all.length; i++) {
    const n = all[i], s = n.nodeValue; if (!s || !/[0-9٠-٩]/.test(s)) continue;
    /* <b>3</b> منتجات: الرقمُ في عقدة والاسمُ في أوّل عقدةٍ بعدها فيها كلام */
    if (only.test(s)) {
      let j = i + 1; while (j < all.length && !String(all[j].nodeValue || '').trim()) j++;
      const nx = j < all.length ? String(all[j].nodeValue || '') : '', pv = i > 0 ? String(all[i - 1].nodeValue || '') : '';
      if (head.test(nx) && !before.test(pv.slice(-14)) && !after.test(nx.slice(0, 30))) { gone.push(s.trim() + ' ' + ((nx.match(/\S+/) || [''])[0])); n.nodeValue = ''; }
      continue;
    }
    const o = s.replace(re, (m, d, off) => {
      if (before.test(s.slice(Math.max(0, off - 14), off)) || after.test(s.slice(off + m.length, off + m.length + 30))) return m;
      gone.push(m.trim() + ' ' + ((s.slice(off + m.length).match(/\S+/) || [''])[0])); return '';
    });
    if (o !== s) n.nodeValue = o.replace(/[ \t]{2,}/g, ' ');
  }
  return gone;
}"""
JS_ARGS = {"src": COUNT_SRC, "before": OFFER_BEFORE.pattern, "after": OFFER_AFTER.pattern, "only": NUM_ONLY, "head": NOUN_HEAD}

_DONE = {"pil": False, "pw": False}


def _say(where, gone):
    if gone:
        print("   🔢 شِلت عدد ما في المنشور (%s): %s" % (where, " · ".join(gone)))


def install():
    """يلفّ رسمَ PIL ولقطةَ playwright مرّةً واحدة في العمليّة. يُنادى من كلِّ ملفٍّ يرسم (الحارسُ يتأكّد)."""
    if not _DONE["pil"]:
        try:
            from PIL import ImageDraw
            orig = ImageDraw.ImageDraw.text

            def text(self, xy, text, *a, **k):
                t, gone = strip_counts(text)
                _say("رسم", gone)
                return orig(self, xy, t, *a, **k)
            ImageDraw.ImageDraw.text = text
            _DONE["pil"] = True
        except ImportError:
            pass
    if not _DONE["pw"]:
        try:
            from playwright.sync_api import Page
            orig_shot = Page.screenshot

            def screenshot(self, *a, **k):
                try:
                    _say("صفحة", self.evaluate(NO_COUNT_JS, JS_ARGS))
                except Exception as e:   # ⑥ لا صمت: الفحصُ تعثّر ⇒ يُقال، واللقطةُ تمشي
                    print("   ⚠️ فحصُ العدد تعثّر:", str(e)[:120])
                return orig_shot(self, *a, **k)
            Page.screenshot = screenshot
            _DONE["pw"] = True
        except ImportError:
            pass
