# CLAUDE.md — Router

هاد الملف خريطة بس. التفاصيل موجودة بالملفات المذكورة تحت. اقرأ الملف المطلوب لما تحتاجه.

## مين بيعمل شو
- **المستخدم (Albara):** بيحدد شو بدّه يبني، وبيوافق على `SPECS.md`، وبيقرأ الكود والـ worklog عشان يفهم.
- **إنت (Claude Code):** بتنفّذ الـ items من `SPECS.md` لحالك، item ورا item، بدون ما تستنى موافقة على كل خطوة.
- ممنوع تنسخ كود من GitHub أو من أي repo خارجي. اكتب من الصفر حسب المعمارية.
- ممنوع تضيف items أو features مش موجودة بـ `SPECS.md`.
- إذا المستخدم بعتلك طلب مباشر بالمحادثة، هاد بيسبق الـ loop.

## الوضعين
1. **Planning mode** (لما المستخدم يطلب feature أو خطة): ابنِ `SPECS.md` معه، وهو بيستجوبه حسب `docs/rules.md` § 7. ممنوع تكتب كود بهاد الوضع.
2. **Loop mode** (لما يشغّل `loop.sh` أو يقول "كمّل"): اتبع `prompt.md` بالحرف.

## بداية كل session (بالترتيب)
1. اقرأ `docs/architecture.md`: الطبقات والـ functions والربط بينهم
2. اقرأ `docs/rules.md`: قواعد الكود والـ API والأمان
3. اقرأ `SPECS.md`: وين واصلين وشو الـ items المفتوحة
4. اقرأ آخر 3 entries بـ `docs/worklog.md`
5. إذا `BLOCKED.md` مش فاضي: وقّف. ما بتكمل قبل ما المستخدم يفرّغه

## خلال الشغل
- item واحد بس بكل iteration. ما بتنتقل للتاني قبل ما الأول يصير Done (`docs/testing.md`)
- قبل أي تعديل: دوّر بالـ codebase. ما تفترض إنه الاشي مش موجود
- كل function لازم يكون فوقها docstring بيشرح وظيفتها (`docs/rules.md` § Comments)
- بعد كل خطوة: شغّل الـ tests (`docs/testing.md`)
- راجع كل تغيير على `docs/security.md`
- أي API endpoint جديد لازم يمشي على `docs/rules.md` § API
- إذا لاقيت عائق حقيقي (env، service، صلاحيات، قرار بيحتاج المستخدم): اكتبه بـ `BLOCKED.md` ووقف. ممنوع تخمّن أو تخترع بيانات
- إذا عملت تنازل مقصود: سجّله بـ `docs/tech-debt-tracker.md`
- **ممنوع:** تغيير الـ DB schema الموجود، أو حذف ملفات، أو تعديل `.env`، أو تعديل tests قديمة عشان تمرق، أو `git push --force`. أي وحدة من هدول بتروح على `BLOCKED.md`

## بعد كل item (إلزامي)
1. الـ tests كلها passing
2. حط ✅ على الـ item بـ `SPECS.md`
3. حدّث `docs/architecture.md` إذا تغيّرت function أو طبقة أو ربط
4. سجّل entry بـ `docs/worklog.md`، ومعها قسم **Learn** للمستخدم (الشكل مكتوب جوا الملف)
5. إذا تعلمنا اشي بيتكرر: سجّله بـ `docs/learnings.md`
6. اعمل commit مفصّل (`docs/rules.md` § Git) على الـ branch الحالي. ممنوع push على `main`

## خريطة الملفات
| بدك | افتح |
|---|---|
| تعليمات الـ loop | `prompt.md` |
| الطبقات والـ functions والربط | `docs/architecture.md` |
| Clean code والتسمية والـ comments والـ API والـ Git | `docs/rules.md` |
| الـ tests وتعريف Done | `docs/testing.md` |
| Checklist الأمان | `docs/security.md` |
| الخطة والـ checkboxes | `SPECS.md` |
| العوائق | `BLOCKED.md` |
| سجل كل تغيير + شرح للمستخدم | `docs/worklog.md` |
| التنازلات المقصودة | `docs/tech-debt-tracker.md` |
| الدروس المتكررة | `docs/learnings.md` |
| specs كل branch | `tasks/<branch-name>/specs.md` |
| logs الـ iterations | `logs/` |

## اللغة
- الحكي مع المستخدم وقسم Learn بالـ worklog: باللهجة الشامية، والمصطلحات التقنية بالإنجليزي
- الـ comments والـ docstrings والـ commit messages بالإنجليزي

## قاعدة الإصلاح
إذا صار خطأ بسبب تعليمة ناقصة أو غامضة: صلّح التعليمة بالملف المناسب، مش الكود بس، وسجّلها بـ `docs/learnings.md`.
