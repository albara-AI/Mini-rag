# Tech Debt Tracker

> التنازلات المقصودة والمعروفة. مش للعوائق المفاجئة (هديك مكانها `BLOCKED.md`).
> - ✅ قرار دائم: ما تغيّره.
> - ⏳ مؤقت بانتظار قرار: ما تبني فوقه.
> - 🔴 debt بدّه تنظيف: ما تصلّحه هلأ، ولازم ينضاف لـ `SPECS.md` كـ item.
>
> ضيف comment بالكود عند كل نقطة debt: `# TECH-DEBT: see docs/tech-debt-tracker.md#<id>`

## ✅ قرارات دائمة

## ⏳ مؤقت بانتظار قرار

### TD-001 — Unit 2: إعادة التسمية والنقل حسب `docs/rules.md` § 5 (بعد الحلقة 17)
- **الحالة:** ⏳ مأجّلة لبعد الحلقة 17 من الكورس، بقرار من المستخدم (2026-12-04).
- **ليش:** الأسماء الحالية لسا ماشية مع الكورس. النقل هلأ بيصعّب المتابعة مع الحلقات الجاية.
- **لحد ذلك الوقت:** ممنوع تعمل rename أو نقل لأي ملف أو class أو function موجود. الكود الجديد بيتبع § 5 جوا الملفات الموجودة.
- **لما تنفتح:** كل سطر تحت item لحاله بـ `SPECS.md`، مع تحديث كل الـ imports والـ tests و `docs/architecture.md`.
- **المرجع الكامل:** `tasks/refactor-cleanup/specs.md` § 1

**ملفات وفولدرات**
- `app/routers/` → `app/routes/`، و `base_routers.py` → `base_routes.py`، و `data_routers.py` → `data_routes.py`
- `app/routers/schemes/data_schemes.py` → `app/schemas/data_schema.py`
- `app/helpers/config.py` → `app/core/config.py`
- `app/controllers/{base,data,process,project}_controllers.py` → `*_controller.py`
- `app/models/project_models.py` → `project_model.py`
- `app/models/assets_model.py` → `asset_model.py`
- `app/models/db_schemes/` → `db_schemas/`، و `assite.py` → `asset.py`
- `app/models/enums/AssetTypeEnum.py` → `asset_type_enum.py`
- `app/models/enums/data_base_enums.py` → `database_enum.py`
- `app/models/enums/procces_enums.py` → `processing_enum.py`
- `app/models/enums/responses_enums.py` → `response_signal_enum.py`

**Classes (→ PascalCase)**
- `base_controllers` → `BaseController`
- `data_controllers` → `DataController`
- `process_controllers` → `ProcessController`
- `project_controllers` → `ProjectController`
- `base_data_model` → `BaseDataModel`
- `project_model` → `ProjectModel`
- `assets_model` → `AssetModel`
- `process_request` → `ProcessRequest`
- `data_base_enums` → `DatabaseEnum`
- `procces_enums` → `ProcessingEnum`
- `responses_signal` → `ResponseSignal`

**Functions و variables**
- `get_file_extention` → `get_file_extension`
- `get_file_lodder` → `get_file_loader`
- `assets_model.create_project` → `create_asset`
- `welcome` → `get_welcome`
- `process_endpoint` → `process_project_file`
- `startup_db_client` / `shutdown_db_client` → `connect_db_client` / `close_db_client`
- Instances: `ProjectModel` / `ProcessRontrollers` / `Chunk_Model` → `project_model` / `process_controller` / `chunk_model`
- `no_records` → `inserted_chunks_count`
- `file_chunk_record` → `file_chunk_records`
- `file_ex` → `file_extension`
- `text_spliter` → `text_splitter`
- `rec` → `record`
- ⚠️ `chunck_size` → `chunk_size`: هاد field بالـ API، فتغييره **breaking change**. بدّه قرار لحاله (version جديدة أو alias).

**Tests:** الـ test files اللي بتنعمل بـ Unit 0 بتاخد أسماء الملفات الحالية، وبتنقلب معها لما ينفتح هاد الـ entry.

## 🔴 بدّه تنظيف

### TD-002 — ما في authentication ولا authorization (S3، High)
- **الحالة:** 🔴 بيستنى قرار المستخدم. ما في كود auth بهاد الـ branch، لأنه feature مش refactor.
- **المشكلة:** كل endpoints `/api/v1/data/*` مفتوحة. أي حدا بيعرف الـ URL بيقدر:
  - يرفع ملفات على أي `project_id`
  - يعالجها
  - يعمل `do_reset=1` ويمسح chunks أي project (IDOR، لأنه ما في ownership للـ projects)
- **المكان:** `app/routers/data_routers.py` (فوق `data_router` في comment `# TECH-DEBT`)
- **الخيارات:**
  1. **API key بـ header** (`X-API-Key`) عن طريق FastAPI dependency، والمفتاح بالـ `.env`. أبسط اشي، ومناسب لو الـ API داخلي لتطبيق واحد.
  2. **JWT (OAuth2 password / bearer)** مع collection `users`، وحقل `owner_id` على الـ `projects`، وفحص الـ ownership بكل endpoint. ضروري لو في أكتر من مستخدم.
- **لما تنحل:** item جديد بـ `SPECS.md`، وبيشمل tests للـ 401 و 403 (مستخدم بيحاول يوصل project مش إله).

### TD-003 — ما في rate limiting (S8، Medium)
- **الحالة:** 🔴 بيستنى قرار المستخدم. ما في كود، لأنه بدّه dependency جديدة أو إعداد infrastructure.
- **المشكلة:** `/api/v1/data/upload/*` (disk + DB) و `/api/v1/data/process/*` (CPU للـ PDF parsing والـ chunking، و bulk writes) ما عليهم أي حد للطلبات. client واحد بيقدر يعبّي الـ disk أو يوقّف السيرفر.
- **الخيارات:**
  1. **`slowapi`** (limiter فوق FastAPI، مثلاً `10/minute` لكل IP على الـ upload و `5/minute` على الـ process). بيحتاج package جديد، و storage (memory أو Redis) إذا في أكتر من worker.
  2. **Reverse proxy** (nginx `limit_req` أو Traefik) قدّام الـ app. ما بيحتاج كود، بس بدّه deployment.
- **لما تنحل:** item جديد بـ `SPECS.md` مع tests للـ 429.

### TD-004 — dependencies فيها ثغرات معروفة (S9، Medium)
- **الحالة:** 🔴 الترقية بدها item جديد بـ `SPECS.md` بعد موافقتك. ما رقّيت اشي بهاد الـ branch.
- **الأمر:** `.venv/bin/pip-audit -r requirements.txt` (2026-12-04)
- **النتيجة:**

| Package | الإصدار | عدد الثغرات | أول إصدار فيه الحل | مين بيحتاجه |
|---|---|---|---|---|
| ~~`pillow`~~ | 12.3.0 | 42 (PYSEC-2026-43xx، GHSA-*) | 13.0.0 | ✅ انشال مع `matplotlib` بـ item 1.9. `pip-audit` ما عاد يطلعه |
| `dnspython` | 2.8.0 | 2 (GHSA-45c3-73f7-pv4m، GHSA-vvf4-9x63-8xvv) | 2.9.2 | `pymongo` (عن طريق `motor`). بدّه pin صريح `dnspython>=2.9.2` |

- **`langchain-community`:** الـ package نفسه بيطبع إنه **sunset** وما عاد ينصان (warning بكل import). الـ loaders (`TextLoader`، `PyMuPDFLoader`) لازم تنتقل لـ standalone integration packages، أو تنكتب بـ `fitz` مباشرة.
- **لما تنحل:** item لكل package (ترقية + `pytest -q` + `pip-audit` نضيف).

### TD-005 — `langchain-community` صار sunset
- **السبب:** الـ package بيطبع `DeprecationWarning: langchain-community is being sunset and is no longer actively maintained` بكل import. وما رح ينزل إله تصليحات أمنية.
- **المكان:** `app/controllers/process_controllers.py` (`TextLoader`، `PyMuPDFLoader`).
- **الحل المقترح:** loader بسيط بـ `fitz` (PyMuPDF، موجود أصلاً) للـ PDF، و `open(..., encoding="utf-8")` للـ txt، وبهيك بنشيل `langchain-community` كله. أو بننتقل لـ standalone integration package إذا طلع.

### TD-006 — الـ API ما بيمشي على `docs/rules.md` § 6
- **السبب:** الـ refactor ما غيّر شكل الـ responses عن قصد. هاي الفروقات:
  - الـ errors شكلها `{"signal": "..."}` بدل `{"error": {"code": "...", "message": "..."}}`، و 422 تبع `validate_project_id` شكلها `{"detail": "..."}` (default تبع FastAPI). يعني في 3 أشكال errors مختلفة.
  - الـ upload بيرجع **200** بدل **201** (عم ينعمل resource).
  - ملف مش موجود بـ `/process` (`missing.txt` أو `missing.pdf`) بيرجع **500** بدل **404**.
  - قيمتين بـ `responses_signal` فيهم مسافات: `"processing failed"` و `"processing success"`. الباقي snake_case.
  - الـ project بينعمل بالـ DB حتى لو الملف انرفض بالـ validation (`upload_project_file` بيعمل get-or-create قبل).
  - ما في response models بالـ OpenAPI.
- **الحل المقترح:** API version جديدة (`/api/v2`) فيها error format موحّد، و status codes صح، و response models. و `/api/v1` بيضل لحد ما الـ clients ينتقلوا.

### TD-007 — `@app.on_event` deprecated
- **المكان:** `app/app_factory.py::create_app` (`startup_db_client`، `shutdown_db_client`).
- **السبب:** FastAPI بينصح بـ `lifespan` بدل `on_event`، وبيطبع `DeprecationWarning`.
- **الحل المقترح:** `@asynccontextmanager async def lifespan(app)` بيفتح الـ client قبل الـ `yield` وبيسكّره بعده، و `MiniRagApp(lifespan=lifespan)`.

### TD-008 — `exclude_none` مقابل `exclude_unset` مش متناسقين
- **المكان:** `project_models.create_project` و `assets_model.create_project` (`exclude_none`)، و `ChunkModel.insert_many_chunks` (`exclude_unset`).
- **السبب:** الاتنين بيشيلوا `_id` الفاضي، بس بقواعد مختلفة. مع `exclude_none` أي field اختياري `None` ما بينحفظ أبداً (مثلاً `asset_config`). ومع `exclude_unset` بينحفظ إذا انحط `None` صراحة.
- **الحل المقترح:** helper واحد بـ `base_data_model` (مثلاً `build_document(model)`) بقاعدة واحدة، مع tests لكل الـ schemas.

### TD-009 — `get_project_path` اسمه `get_` بس فيه side effect
- **المكان:** `app/controllers/project_controllers.py::get_project_path`.
- **السبب:** بيعمل `os.makedirs`، فمجرد "قراءة" الـ path بتعمل فولدر على الـ disk. مثلاً `process_controllers(...)` بيعمل فولدر حتى لو الـ file_id غلط.
- **الحل المقترح:** تقسيمها لـ `get_project_path` (حساب بس) و `ensure_project_path` (بيعمل الفولدر)، واستعمال التانية بس قبل الكتابة. ومرتبطة بـ TD-001 (rename).
