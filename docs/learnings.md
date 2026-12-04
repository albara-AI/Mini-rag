# Learnings

> أي اكتشاف ممكن يتكرر: خطأ متكرر، أو تعليمة كانت غامضة، أو edge case جديد.
> بعد كل session المستخدم بيراجع، وأي اشي مفيد بيتحوّل لتعديل بـ `CLAUDE.md` أو `docs/rules.md`، وبعدها بينشطب من هون.

## الشكل
```
- YYYY-MM-DD — <الاكتشاف> → <التعديل المقترح على الـ harness>
```

- 2026-12-04 — **ObjectId مقابل str** (كان string literal بنص `app/routers/data_routers.py`، وانتقل لهون بـ item 1.8):
  - استعمل `ObjectId` جوا الكود ومع Mongo (`_id`، والـ references متل `chunk_project_id`، والـ queries). Mongo بيقارن النوع كمان، فـ `str` ما بيطابق `ObjectId`.
  - استعمل `str` على الأطراف (JSON responses، و URLs، و logs)، لأنه JSON ما بيعرف يعمل serialize لـ `ObjectId`.
  - التحويل: `str(obj_id)` وإنت طالع، و `ObjectId(text)` وإنت داخل، وافحص بـ `ObjectId.is_valid(text)` قبل.
  → اقتراح للـ harness: سطر بـ `docs/rules.md` § 6 عن تحويل الـ ids على حدود الـ API.
