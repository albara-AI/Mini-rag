# SPECS

> خطة التنفيذ. بتنبنى بـ Planning mode مع المستخدم، والـ loop بينفّذ منها item بكل iteration.
> الـ agent ما بيضيف items من حاله. الـ loop بيوقف لحاله لما ما يضل ولا `- [ ]`.
> لكل item: تعريف Done واضح وقابل للفحص.
> `- [ ]` يعني مفتوح، و `- [x]` يعني Done.

## Current state
- ✅ **كل الـ items خلصت (49/49)** على `refactor/cleanup` (2026-12-04). `pytest`: 134 passed، و ruff (lint + docstrings + annotations) نضيف، وما في ولا function أطول من 30 سطر، والـ routes ما بتحكي مع الـ models.
- اللي لسا مفتوح بالـ tech-debt وبدّه قرار منك: TD-001 (renames بعد الحلقة 17)، و TD-002 (auth، High)، و TD-003 (rate limit)، و TD-004 (`dnspython` 2.9.2)، و TD-005 لـ TD-009.

## ترتيب التنفيذ
Unit 0 → Bugs → Security → Unit 1 → Unit 3 → Unit 4

## قواعد عامة
- **"السلوك ما تغيّر"** يعني: tests الـ Unit 0 passing **بدون تعديل الـ assertions**. نفس الـ URLs، ونفس الـ status codes والـ bodies، ونفس الـ documents بالـ DB، ونفس الملفات على الـ disk.
- **تعديل test قديم مسموح بس** بالـ items (Bugs و Security) اللي مكتوب فيها اسم الـ test ولشو بيتغيّر.
- **ممنوع أي rename أو نقل** لملفات أو classes أو functions موجودة (Unit 2 مأجّلة). الـ functions الجديدة بتنكتب حسب § 5 جوا الملفات الموجودة.
- الـ tests ما بتحتاج MongoDB ولا `.env` حقيقي: env vars بالـ conftest، و `mongomock-motor`، و `tmp_path` بدل `app/assets/file`.
- أوامر الفحص (من الـ root):
  - Tests: `.venv/bin/pytest -q`
  - Lint: `.venv/bin/ruff check app main.py`
  - طول الـ functions (من غير الـ docstring)، والـ output لازم يكون فاضي:
    ```bash
    .venv/bin/python -c "import ast,pathlib
    for p in pathlib.Path('app').rglob('*.py'):
        for n in ast.walk(ast.parse(p.read_text())):
            if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
                b=n.body; s=b[1] if len(b)>1 and isinstance(b[0],ast.Expr) and isinstance(getattr(b[0],'value',None),ast.Constant) else b[0]
                L=n.end_lineno-s.lineno+1
                if L>30: print(p,n.name,L)"
    ```

---

## Unit 0 — تجهيز الـ tests (قبل أي تعديل تاني)

- [x] 0.1 إرجاع `app/models/db_schemes/` للـ git
  - الشغل: احذف سطر `db_schemes` من `app/models/.gitignore`، وأضف `project.py` و `data_chunk.py` و `assite.py` و `__init__.py` للـ git.
  - Done: `git log --stat -1` بيطلع الـ 4 ملفات كـ new files، و `git status --short --ignored app/models` ما بيطلع `db_schemes` كـ ignored (`!!`).

- [x] 0.2 (Bug B1) تصليح الـ import اللي مانع الـ app يقلع
  - الشغل: بـ `app/routers/data_routers.py`، `from models.chunk_model` و `from models.assets_model` بيصيروا `from app.models...`.
  - **السلوك اللي بيتغيّر:** الـ app بيقلع بدل `ModuleNotFoundError`.
  - Done: `.venv/bin/python -c "import main"` بيمرق من الـ root (بعد 0.3).

- [x] 0.3 بيئة الـ tests
  - الشغل:
    - `python3 -m venv .venv` (موجود بالـ `.gitignore`).
    - `requirements-dev.txt` بالـ root فيه: `pytest`، `pytest-asyncio`، `mongomock-motor`، `ruff`، `pip-audit` (و `httpx` موجود أصلاً).
    - `pytest.ini` فيه: `pythonpath = .`، و `testpaths = tests`، و `asyncio_mode = auto`.
  - Done: `.venv/bin/pip install -r requirements.txt -r requirements-dev.txt` بيمرق، و `.venv/bin/pytest -q` بيطلع "no tests ran" بدون errors.

- [x] 0.4 `tests/conftest.py` + smoke test + تأكيد § Stack
  - الشغل: fixtures لـ:
    - env vars: `APP_NAME`، `APP_VERSION`، `FILE_ALLOWED_TYPES='["text/plain","application/pdf"]'`، `FILE_MAX_SIZE=1`، `FILE_DEFAULT_CHUNK_SIZE=512000`، `MONGODB_*` وهمية.
    - `AsyncMongoMockClient` مكان `app.db_client` بعد الـ startup.
    - `file_dir` بيتحوّل لـ `tmp_path`.
    - `TestClient(create_app(), raise_server_exceptions=False)`.
  - Done:
    - `tests/routers/test_base_routers.py::test_welcome_returns_app_name_and_version` passing.
    - § Stack محدّث بالـ test command.
    - ولا test بيكتب بـ `app/assets/file`.

- [x] 0.5 Unit tests للـ controllers (السلوك الحالي **مع** الـ bugs)
  - الملفات: `tests/controllers/test_base_controllers.py`، `test_data_controllers.py`، `test_process_controllers.py`، `test_project_controllers.py`
  - لازم تغطي:
    - `generate_random_string`: الطول 12 والحروف `[a-z0-9]`.
    - `validate_upload_file` بيرجع **بالضبط** `("False types", ...)`، و `("False size", ...)`، و `(True, "file_upload_success")`. هاد السلوك الحالي، وبيتغيّر بـ S1.
    - `get_clean_file_name`: `"my file!.txt"` بيصير `"myfile.txt"`، والعربي بيضل.
    - `generate_unique_filepath`: الشكل، والـ collision loop عن طريق mock.
    - `get_file_lodder`: `.txt` و `.pdf` ونوع مش مدعوم.
    - `get_file_content`: `.txt`، والـ `.pdf` بيرمي `TypeError` (السلوك الحالي، بيتغيّر بـ B2).
    - `process_file_contents`: عدد الـ chunks والـ metadata.
    - `get_project_path`: بيعمل الفولدر.
  - Done: كلهم passing.

- [x] 0.6 Tests للـ models مع `mongomock-motor`
  - الملفات: `tests/models/test_project_models.py`، `test_assets_model.py`، `test_chunk_model.py`، `test_db_schemes.py`
  - لازم تغطي:
    - `init_collection`: أسماء الـ indexes والـ `unique`.
    - `get_project_or_create_one`: بيعمل أول مرة، وبيرجع نفسه تاني مرة، و `"bad-id"` بيرمي `ValidationError`.
    - `assets_model.create_project` بيرجع `id`، والـ unique على (project, name) بيرفض التكرار.
    - `insert_many_chunks` مع 250: بيرجع 250، و `bulk_write` بينستدعى 3 مرات.
    - `delete_chunks_by_project_id` بيرجع العدد.
  - ما في tests لـ `get_all_projects` و `create_chunk` و `get_chunk` و `get_all_project_assets` (رح ينحذفوا بـ 1.6، إلا إذا انشال الـ item).
  - Done: كلهم passing.

- [x] 0.7 API characterization tests
  - الملفات: `tests/routers/test_upload_file.py`، `tests/routers/test_process_endpoint.py`
  - **upload:**
    - success: 200، والـ body `{signal, file_id, asset_id, project_id}` كامل، والملف موجود بـ `tmp/<project>/<12>_<name>`، والـ asset doc فيه `asset_size` صح.
    - `test_upload_wrong_type_is_currently_accepted`: content-type مش مسموح بيرجع **200** (bug، بيتغيّر بـ S1).
    - `test_upload_oversized_is_currently_accepted`: **200** (بيتغيّر بـ S1).
    - `test_upload_invalid_project_id_returns_500`: `project_id="bad-id"` بيرجع **500** (بيتغيّر بـ S4).
  - **process:**
    - success على `.txt`: `{signal: "processing success", inserted_chunks: N}`.
    - امتداد مش مدعوم: 400 `"processing failed"`.
    - `test_process_pdf_currently_returns_500`: **500** (بيتغيّر بـ B2).
    - `test_process_missing_file_returns_500`: ملف مش موجود بيرجع **500**.
    - `test_process_path_traversal_currently_reads_outside_project`: `file_id` بيطلع برا فولدر الـ project وبيتقرأ (بيتغيّر بـ S2).
    - `test_process_empty_file_with_reset_deletes_chunks`: ملف `.txt` فاضي مع `do_reset=1` بيرجع 400 والـ chunks القديمة **انحذفت** (بيتغيّر بـ B4).
    - `do_reset=0` مرتين: الـ chunks بتتضاعف. `do_reset=1`: بترجع لنفس العدد.
  - Done: الـ suite كامل passing، وكل response body مقارَن بالكامل.

---

## Bugs (بتغيّر السلوك، كل item لحاله)

- [x] B2 `PyMuPDFLoader(file_path, encoding="utf-8")` بيوقع بـ `TypeError`
  - الشغل: شيل `encoding` من الـ PDF loader بس. الـ `TextLoader` بيضل `utf-8`.
  - **السلوك اللي بيتغيّر:** الـ PDF بيتعالج. `test_process_pdf_currently_returns_500` بيتعدّل لـ 200 مع `inserted_chunks > 0`، و test الـ `get_file_content` للـ PDF بيتعدّل يتوقع documents.
  - Done: الـ tests المعدّلة + كل الباقي passing.

- [x] B3 `get_project_path` بيفحص `os.path.exists(project_id)` بدل فولدر الـ project
  - الشغل: `os.makedirs(project_dir, exist_ok=True)` بدون الشرط الغلط.
  - Done: test جديد بفولدر بالـ CWD بنفس اسم الـ id (عن طريق monkeypatch `chdir`) بيتأكد إنه فولدر الـ project بينعمل، وكل الباقي passing.

- [x] B4 الـ `do_reset` بيحذف قبل ما يتأكد إنه الـ chunking نجح
  - الشغل: فحص الـ chunks الفاضية بيصير **قبل** الحذف.
  - **السلوك اللي بيتغيّر:** ملف فاضي مع `do_reset=1` بيرجع نفس الـ 400، بس الـ chunks القديمة **بتضل**. `test_process_empty_file_with_reset_deletes_chunks` بيتعدّل وبيتسمّى `..._keeps_chunks`.
  - Done: الـ test المعدّل + كل الباقي passing.

- [x] B5 `docker/.env.example` بـ `KEY:` بدل `KEY=`
  - الشغل: `MONGO_INITDB_ROOT_USERNAME=` و `MONGO_INITDB_ROOT_PASSWORD=` (بدون قيم). `docker/.env` ما بينلمس.
  - Done: الملف بـ `=`، وما فيه قيم.

---

## Security (كل ثغرة item لحالها)

- [x] S1 (High) فحص النوع والحجم معطّل
  - السبب: `validate_upload_file` بيرجع strings truthy.
  - الشغل: يرجع `False` بالحالتين، والـ signals نفسها.
  - **السلوك اللي بيتغيّر:**
    - نوع غلط بيرجع 400 `file_type_not_supported`.
    - حجم زيادة بيرجع 400 `file_size_exceeded`.
  - الـ tests اللي بتتعدّل:
    - `test_upload_wrong_type_is_currently_accepted` و `test_upload_oversized_is_currently_accepted`: بيتسمّوا `..._returns_400` وبيتوقعوا الـ 400 والـ signal.
    - test الـ `validate_upload_file` بـ 0.5.
  - Done: الـ tests المعدّلة passing، وما بينكتب ملف على الـ disk بالحالتين.

- [x] S2 (High) Path traversal بـ `file_id` تبع `/process`
  - الشغل: `get_file_lodder` بيرجع `None` إذا:
    - `file_id` مش basename (`os.path.basename(file_id) != file_id`)
    - أو الـ path النهائي (`resolve()`) طالع برا فولدر الـ project
  - **السلوك اللي بيتغيّر:** `test_process_path_traversal_currently_reads_outside_project` بيتسمّى `..._returns_400` وبيتوقع 400 `"processing failed"` وصفر chunks.
  - Done:
    - tests جديدة: `"/etc/x.txt"` و `"../other/x.txt"` و `"..\\x.txt"` بيرجعوا 400.
    - ملف عادي لسا بيمرق.

- [x] S3 (High) ما في auth ولا ownership
  - الشغل: entry 🔴 بـ `docs/tech-debt-tracker.md` فيها الخيارات، و `# TECH-DEBT` comment فوق `data_router`. **بدون كود auth.**
  - Done: الـ entry موجودة ومكتوب إنها بتستنى قرار المستخدم.

- [x] S4 (Medium) validation لـ `project_id` بالـ route + containment بـ `get_project_path`
  - الشغل:
    - dependency بالـ route بنفس قاعدة `Project` (`str.isalnum()`، عشان الـ ids العربية تضل مقبولة).
    - `get_project_path` بيرمي error إذا الـ path طالع برا `file_dir`.
  - **السلوك اللي بيتغيّر:** `test_upload_invalid_project_id_returns_500` بيتسمّى `..._returns_422` وبيتوقع 422.
  - Done: tests جديدة (`"مشروع1"` بيرجع 200، و `get_project_path("..")` بيرمي error)، وكل الباقي passing.

- [x] S5 (Medium) فحص الامتداد + magic bytes للـ PDF
  - الشغل: الامتداد لازم يكون من `procces_enums`، و `application/pdf` لازم يبلش بـ `%PDF-`.
  - **السلوك اللي بيتغيّر:** `x.exe` بـ `text/plain` بيرجع 400 `file_type_not_supported`.
  - Done: tests جديدة، و tests الـ upload الباقية passing.

- [x] S6 (Medium) رفض الـ upload الكبير قبل قراءة الـ body
  - الشغل: فحص `Content-Length` مقابل `FILE_MAX_SIZE` (مع هامش للـ multipart).
  - Done: test بـ header كبير بيرجع 400 `file_size_exceeded` وما بينكتب ملف.

- [x] S7 (Medium) MongoDB على localhost بس
  - الشغل: بـ `docker/docker-compose.yaml`، `"27017:27017"` بيصير `"127.0.0.1:27017:27017"`.
  - Done: الملف فيه البورت الجديد.

- [x] S8 (Medium) Rate limiting
  - الشغل: entry 🔴 بـ tech-debt مع اقتراح. **بدون كود.**
  - Done: الـ entry موجودة.

- [x] S9 (Medium) فحص الـ dependencies
  - الشغل: `.venv/bin/pip-audit -r requirements.txt`، والنتيجة بتتسجّل بـ tech-debt (package، CVE، الإصدار اللي فيه الحل)، ومعها ملاحظة إنه `langchain-community` sunset. **بدون ترقية.**
  - Done: الـ entry موجودة.

- [x] S10 (Low) `secrets.choice` بدل `random.choices`
  - Done: ما في `import random` بـ `app/`، و test الطول والحروف (0.5) passing بدون تعديل.

- [x] S11 (Low) حدود على `process_request`
  - الشغل: `chunck_size > 0`، و `overlap_size >= 0`، و `overlap_size < chunck_size`، و `file_id` طوله ≤ 255. اسم الـ field ما بيتغيّر.
  - **السلوك اللي بيتغيّر:** 422 بدل 500 للـ input الغلط.
  - Done: tests جديدة لكل حد، و tests الـ process الباقية passing.

- [x] S12 (Low) timeout صريح لـ Motor
  - الشغل: `MONGODB_TIMEOUT_MS` بـ `Settings` مع default `30000` (نفس الـ default تبع Motor). بيتضاف لـ `.env.example` بدون قيمة. `.env` ما بينلمس.
  - Done: test بيتأكد إنه الـ client بينبنى بـ `serverSelectionTimeoutMS=30000`.

---

## Unit 1 — حذف الحشو
> Done مشترك: `.venv/bin/pytest -q` passing بدون أي تعديل على الـ tests.

- [x] 1.1 Imports مش مستعملة
  - الأماكن: `base_routers.py` (`FastAPI`)، و `data_routers.py` (`FastAPI`)، و `data_controllers.py` (`FastAPI`، `APIRouter`، `Depends`)، و `project_controllers.py` (`UploadFile`، `responses_signal`)، و `base_controllers.py` (`Settings`)، و `base_data_model.py` (`Settings`)، و `project_models.py` (`ObjectId`).
  - Done: `.venv/bin/ruff check app --select F401` بيطلع 0.

- [x] 1.2 Dead code بـ `data_routers.py`
  - الشغل: احذف سطر `project_dir_path = ...` والـ import تبعه اللي صار مش مستعمل، و `_ =`.
  - Done: `ruff --select F401,F841` بيطلع 0، والملفات بتنحفظ بنفس المكان (0.7).

- [x] 1.3 `.replace(" ", "_")` الميت والـ comment تبعه بـ `get_clean_file_name`
  - Done: tests 0.5 passing.

- [x] 1.4 Attributes ما حدا بيقرأها
  - الأماكن: `process_controllers.project_id`، و `base_data_model.app_settings` (مع import الـ `get_settings`).
  - Done: Grep على `self.project_id` و `app_settings` بـ `app/models` و `process_controllers.py` بيطلع فاضي.

- [x] 1.5 `project_controllers.__init__` (wrapper فاضي)
  - Done: الـ class ما فيه `__init__`.

- [x] 1.6 ⚠️ Functions ما حدا بيستدعيها
  - الأماكن: `project_model.get_all_projects`، و `ChunkModel.create_chunk`، و `ChunkModel.get_chunk`، و `assets_model.get_all_project_assets`.
  - Done: Grep على الأسماء الأربعة بـ `app/` فاضي.
  - **ملاحظة:** إذا رح تحتاجهم بالحلقات الجاية، احذف هاد الـ item قبل الـ loop.

- [x] 1.7 Comments ما إلها قيمة أو بتعيد الكود
  - الشغل: احذف كل وحدة من هدول:
    - `#validate the file properties`
    - `# store the assets in the database` (المكرر)
    - `# all info comming and carries the app from main`
    - `## same service file`
    - `## same project.dict()` (مرتين)
    - `#create new project`
    - `# count total number of documents`
    - `# calculate total number of pages` (إذا ضلّت الـ function)
    - `# خلّي السطر الأول متل ما هو`
    - `# hwo many row is del`
  - وصلّح `# importance for arabic and english mexed` لـ comment "ليش" بالإنجليزي الصح.
  - Done: ولا comment من القائمة موجود.

- [x] 1.8 الـ string literal المعلّق بنص `data_routers.py` (سطر 18-23)
  - الشغل: انقل محتواه (ملاحظة ObjectId مقابل str) لـ `docs/learnings.md`، واحذفه من الكود.
  - Done: الملف ما فيه string literal برا الـ functions، والمحتوى موجود بـ `docs/learnings.md`.

- [x] 1.9 `requirements.txt` بالـ dependencies المباشرة بس
  - الشغل: خلّي بس `fastapi`، `uvicorn[standard]`، `python-multipart`، `pydantic`، `pydantic-settings`، `python-dotenv`، `aiofiles`، `motor`، `langchain-community`، `langchain-text-splitters`، `PyMuPDF`، بنفس الإصدارات المنصّبة هلأ.
  - Done:
    - الـ packages اللي انحذفت ومش dependency لحدا (مثلاً `matplotlib`، `pandas`) بتنشال من `.venv` بـ `.venv/bin/pip uninstall -y ...`.
    - بعدها `.venv/bin/pip install -r requirements.txt -r requirements-dev.txt` بيمرق، و `.venv/bin/python -m pip check` نضيف، و `.venv/bin/pytest -q` passing.
    - ولا package محذوف بينعمله import بـ `app/`.

---

## Unit 3 — Docstrings و comments
> الشكل حسب `docs/rules.md` § 4، ومعه module docstring بأول كل ملف فيه كود.
>
> Done مشترك:
> - `.venv/bin/ruff check <paths> --select D100,D101,D102,D103,D106,D107` بيطلع 0.
> - كل docstring فيه `Purpose:`.
> - `pytest -q` passing.

- [x] 3.1 `main.py` و `app/app_factory.py` و `app/helpers/config.py`
- [x] 3.2 `app/routers/` و `app/routers/schemes/`
- [x] 3.3 `app/controllers/`
- [x] 3.4 `app/models/*.py` (الـ models والـ base)
- [x] 3.5 `app/models/db_schemes/` و `app/models/enums/`
- [x] 3.6 Inline comments بتشرح **ليش**
  - الأماكن:
    - الـ `while os.path.exists` بـ `generate_unique_filepath`
    - `exclude_none` مقابل `exclude_unset`
    - الـ batching بـ `insert_many_chunks`
    - `encoding="utf-8"` تبع الـ `TextLoader`
    - ليش `do_reset == 1`
  - Done: كل مكان فوقه comment بسطر.
- [x] 3.7 `.env.example` فيه كل مفاتيح `Settings` بدون قيم
  - Done: كل field بـ `Settings` موجود بـ `.env.example`، وما في قيم حقيقية.

---

## Unit 4 — Clean code fixes
> Done مشترك:
> - كل tests الـ Unit 0 (بعد تعديلات Bugs و Security) passing **بدون تعديل جديد**.
> - `ruff check app main.py` نضيف.
> - كل function جديدة إلها docstring و tests (happy و edge و error).
> - `docs/architecture.md` محدّث.
> - **بدون renames** للأشياء الموجودة.

- [x] 4.1 Magic values → `app/helpers/constants.py`
  - القيم:
    - `BYTES_PER_MB`
    - `FILE_ID_RANDOM_LENGTH=12`
    - `FILES_DIR_RELATIVE_PATH="assets/file"`
    - `DEFAULT_CHUNK_SIZE=100` و `DEFAULT_OVERLAP_SIZE=20`
    - `CHUNK_INSERT_BATCH_SIZE=100`
    - `API_V1_PREFIX="/api/v1"`
    - `LOGGER_NAME="uvicorn.error"`
    - `TEXT_FILE_ENCODING="utf-8"`
    - `DEFAULT_UPLOAD_FILE_NAME="unnamed"`
    - `RESET_CHUNKS_FLAG=1`
  - والـ index direction بيصير `pymongo.ASCENDING`.
  - Done: ولا literal من هدول برا `constants.py`.

- [x] 4.2 Type hints + شيل الـ `# type: ignore`
  - الشغل: return types لكل function، والـ Mongo client والـ db بـ `app.state` بدل attributes على الـ app.
  - Done:
    - `ruff check app --select ANN --ignore ANN401` بيطلع 0.
    - Grep على `type: ignore` بـ `app/` فاضي.

- [x] 4.3 `@lru_cache` على `get_settings`
  - Done: test بيتأكد إنه نفس الـ object، والـ conftest بيعمل `cache_clear()`.

- [x] 4.4 توحيد `create_instance` و `init_collection` بـ `base_data_model`
  - الشغل: كل model بيعرّف `collection_name` و `schema_class` بس.
  - Done: الـ functions موجودة بـ `base_data_model.py` بس، و tests الـ indexes (0.6) passing.

- [x] 4.5 شيل تكرار `random_key + "_" + cleaned_file_name`
  - الشغل: helper اسمه بيبلش بفعل (مثلاً `build_file_id`).
  - Done: الـ concatenation مرة وحدة بس.

- [x] 4.6 Dependency injection بالـ controllers
  - الشغل:
    - `base_controllers(settings=None)`
    - `data_controllers` و `process_controllers` بياخدوا `project_controllers` من برا، والـ default instance جديد.
    - `data_controllers` بينبنى مرة وحدة بكل request.
  - Done: ولا controller بينبنى جوا method، و tests بتمرّر fakes.

- [x] 4.7 نقل كتابة الملف لـ `data_controllers.save_uploaded_file(file, file_path) -> bool` (async)
  - Done: `data_routers.py` ما فيه `aiofiles`، و test الـ write error لسا 400 `file_upload_failed`.

- [x] 4.8 نقل منطق الـ upload (project و asset) من الـ route للـ controller
  - Done:
    - الـ route ما بيعمل import لأي model (بس enums و signals).
    - `upload_file` أقل من 30 سطر.
    - tests 0.7 passing.

- [x] 4.9 نقل منطق الـ process من الـ route لـ `process_controllers`
  - الشغل: functions صغيرة، منها `build_chunk_records(...)`.
  - Done:
    - أمر طول الـ functions بيطلع فاضي لكل `app/`.
    - tests 0.7 passing.

- [x] 4.10 تسجيل الملاحظات اللي برا النطاق بـ `docs/tech-debt-tracker.md` (🔴)
  - الملاحظات:
    - `langchain-community` sunset
    - API § 6 (الـ format، و 201، وقيم signals فيها مسافات)
    - `@app.on_event`
    - `exclude_none` مقابل `exclude_unset`
    - الـ side effect بـ `get_project_path`
  - Done: 5 entries، كل وحدة فيها السبب والحل.

---

## TESTS
- Unit 0: بيبني الـ suite، وهو المرجع للسلوك. الـ tests اللي بتوثّق bugs اسمها فيه `currently`.
- Bugs و Security: كل item بيضيف tests إله، وبيعدّل بس الـ tests المذكورة فيه بالاسم.
- Unit 1 و Unit 4: الـ suite لازم تمرق **بدون تعديل**.
- Unit 3: الـ suite + `ruff --select D1xx`.
