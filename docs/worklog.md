# Worklog

> سجل لكل تغيير بيصير بالمشروع، من الأحدث للأقدم.
> Claude Code بيضيف entry بعد كل item، حتى لو التغيير صغير.
> كل كم أسبوع: بنلخص الـ entries القديمة بفقرة وحدة تحت "أرشيف".

## الشكل
```
### YYYY-MM-DD — <عنوان قصير>
- **Item:** <من SPECS.md>
- **Files:** <الملفات اللي تغيّرت>
- **Functions:** <أُضيفت / تعدّلت / انحذفت>
- **Why:** <السبب بسطر>
- **Tests:** <الأمر + النتيجة: X passed / Y failed>
- **Security:** <ok / ملاحظة>
- **Notes:** <أي اشي المستخدم لازم يعرفه>
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: <شو عملنا ببساطة>
  - ليش هيك: <ليش هاد الـ design وشو البديل>
  - اقرأ: <الملف::الـ function بالترتيب المقترح للقراءة>
  - جرّب: <أمر أو request بيخليك تشوفه شغّال>
```

---

<!-- أول entry بيبلش من هون -->

### 2026-12-04 — 0.2 تصليح import الـ models (B1)
- **Item:** 0.2 (Bug B1) تصليح الـ import اللي مانع الـ app يقلع
- **Files:** `app/routers/data_routers.py`
- **Functions:** ما في. بس سطرين import
- **Why:** `from models.chunk_model ...` كان بيوقع بـ `ModuleNotFoundError`، لأنه `models` مش package على مستوى الـ root
- **Tests:** `.venv/bin/python -c "import main"` → `import ok`. والـ suite لسا فاضية (`no tests ran`)
- **Security:** ok
- **Notes:** هاد item بيغيّر السلوك عن قصد: الـ app صار يقلع بـ `uvicorn main:app`
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: كل الـ imports بالمشروع بتبلش بـ `app.` لأنك بتشغّل من الـ root (`main.py` بيعمل `from app.app_factory ...`).
  - ليش هيك: `from models...` بيشتغل بس إذا الـ CWD هو `app/`، وهيك بيصير عندك نسختين من نفس الـ module (`models.x` و `app.models.x`)، فبتطلع bugs غريبة. خلّي دايماً import واحد ثابت من الـ root.
  - اقرأ: `app/routers/data_routers.py` (أول 16 سطر)
  - جرّب: `uvicorn main:app --reload` من الـ root


### 2026-12-04 — 0.3 بيئة الـ tests
- **Item:** 0.3 بيئة الـ tests
- **Files:** `requirements-dev.txt` (جديد)، `pytest.ini` (جديد)، `.venv/` (محلي، ignored)
- **Functions:** ما في
- **Why:** ما كان في test framework، وكل التعديلات الجاية لازم تكون محمية بـ tests
- **Tests:** `.venv/bin/pytest -q` → `no tests ran`، بدون errors
- **Security:** ok. الـ dev dependencies مثبّتة بإصدارات محددة
- **Notes:** ضفت `norecursedirs`، لأنه pytest كان يدخل على `docker/mongodb/` (بيانات Mongo، ومحمية بصلاحيات root) ويوقع. و `--import-mode=importlib` عشان ما نحتاج `__init__.py` بالـ tests
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: عملنا venv منفصل للـ tests (`.venv`)، وملف `requirements-dev.txt` للأدوات اللي بتلزم بالتطوير بس.
  - ليش هيك: أدوات الـ tests ما إلها داعي بالـ production، فبتنفصل عن `requirements.txt`. و `pytest.ini` بيخلي `pytest` يلاقي `app/` (`pythonpath = .`)، وبيخليه يدوّر بـ `tests/` بس.
  - اقرأ: `pytest.ini` بعدين `requirements-dev.txt`
  - جرّب: `.venv/bin/pytest -q`


### 2026-12-04 — 0.1 إرجاع db_schemes للـ git
- **Item:** 0.1 إرجاع `app/models/db_schemes/` للـ git
- **Files:** `app/models/.gitignore` (فضي)، `app/models/db_schemes/{__init__,project,data_chunk,assite}.py` (انضافوا للـ git)
- **Functions:** ما في
- **Why:** الـ schemas كانوا ignored، فأي clone للـ repo كان رح يوقع، وما كنا نقدر نعمل commit لتعديلاتهم
- **Tests:** ما في suite لسا (Unit 0). `git status --short --ignored app/models` ما بيطلع `!!` على `db_schemes`
- **Security:** ok (الملفات ما فيها secrets)
- **Notes:** خليت `app/models/.gitignore` فاضي بدل ما أحذفه (حذف الملفات ممنوع بالـ harness). بتقدر تحذفه إنت
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: سطر `db_schemes` بـ `.gitignore` كان مخبّي ملفات الكود المهمة عن الـ git.
  - ليش هيك: الـ `.gitignore` للأشياء اللي بتتولّد أو السرية (venv، .env، data)، مش للكود. أي ملف `.py` بيستورده الكود لازم يكون tracked.
  - اقرأ: `app/models/.gitignore`، بعدين `git log --stat -1`
  - جرّب: `git ls-files app/models/db_schemes`

