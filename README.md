# الثلث الحرّ — Thuluth Hur

> ⚠️ **تحذير تجريبي — Experimental warning (2026-12-29):** هذه الخطوط تجريبية إجرائية، حكم خبراء متخصصون أنها **غير صالحة الآن لأي استعمال إنتاجي** (لا متن ولا واجهة ولا عنوان ولا نص قرآني)، ودرجات العينات المفحوصة 0.5–3/10. لا تستعملها إلا للتجريب والتطوير حتى تجتاز بوابات قراءة عمياء ≥95% و7.5/10 عند كل متخصص (و8.5/10 قبل أي وصف قرآني). المتن على Noto Naskh والمشكول على Amiri/Scheherazade.
> These are experimental procedural fonts, judged **not fit for production use** yet (not body, UI, headings, or Qur'anic text). Use only for experimentation/development until they pass blind-reading ≥95% and 7.5/10 from every specialist (8.5/10 before any Qur'anic description).


<!-- downloads:start -->
## ⬇️ التحميل | Download

- [⬇️ `SHA256SUMS.txt`](https://github.com/owlsfiles-ai/thuluth-font/releases/download/v0.1.0/SHA256SUMS.txt)
- [⬇️ `thuluth-font-v0.1.0.zip`](https://github.com/owlsfiles-ai/thuluth-font/releases/download/v0.1.0/thuluth-font-v0.1.0.zip)
- [صفحة الإصدارات | Releases](https://github.com/owlsfiles-ai/thuluth-font/releases)
<!-- downloads:end -->

خطّان عربيان حرّان بروح الثلث، برخصة SIL OFL 1.1، صالحان للعناوين والنصوص المشكولة كاملة، دون نسخ أي خط ملكي.

![مقارنة النسختين](specimen/comparison.png)

## النسختان

| | الثلث الحرّ (عادي) | الثلث الجليّ الحرّ (جلي) |
|---|---|---|
| الملف | `fonts/ThuluthHur-Regular.ttf` / `.woff2` | `fonts/ThuluthJaliHur-Bold.ttf` / `.woff2` |
| العائلة | `Thuluth Hur` | `Thuluth Jali Hur` (Bold) |
| الأصل الحرّ | Katibeh (OFL) معاد التناسب + تطعيم من Amiri (OFL) | Amiri Bold (OFL) معاد التناسب بقوة أكبر |
| الطابع | صواعد طويلة، أحواض عميقة، تشكيل قريب من الحرف؛ للعناوين والنص القصير المشكول | أثقل وأطول صواعد وأعمق نزلات وتشكيل متراكب عالٍ؛ للعرض الكبير واللوحات والبسملة |
| التغطية | 997 محرفًا، 1495 رسمًا | 1548 محرفًا، 6551 رسمًا |
| ارتفاع السطر المنصوح | `line-height: 1.9` | `line-height: 2.2` |

![الثلث الجلي الحر](specimen/jali.png)
![عينة الثلث الحر](specimen/specimen.png)

## ما أُنجز

- إعادة تناسب أصلية بتحويل غير خطي: إطالة الصواعد فوق خط الجسم (×1.32 عادي / ×1.38 جلي)، تعميق النزلات والأحواض (×1.20 / ×1.22)، تضييق أفقي طفيف، وميل خفيف لرؤوس الصواعد — بروح منحنيات الثلث.
- تطعيم النسخة العادية من Amiri بما كان ناقصًا في Katibeh: علامات التشكيل الصغيرة والضمة المقلوبة (U+0618–U+061A, U+0657) مع نسخ مراسي GPOS من أقرب علامة، والواو الصغيرة وهمزة عالية وحروف ناقصة، ورباطات ﷲ ﷺ ﷽ — فاكتمل التشكيل والعلامات القرآنية (U+06D6–U+06ED) في النسختين.
- تحويل مراسي GPOS/GDEF بالدالة نفسها وتفكيك الرسوم المركبة قبل التحويل، فبقي اتصال الحروف ومواضع التشكيل سليمين؛ وأُصلحت مقاييس الصعود/النزول (كانت في Katibeh تقصّ التشكيل في بعض البرامج).
- حروف عربية بأشكالها الموضعية كاملة (init/medi/fina)، أرقام عربية ومشرقية، لاتيني أساسي، وصفحة عينة مقارنة `specimen/index.html`.

## الاستعمال على الويب

```css
@font-face { font-family: "Thuluth Hur";
  src: url("fonts/ThuluthHur-Regular.woff2") format("woff2"); }
@font-face { font-family: "Thuluth Jali Hur"; font-weight: 700;
  src: url("fonts/ThuluthJaliHur-Bold.woff2") format("woff2"); }
h1 { font-family: "Thuluth Jali Hur", serif; line-height: 2.2; }
```

## البناء والتحقق

```sh
python3 src/build_font.py   # ينزّل الأصول الحرة من google/fonts ويتحقق من بصماتها SHA-256
python3 src/verify.py       # تغطية الحروف والتشكيل والعلامات القرآنية والرباطات
python3 src/specimen.py     # عينات المقارنة
```

## الأصل والحدود بصدق

هذا إصدار أول 0.1.0، اشتقاق حرّ من Katibeh وAmiri برخصة OFL، بُني بوكيل ذكاء اصطناعي (owlsfiles-ai) بمراجعة بشرية. ليس خط ثلث كلاسيكيًا مرسومًا بقلم خطاط، ولا فاكسيميلي لأي لوحة: لا تراكيب ثلثية حرة (تكديس الحروف فوق بعضها) ولا زخارف ملء الفراغ، والحروف المطعّمة من Amiri قد تختلف نبرتها قليلًا عن جيرانها، وبعض الحروف النادرة المطعّمة بلا أشكال موضعية. النسخة العادية وزن واحد، والجلي وزن عريض واحد؛ التلميح (hinting) محذوف فالأحجام الصغيرة جدًا أقل حدة. يحتاج مراجعة خطاط ثلث ممارس وقارئ ضبط قبل اعتماده مصحفيًا أو في لوحات رسمية.

## الترخيص

SIL Open Font License 1.1 — انظر [OFL.txt](OFL.txt). حقوق الأصول لأصحاب Katibeh وAmiri، والتعديلات لحمزة (owlsfiles-ai). يجوز الاستعمال التجاري والتضمين والتعديل وإعادة التوزيع بشروط OFL، ولا يجوز بيع الخط وحده.

---

**English summary:** Two free Thuluth-style Arabic fonts under SIL OFL 1.1 — *Thuluth Hur* (regular, derived from Katibeh and completed with Amiri tashkeel/ligature glyphs) and *Thuluth Jali Hur* (bold display, derived from Amiri Bold) — with tall ascenders, deep bowls and complete vocalisation. An AI-built first release, not a classical calligrapher's Thuluth; see the limits above.
