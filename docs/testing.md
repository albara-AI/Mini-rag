# Testing & Definition of Done

## تعريف Done
الـ item بكون Done **بس** لما:
1. كل الـ tests الجديدة والقديمة passing (0 failures). بتعرض الـ output للمستخدم.
2. في test واحد على الأقل لكل function جديدة: happy path، و edge case، و error case.
3. الـ endpoint (إذا في) مجرّب request حقيقي، والنتيجة مطابقة للمتوقع.
4. مراجعة `docs/security.md` صارت على التغيير.
5. `docs/architecture.md` و `docs/worklog.md` محدّثين.

"يبدو شغّال" مش Done. وإذا test واحد فاشل، المهمة ما خلصت.

## Check test بعد كل خطوة
بعد أي تعديل، حتى لو صغير:
1. شغّل الـ tests المتعلقة بالملف اللي تعدّل.
2. شغّل الـ test suite كامل، عشان تتأكد إنه ما انكسر اشي بطبقة تانية.
3. سجّل الملخص بالـ worklog: كم passed و failed، وأي failure مع السبب.
4. إذا انكسر test قديم: صلّح الكود، مش الـ test. إذا الـ test نفسه صار غلط بسبب تغيير مقصود بـ SPECS، اكتبها بـ `BLOCKED.md` ووقّف.

## أنواع الـ tests
| النوع | شو بيفحص | وين |
|---|---|---|
| Unit | function لحالها، والـ dependencies معمولها mock | `tests/<layer>/` |
| Integration | طبقتين مع بعض (service + DB حقيقي للتجريب) | `tests/integration/` |
| API / E2E | الـ endpoint من الـ request للـ response | `tests/api/` |
| System check | علاقة الطبقات: route ← service ← repo شغّالين مع بعض | `tests/integration/` |

## قواعد
- ممنوع tests بتعتمد على ترتيب التشغيل أو على الإنترنت أو على API keys حقيقية (استعمل mocks).
- اسم الـ test بيوصف السلوك: `test_create_user_returns_409_when_email_exists`
- fixtures مشتركة بـ `tests/conftest.py`.
- الـ test command مكتوب بـ `docs/architecture.md` § Stack.
