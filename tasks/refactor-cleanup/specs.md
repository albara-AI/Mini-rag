# refactor/cleanup — Audit report (Mini-Rag)

- **Repo:** `albara-AI/Mini-rag`، branch `main` (`4e3de5e`) + الشغل اللي مش committed (assets: `assets_model.py`، `AssetTypeEnum.py`، والتعديلات على `data_routers.py`)
- **الهدف:** refactor للكود بـ `app/` **بدون ما يتغيّر السلوك**.
- **الاستثناءات:** items الـ Bugs والـ Security بتغيّر السلوك، وكل item منهم مكتوب فيه شو بالضبط بيتغيّر.
- **Renames (Unit 2):** مأجّلة لبعد الحلقة 17، ومسجّلة بـ `docs/tech-debt-tracker.md` تحت ⏳. هون موجودة للمرجع بس.
- **الخطة:** `SPECS.md`

> ⚠️ **أهم اشي:** الكود الحالي **ما بيشتغل** من root الـ repo:
> - `uvicorn main:app` بيوقع بـ `ModuleNotFoundError: No module named 'models'` (`app/routers/data_routers.py:14-15`).
> - ومعالجة أي PDF بتوقع بـ `TypeError` (تفاصيل بـ § 6).
>
> فما في "سلوك حالي" نقدر نحميه بالـ tests قبل ما نصلّح الـ import. عشان هيك تصليحه item بـ Unit 0.

---

## 1. ملفات وفولدرات وأسماء مخالفة لـ § 5 (⏳ مأجّلة، مش بالـ SPECS)

### ملفات وفولدرات
| الحالي | المقترح | ليش |
|---|---|---|
| `app/routers/` | `app/routes/` | § 5 بيسمّي الفولدر `routes/` |
| `app/routers/base_routers.py` | `app/routes/base_routes.py` | بيتبع الفولدر |
| `app/routers/data_routers.py` | `app/routes/data_routes.py` | بيتبع الفولدر |
| `app/routers/schemes/data_schemes.py` | `app/schemas/data_schema.py` | § 5: `schemas/` على مستوى الطبقات، و "schemes" غلط إملائي |
| `app/helpers/config.py` | `app/core/config.py` | § 5: الـ config مكانها `core/` |
| `app/controllers/base_controllers.py` | `app/controllers/base_controller.py` | الملف فيه controller واحد |
| `app/controllers/data_controllers.py` | `app/controllers/data_controller.py` | نفس السبب |
| `app/controllers/process_controllers.py` | `app/controllers/process_controller.py` | نفس السبب |
| `app/controllers/project_controllers.py` | `app/controllers/project_controller.py` | نفس السبب |
| `app/models/project_models.py` | `app/models/project_model.py` | متناسق مع `chunk_model.py` |
| `app/models/assets_model.py` | `app/models/asset_model.py` | مفرد |
| `app/models/db_schemes/` | `app/models/db_schemas/` | غلط إملائي |
| `app/models/db_schemes/assite.py` | `app/models/db_schemas/asset.py` | غلط إملائي |
| `app/models/enums/AssetTypeEnum.py` | `app/models/enums/asset_type_enum.py` | snake_case |
| `app/models/enums/data_base_enums.py` | `app/models/enums/database_enum.py` | |
| `app/models/enums/procces_enums.py` | `app/models/enums/processing_enum.py` | غلط إملائي |
| `app/models/enums/responses_enums.py` | `app/models/enums/response_signal_enum.py` | لازم يطابق الـ class |

### Classes (لازم PascalCase)
| الحالي | المقترح |
|---|---|
| `base_controllers` | `BaseController` |
| `data_controllers` | `DataController` |
| `process_controllers` | `ProcessController` |
| `project_controllers` | `ProjectController` |
| `base_data_model` | `BaseDataModel` |
| `project_model` | `ProjectModel` |
| `assets_model` | `AssetModel` |
| `process_request` | `ProcessRequest` |
| `data_base_enums` | `DatabaseEnum` |
| `procces_enums` | `ProcessingEnum` |
| `responses_signal` | `ResponseSignal` |

### Functions و variables
| المكان | الحالي | المقترح |
|---|---|---|
| `process_controllers` | `get_file_extention`، `get_file_lodder` | `get_file_extension`، `get_file_loader` |
| `assets_model` | `create_project` (بيعمل asset!) | `create_asset` |
| `data_routers` | `process_endpoint`، `welcome` | `process_project_file`، `get_welcome` |
| `app_factory` | `startup_db_client`، `shutdown_db_client` | `connect_db_client`، `close_db_client` |
| `data_routers` | `ProjectModel`، `ProcessRontrollers`، `Chunk_Model` (instances بأسماء classes، وفي غلط إملائي) | `project_model`، `process_controller`، `chunk_model` |
| `data_routers` | `no_records`، `file_chunk_record` | `inserted_chunks_count`، `file_chunk_records` |
| `process_controllers` | `file_ex`، `text_spliter`، `rec`، `chunk` (هي list) | `file_extension`، `text_splitter`، `record`، `chunks` |
| `data_schemes.process_request` | `chunck_size` | `chunk_size`. ⚠️ هاد اسم field بالـ API، فتغييره **breaking change** للـ clients |

---

## 2. Functions و classes بدون docstring
**ولا وحدة.** المجموع: 38 function، و16 class، و24 module.

| الملف | Functions / classes |
|---|---|
| `main.py` | (module بس) |
| `app/app_factory.py` | `create_app`، `startup_db_client`، `shutdown_db_client` |
| `app/helpers/config.py` | `Settings`، `get_settings` |
| `app/routers/base_routers.py` | `welcome` |
| `app/routers/data_routers.py` | `upload_file`، `process_endpoint` |
| `app/routers/schemes/data_schemes.py` | `process_request` |
| `app/controllers/base_controllers.py` | class، `__init__`، `generate_random_string` |
| `app/controllers/data_controllers.py` | class، `__init__`، `validate_upload_file`، `generate_unique_filepath`، `get_clean_file_name` |
| `app/controllers/process_controllers.py` | class، `__init__`، `get_file_extention`، `get_file_lodder`، `get_file_content`، `process_file_contents` |
| `app/controllers/project_controllers.py` | class، `__init__`، `get_project_path` |
| `app/models/base_data_model.py` | class، `__init__` |
| `app/models/project_models.py` | class، `__init__`، `create_instance`، `init_collection`، `create_project`، `get_project_or_create_one`، `get_all_projects` |
| `app/models/assets_model.py` | class، `__init__`، `create_instance`، `init_collection`، `create_project`، `get_all_project_assets` |
| `app/models/chunk_model.py` | class، `__init__`، `create_instance`، `init_collection`، `create_chunk`، `get_chunk`، `insert_many_chunks`، `delete_chunks_by_project_id` |
| `app/models/db_schemes/*.py` | `Project` (+ `validate_project_id`، `get_index`)، `Asset` (+ `get_index`)، `DataChunk` (+ `get_index`) |
| `app/models/enums/*.py` | `AssetTypeEnum`، `data_base_enums`، `procces_enums`، `responses_signal` |

---

## 3. كود الحشو (§ 3)

### Imports مش مستعملة
| الملف | الـ import |
|---|---|
| `app/routers/base_routers.py` | `FastAPI` |
| `app/routers/data_routers.py` | `FastAPI`، و `project_controllers` (بيصير مش مستعمل بعد ما ينحذف `project_dir_path`) |
| `app/controllers/data_controllers.py` | `FastAPI`، `APIRouter`، `Depends` |
| `app/controllers/project_controllers.py` | `UploadFile`، `responses_signal` |
| `app/controllers/base_controllers.py` | `Settings` |
| `app/models/base_data_model.py` | `Settings` |
| `app/models/project_models.py` | `ObjectId` |

### Dead code
| المكان | الكود | ليش ميت |
|---|---|---|
| `data_routers.py:61` | `project_dir_path = project_controllers().get_project_path(...)` | ما حدا بيقرأ الـ variable، والفولدر أصلاً بينعمل جوا `generate_unique_filepath` |
| `data_routers.py:145` | `_ = await ...` | الـ `_ =` ما إله داعي |
| `data_controllers.py:52` | `.replace(" ", "_")` | الـ `re.sub(r'[^\w.]', ...)` اللي قبله بيشيل المسافات أصلاً |
| `process_controllers.py:14` | `self.project_id` | attribute ما حدا بيقرأه |
| `project_controllers.py:7-8` | `__init__` بيستدعي `super()` بس | wrapper فاضي |
| `base_data_model.py:8` | `self.app_settings` | ولا model بيستعمله |
| `project_models.py:52` | `get_all_projects` | ما حدا بيستدعيه |
| `chunk_model.py:32,37` | `create_chunk`، `get_chunk` | ما حدا بيستدعيهم |
| `assets_model.py:41` | `get_all_project_assets` | ما حدا بيستدعيه **لهلأ** (غالباً بالحلقة الجاية) |
| `data_routers.py:18-23` | string literal معلّق بنص الملف | مش docstring ومش comment. ملاحظة تعليمية لازم تتحوّل لـ comment أو تنتقل لـ `docs/learnings.md` |
| `requirements.txt` | `matplotlib`، `pandas`، `contourpy`، `fonttools`، `kiwisolver`، `cycler`، `pyparsing`، `pillow`، `httpx2`، `httpcore2`... | ولا وحدة منهم بتنعمل import. الملف شكله `pip freeze` كامل، مش الـ dependencies المباشرة |

### `print` و الكود المعمول له comment
- `print`: ما في.
- كود معمول له comment: ما في.

### Comments بتعيد شو بيعمل الكود، أو ما إلها قيمة
- `data_routers.py`:
  - `#validate the file properties`
  - `# store the assets in the database` **مكرر مرتين** (سطر 82 و 84)
  - `# all info comming and carries the app from main`
- `data_controllers.py`: `## same service file`، و `# replace spaces with underscore`
- `project_models.py` و `assets_model.py`: `## same project.dict()`، و `#create new project`، و `# count total number of documents`، و `# calculate total number of pages`
- `chunk_model.py`: `# خلّي السطر الأول متل ما هو` (الـ comments لازم تكون بالإنجليزي)، و `# hwo many row is del`
- `process_controllers.py`: `# importance for arabic and english mexed`. هاد comment "ليش" ومفيد، بس لازم يتصلّح إملائياً

---

## 4. مخالفات Clean Code (§ 2)

### Functions طويلة (> 30 سطر)
| Function | الطول | المشكلة |
|---|---|---|
| `data_routers.py::upload_file` | ~70 سطر | DB وvalidation وكتابة على الـ disk وبناء الـ `Asset`، كله بالـ route |
| `data_routers.py::process_endpoint` | ~66 سطر | DB وloading وchunking وreset وبناء الـ records، كله بالـ route |

### الطبقات بتحكي مع بعض غلط
- الـ routes بتبني `project_model` و `assets_model` و `ChunkModel` وبتستدعي الـ DB مباشرة. هاد مخالف لـ route ← controller ← model.
- الـ route بيكتب الملف بـ `aiofiles`، وبيبني `Asset` و `DataChunk`. هاد business logic بالـ route.
- **Dependencies مبنية من جوا بدل injection:**
  - `get_settings()` جوا `base_controllers.__init__`
  - `project_controllers()` جوا `generate_unique_filepath` و `process_controllers.__init__`
  - `data_controllers()` بينبنى **مرتين** بنفس الـ request
- `get_settings()` بيقرأ `.env` من جديد بكل استدعاء (ما عليه `lru_cache`).
- `app.mongo_conn` و `app.db_client` attributes على الـ `FastAPI` object مع `# type: ignore`. المكان الصح إلهم `app.state`.

### Magic values
| القيمة | المكان |
|---|---|
| `1024 * 1024` | `data_controllers.__init__` |
| `12` | `generate_random_string` |
| `"assets/file"` | `base_controllers.__init__` |
| `100` / `20` | defaults مكررة بـ `process_request` و `process_file_contents` |
| `100` | `insert_many_chunks(batch_size)` |
| `10` | `get_all_projects(page_size)` |
| `"/api/v1"` | مكرر بالـ routers الاتنين |
| `"uvicorn.error"` | `data_routers.py` |
| `"utf-8"` | `process_controllers.py` |
| `"unnamed"` | `data_routers.py` |
| `do_reset == 1` | `data_routers.py` |
| `1` (اتجاه الـ index) | `db_schemes/*.get_index` |

### Duplication
- `create_instance` و `init_collection` منسوخين حرفياً بـ 3 models.
- `random_key + "_" + cleaned_file_name` مكرر 3 مرات.

### Type hints
- ما في return types أبداً.
- `validate_upload_file` بيرجع `str` أو `bool` بنفس الخانة (تفاصيل بـ S1).
- 7 `# type: ignore` بيخبّوا مشاكل حقيقية بالـ types.

### ملاحظات برا نطاق الـ refactor (بتتسجّل بـ tech-debt)
- `langchain-community` صار **sunset** (الـ warning بيطلع بكل import).
- **API § 6:**
  - الـ errors شكلها `{"signal": ...}` بدل `{"error": {...}}`.
  - الـ upload بيرجع 200 بدل 201.
  - `PROCESSING_FAILED` و `PROCESSING_SUCCESS` قيمهم فيها مسافات (`"processing failed"`).
- `@app.on_event` deprecated.
- الـ serialization مش متناسق: `exclude_none` بـ project و asset، و `exclude_unset` بـ chunk.
- `get_project_path` اسمه `get_` بس بيعمل `makedirs`.

---

## 5. Git / repo hygiene
- **`app/models/.gitignore` فيه `db_schemes`**، يعني **الـ DB schemas مش بالـ git أصلاً** (`git ls-files` ما بيطلعهم). أي clone للـ repo بيوقع على الـ import. وإذا الـ loop عدّل عليهم ما رح يقدر يعمل commit إلا بـ `git add -f`.
- الشغل الحالي على الـ assets مش committed، وبنفس الوقت الكود على `main` ما بيشتغل.
- **مفحوص وتمام:** `.env` و `docker/.env` و `docker/mongodb/` (بيانات الـ DB) و `app/assets/file/` (فيها PDFs شخصية) كلهم ignored، وما انعمللهم commit.

---

## 6. Bugs (مش security، بس بتغيّر السلوك لما تتصلّح)
| # | الـ bug | المكان | السلوك الحالي |
|---|---|---|---|
| B1 | `from models.chunk_model ...` و `from models.assets_model ...` لازم يكونوا `from app.models...` | `data_routers.py:14-15` | الـ app ما بيقلع من الـ root |
| B2 | `PyMuPDFLoader(file_path, encoding="utf-8")`. الـ `encoding` بيوصل لـ `page.get_text()` | `process_controllers.py:32` | **أي PDF** بيطلع `TypeError` وبيرجع 500 (جرّبتها على PyMuPDF 1.24.3 + langchain-community 0.4.2) |
| B3 | `if not os.path.exists(project_id)` بيفحص الـ id نفسه كـ path نسبي من الـ CWD، مش فولدر الـ project | `project_controllers.py:15` | إذا في فولدر بالـ CWD اسمه نفس الـ id (مثلاً `app`)، فولدر الـ project ما بينعمل |
| B4 | الـ `do_reset` بيحذف الـ chunks **قبل** ما يتأكد إنه الـ chunking نجح | `data_routers.py:144-152` | ملف فاضي مع `do_reset=1` بيحذف كل chunks الـ project وبيرجع `processing_failed` |
| B5 | `docker/.env.example` مكتوب بـ `KEY:` بدل `KEY=` | `docker/.env.example` | الـ compose ما بيقرأ القيم إذا انعمل نسخ للـ example متل ما هو |

---

## 7. الثغرات (حسب `docs/security.md`)
| # | Severity | الثغرة | المكان | الحل المقترح | بيغيّر السلوك؟ |
|---|---|---|---|---|---|
| S1 | **High** | `validate_upload_file` بيرجع `"False types"` أو `"False size"`، وهدول strings **truthy**، فـ `if not is_valid` ما بيتحقق أبداً. **فحص النوع والحجم معطّل بالكامل**: أي ملف بأي حجم بيترفع | `data_controllers.py:16,19` | يرجع `False` | نعم: الملفات الغلط بترجع 400 |
| S2 | **High** | Path traversal بـ `file_id` تبع `/process`: `os.path.join(project_path, file_id)` بدون أي فحص. `file_id="/etc/x.txt"` أو `"../1/<file>.pdf"` بيقرأ أي `.txt` أو `.pdf` على السيرفر (ومن projects تانية) وبيخزنه بـ chunks الـ project | `process_controllers.get_file_lodder` | `basename` بس، والـ path النهائي (`resolve()`) لازم يكون جوا فولدر الـ project | نعم: بيرجع 400 `processing_failed` |
| S3 | **High** | ما في authentication ولا ownership على أي endpoint (IDOR) | `data_routers.py` | auth. هاد feature، **بدّه قرار منك** | نعم |
| S4 | Medium | `project_id` بيوصل لـ `os.makedirs` بدون validation بالـ route. الحماية بس من ترتيب الاستدعاء (الـ validator تبع `Project` بيشتغل قبل)، والـ input الغلط بيرجع 500 | `project_controllers.get_project_path` | dependency بالـ route بنفس قاعدة `isalnum()` + فحص containment | نعم: 422 بدل 500 |
| S5 | Medium | نوع الملف بينفحص من `content_type` اللي بيبعته الـ client بس، والامتداد ما بينفحص | `validate_upload_file` | فحص الامتداد (`procces_enums`) + magic bytes للـ PDF | نعم |
| S6 | Medium | ما في حد على حجم الـ request. الملف كله بيوصل قبل أي فحص | `upload_file` | فحص `Content-Length` قبل الاستقبال | نعم: الرفض بصير أبكر |
| S7 | Medium | MongoDB مفتوح على `0.0.0.0:27017` | `docker/docker-compose.yaml` | `127.0.0.1:27017:27017` | لا، للتطوير المحلي |
| S8 | Medium | ما في rate limiting على `/upload` و `/process` | routes | **بدّه قرار** (dependency جديدة) | نعم |
| S9 | Medium | `langchain-community` sunset، و `requirements.txt` فيه packages ما إلها داعي (attack surface)، والـ dependencies ما انفحصت | `requirements.txt` | `pip-audit` + تسجيل النتائج | لا |
| S10 | Low | `random.choices` لتوليد الـ file IDs (مش cryptographically secure) | `generate_random_string` | `secrets.choice` | لا |
| S11 | Low | `process_request` بدون حدود: `chunck_size` سالب أو overlap ≥ chunk بيعمل exception وبيرجع 500، و `file_id` بدون حد للطول | `data_schemes.py` | `Field(gt=0, ...)` + validator | نعم: 422 بدل 500 |
| S12 | Low | Motor client بدون timeout صريح | `app_factory.py` | `serverSelectionTimeoutMS` من الـ config بـ default 30000 | لا |

**مفحوص وتمام:**
- ما في secrets بالكود، والـ `.env` ignored، و `.env.example` فاضي.
- الـ logs ما بتطبع secrets.
- ما في `eval` أو `exec` أو `pickle` أو `shell=True` أو SQL.
- اسم الملف المرفوع بيتولّد من السيرفر وبيتنضّف.
- ما في stack traces بالـ responses.
- ما في LLM calls لهلأ.
