# Architecture

> هاد الملف بيوصف **وين** بيعيش كل اشي، مش **كيف** بيشتغل (الكود هو المرجع).
> Claude Code بيحدّثه بعد كل item بيضيف أو بيغيّر function أو طبقة أو ربط.
> قاعدة: كل function هون لازم تكون موجودة بالكود، وكل public function بالكود لازم تكون هون.
>
> **الحالة:** معبّى حسب الـ working tree تبع `main` (`4e3de5e` + شغل الـ assets اللي مش committed)، قبل الـ refactor. كل المسارات نسبةً لـ root الـ repo.

---

## 0. Stack
- Language: Python 3.10 (`mini-rag-env/` 3.10.12)
- Framework: FastAPI 0.162.5 + Uvicorn 0.54.0
- Database: MongoDB 8 (`docker/docker-compose.yaml`، image `mongo:8`، port `127.0.0.1:27017` (localhost بس)، والبيانات بـ `docker/mongodb/`)، عن طريق Motor 3.7.1 (async)
- Libraries: langchain-community 0.4.2 (`TextLoader`، `PyMuPDFLoader`)، langchain-text-splitters 1.1.3، PyMuPDF 1.24.3، pydantic 2 + pydantic-settings 2.15، aiofiles. `requirements.txt` فيه الـ dependencies المباشرة بس، و `requirements-dev.txt` فيه أدوات الـ tests والـ lint
- Config: `.env` بالـ root (بينقرا من الـ CWD) عن طريق `app/helpers/config.py::Settings`
- Test framework: pytest 8.3 + pytest-asyncio + mongomock-motor (`requirements-dev.txt`، `pytest.ini`)، و ruff للـ lint
- Run command: `cd docker && docker compose up -d`، وبعدها من الـ root: `uvicorn main:app --reload`
- Test command: `.venv/bin/pytest -q` من الـ root (الـ fixtures بـ `tests/conftest.py`: env vars وهمية، و mongomock-motor، و `tmp_path` بدل `app/assets/file`)

## 1. صورة الطبقات

```mermaid
flowchart TD
    MAIN[main.py] --> FAC[app/app_factory.py<br/>create_app + startup/shutdown]
    FAC --> R[app/routers/<br/>base_routers, data_routers]
    R --> SCH[app/routers/schemes/<br/>process_request]
    R --> C[app/controllers/<br/>data, process, project, base]
    C --> M[app/models/<br/>project_model, assets_model, ChunkModel, base_data_model]
    R --> CFG[app/helpers/config.py]
    C --> CFG
    C --> FS[(Filesystem<br/>app/assets/file/&lt;project_id&gt;/)]
    C --> LC[LangChain loaders + splitter]
    M --> DBS[app/models/db_schemes/<br/>Project, Asset, DataChunk]
    M --> ENUM[app/models/enums/]
    C --> ENUM
    M --> DB[(MongoDB<br/>projects, assets, chunks)]
```

> من بعد 4.8 و 4.9: الـ routes ما بتحكي مع الـ models أبداً (route ← controller ← model).

---

## 2. الطبقات وشو جوا كل وحدة

### 2.0 App entry
| Function | File | الوظيفة |
|---|---|---|
| `MiniRagApp` | `app/app_factory.py` | subclass من `FastAPI` بيعلن الـ types تبع `mongo_conn` و `db_client` |
| `create_app` | `app/app_factory.py` | بيبني `MiniRagApp`، وبيسجّل الـ middleware والـ events، وبيضيف الـ routers |
| `reject_oversized_upload` | `app/app_factory.py` | HTTP middleware: بيرجع 400 `file_size_exceeded` قبل ما يوصل الـ body إذا الـ upload كبير |
| `is_upload_too_large` | `app/app_factory.py` | `POST /api/v1/data/upload/*` مع `Content-Length` أكبر من `FILE_MAX_SIZE` MB + 64KB |
| `startup_db_client` (nested) | `app/app_factory.py` | بيفتح `AsyncIOMotorClient` (`serverSelectionTimeoutMS` = `MONGODB_TIMEOUT_MS`)، وبيحط `app.mongo_conn` و `app.db_client` |
| `shutdown_db_client` (nested) | `app/app_factory.py` | بيسكّر الـ Mongo connection |
| `app` | `main.py` | `create_app()`. هاد الـ target تبع uvicorn |

### 2.1 Routes / API layer
**المسؤولية:** يستقبل الـ request، ويعمل validate، ويستدعي الـ controller، ويرجع response.
الـ routes بتحوّل `UploadResult` و `ProcessResult` لـ `JSONResponse` بس.

```mermaid
flowchart LR
    REQ([HTTP Request]) --> ROUTE[route function] --> CTRL[controller] --> RES([JSONResponse signal])
```

| Function | File | الوظيفة |
|---|---|---|
| `welcome` | `app/routers/base_routers.py` | `GET /api/v1/`: بيرجع `app_name` و `app_version` |
| `validate_project_id` | `app/routers/data_routers.py` | dependency: `project_id` لازم يكون `isalnum()`، وإلا 422 قبل أي DB أو disk |
| `upload_file` | `app/routers/data_routers.py` | `POST /api/v1/data/upload/{project_id}`: بيعمل validate وبيحفظ الملف وبيسجّل asset. بيرجع `file_id` و `asset_id` و `project_id` |
| `process_endpoint` | `app/routers/data_routers.py` | `POST /api/v1/data/process/{project_id}`: ملف واحد (`file_id`) بيتقسّم chunks، وبيتخزن، مع `do_reset` اختياري |
| `process_request` (schema) | `app/routers/schemes/data_schemes.py` | `file_id` (إلزامي، ≤ 255)، `chunck_size=100` (> 0)، `overlap_size=20` (≥ 0)، `do_reset=0` |
| `process_request.validate_overlap_smaller_than_chunk` | `app/routers/schemes/data_schemes.py` | `overlap_size` لازم يكون أصغر من `chunck_size`، وإلا 422 |

### 2.2 Controllers
**المسؤولية:** الـ business logic (الملفات والـ chunking).

```mermaid
flowchart LR
    BC[base_controllers<br/>settings + file_dir] --> DC[data_controllers]
    BC --> PC[process_controllers]
    BC --> PJ[project_controllers]
    DC --> PJ
    PC --> PJ
```

| Function | File | الوظيفة |
|---|---|---|
| `base_controllers.__init__` | `app/controllers/base_controllers.py` | `settings` بتيجي من برا (default: `get_settings()`)، وبيحدد `file_dir` = `app/assets/file` |
| `base_controllers.generate_random_string` | `app/controllers/base_controllers.py` | string عشوائي `[a-z0-9]` بطول 12، بـ `secrets` (cryptographically secure) |
| `data_controllers.__init__` | `app/controllers/data_controllers.py` | `settings` و `project_controller` بيجوا من برا (اختياريين)، و `size_scale` (MB → bytes) |
| `data_controllers.validate_upload_file` | `app/controllers/data_controllers.py` | فحص الـ content type، والامتداد، والحجم، وتوقيع الـ PDF. بيرجع `(is_valid: bool, signal)` |
| `data_controllers.has_supported_extension` | `app/controllers/data_controllers.py` | الامتداد (case-insensitive) لازم يكون من `procces_enums` |
| `data_controllers.has_pdf_signature` | `app/controllers/data_controllers.py` | أول 5 bytes لازم يكونوا `%PDF-`، وبيرجّع مكان القراءة للبداية |
| `data_controllers.generate_unique_filepath` | `app/controllers/data_controllers.py` | `<random>_<clean_name>` ما إله تكرار، وبيرجع `(path, file_id)` |
| `UploadResult` (dataclass) | `app/controllers/data_controllers.py` | نتيجة الـ upload بدون HTTP: `is_success`، `signal`، والـ ids |
| `data_controllers.upload_project_file` (async) | `app/controllers/data_controllers.py` | الـ use case كامل: project، و validate، و path، و save، و asset |
| `data_controllers.create_file_asset` (async) | `app/controllers/data_controllers.py` | بيسجّل الملف كـ asset نوعه `file` مع الحجم |
| `data_controllers.save_uploaded_file` (async) | `app/controllers/data_controllers.py` | بيكتب الملف على الـ disk قطعة قطعة (`FILE_DEFAULT_CHUNK_SIZE`)، وبيرجع `False` وبيعمل log إذا فشل |
| `data_controllers.build_file_id` | `app/controllers/data_controllers.py` | `"<random_key>_<clean_name>"` (الصيغة الوحيدة لاسم الملف المخزّن) |
| `data_controllers.get_clean_file_name` | `app/controllers/data_controllers.py` | بيشيل أي حرف مش `\w` أو `.` |
| `ProcessOptions` (dataclass) | `app/controllers/process_controllers.py` | `file_id`، و `chunk_size`، و `overlap_size`، و `do_reset`، بدون الـ HTTP schema |
| `ProcessResult` (dataclass) | `app/controllers/process_controllers.py` | نتيجة الـ process بدون HTTP: `is_success`، و `signal`، و `inserted_chunks` |
| `process_controllers.__init__` | `app/controllers/process_controllers.py` | `settings` و `project_controller` بيجوا من برا (اختياريين)، وبيحفظ `project_id` و `project_path` |
| `process_controllers.process_project_file` (async) | `app/controllers/process_controllers.py` | الـ use case كامل: project، و load، و split، وفحص الفاضي، و reset، و insert |
| `process_controllers.build_chunk_records` | `app/controllers/process_controllers.py` | بيحوّل chunks الـ splitter لـ `DataChunk` مرقّمة من 1 |
| `process_controllers.get_file_extention` | `app/controllers/process_controllers.py` | امتداد الـ `file_id` |
| `process_controllers.is_safe_file_id` | `app/controllers/process_controllers.py` | بيتأكد إنه `file_id` اسم ملف عادي جوا فولدر الـ project (بدون `/` أو `\` أو `..` أو symlink طالع لبرا) |
| `process_controllers.get_file_lodder` | `app/controllers/process_controllers.py` | `None` إذا الـ `file_id` مش آمن أو النوع مش مدعوم، وإلا `TextLoader` لـ `.txt` و `PyMuPDFLoader` لـ `.pdf` |
| `process_controllers.get_file_content` | `app/controllers/process_controllers.py` | `loader.load()` أو `None` |
| `process_controllers.process_file_contents` | `app/controllers/process_controllers.py` | تقسيم لـ chunks بـ `RecursiveCharacterTextSplitter` |
| `project_controllers.get_project_path` | `app/controllers/project_controllers.py` | `file_dir/<project_id>`، وبيعمل الفولدر. `ValueError` إذا الـ path مش child مباشر لـ `file_dir` |

### 2.3 Models / Repositories
| Function | File | الوظيفة |
|---|---|---|
| `base_data_model.__init__` | `app/models/base_data_model.py` | بيحفظ `db_client` وبيربط `self.collection` بـ `collection_name` تبع الـ subclass |
| `base_data_model.create_instance` | `app/models/base_data_model.py` | async factory مشترك لكل الـ models: instance + `init_collection` |
| `base_data_model.init_collection` | `app/models/base_data_model.py` | بيعمل indexes الـ `schema_class` إذا الـ collection جديدة |
| `IndexedSchema` (Protocol) | `app/models/base_data_model.py` | شكل أي schema عنده `get_index()` |
| `project_model` (`collection_name="projects"`، `schema_class=Project`) | `app/models/project_models.py` | بيورث الـ factory والـ indexes من الـ base |
| `project_model.create_project` | `app/models/project_models.py` | insert وبيرجع الـ project مع `id` |
| `project_model.get_project_or_create_one` | `app/models/project_models.py` | find بالـ `project_id`، أو create |
| `assets_model` (`collection_name="assets"`، `schema_class=Asset`) | `app/models/assets_model.py` | بيورث الـ factory والـ indexes من الـ base |
| `assets_model.create_project` | `app/models/assets_model.py` | **insert لـ asset** (الاسم غلط) |
| `ChunkModel` (`collection_name="chunks"`، `schema_class=DataChunk`) | `app/models/chunk_model.py` | بيورث الـ factory والـ indexes من الـ base |
| `ChunkModel.insert_many_chunks` | `app/models/chunk_model.py` | `bulk_write` على batches كل وحدة 100، وبيرجع العدد |
| `ChunkModel.delete_chunks_by_project_id` | `app/models/chunk_model.py` | حذف chunks الـ project، وبيرجع العدد |

**DB schemas و enums:**

| Class | File | الوظيفة |
|---|---|---|
| `Project` + `validate_project_id` + `get_index` | `app/models/db_schemes/project.py` | `project_id` لازم يكون alphanumeric، و unique index |
| `Asset` + `get_index` | `app/models/db_schemes/assite.py` | asset + unique على (project, name)، و `asset_pushed_at` = now UTC |
| `DataChunk` + `get_index` | `app/models/db_schemes/data_chunk.py` | chunk (`text`، `metadata`، `order`، `project_id`) |
| `data_base_enums` | `app/models/enums/data_base_enums.py` | `projects`، `chunks`، `assets` |
| `AssetTypeEnum` | `app/models/enums/AssetTypeEnum.py` | `FILE = "file"` |
| `procces_enums` | `app/models/enums/procces_enums.py` | `.txt`، `.pdf` |
| `responses_signal` | `app/models/enums/responses_enums.py` | قيم الـ `signal` |

### 2.4 External Stores / Clients
ما في stores. الـ Mongo client بـ `app_factory.py`، والـ LangChain loaders بتنستعمل مباشرة من `process_controllers`.

### 2.5 Helpers / Config
| Function | File | الوظيفة |
|---|---|---|
| `Settings` | `app/helpers/config.py` | `APP_*`، `FILE_*`، `MONGODB_*` من `.env` (`MONGODB_TIMEOUT_MS` اختياري، default 30000) |
| `get_settings` | `app/helpers/config.py` | `Settings` واحد cached (`@lru_cache`) لكل الـ process |
| _(constants)_ | `app/helpers/constants.py` | القيم الثابتة المشتركة: الـ API prefixes، وحدود الـ upload، وتوقيع الـ PDF، و defaults الـ chunking، والـ batch size |

---

## 3. الربط بين الـ functions (Call Graph)

### Flow: `GET /api/v1/`
```mermaid
sequenceDiagram
    participant Client
    participant Route as base_routers.py::welcome
    participant Cfg as config.py::get_settings
    Client->>Route: GET /api/v1/
    Route->>Cfg: Depends(get_settings)
    Route-->>Client: 200 {app_name, app_version}
```

### Flow: `POST /api/v1/data/upload/{project_id}`
```mermaid
sequenceDiagram
    participant Client
    participant Route as data_routers.py::upload_file
    participant DC as data_controllers
    participant PM as project_model
    participant PJ as project_controllers
    participant AM as assets_model
    Note over Client,Route: middleware reject_oversized_upload → 400 file_size_exceeded إذا Content-Length كبير
    Client->>Route: multipart file
    Note over Route: Depends(validate_project_id) → 422 إذا مش alphanumeric
    Route->>DC: upload_project_file(db_client, project_id, file)
    DC->>PM: create_instance → get_project_or_create_one
    DC->>DC: validate_upload_file → has_supported_extension, has_pdf_signature
    alt invalid
        DC-->>Route: UploadResult(False, file_type_not_supported | file_size_exceeded)
        Route-->>Client: 400 {signal}
    end
    DC->>DC: generate_unique_filepath → generate_random_string, get_clean_file_name, build_file_id
    DC->>PJ: get_project_path (makedirs)
    DC->>DC: save_uploaded_file (aiofiles)
    alt write error
        DC-->>Route: UploadResult(False, file_upload_failed)
        Route-->>Client: 400 {signal}
    end
    DC->>AM: create_file_asset → create_instance → create_project(Asset)
    DC-->>Route: UploadResult(True, ids)
    Route-->>Client: 200 {signal, file_id, asset_id, project_id}
```

### Flow: `POST /api/v1/data/process/{project_id}`
```mermaid
sequenceDiagram
    participant Client
    participant Route as data_routers.py::process_endpoint
    participant PC as process_controllers
    participant PM as project_model
    participant CM as ChunkModel
    Client->>Route: process_request {file_id, chunck_size, overlap_size, do_reset}
    Note over Route: Depends(validate_project_id) → 422، و schema limits → 422
    Route->>PC: process_controllers(project_id) (project folder)
    Route->>PC: process_project_file(db_client, ProcessOptions)
    PC->>PM: create_instance → get_project_or_create_one
    PC->>PC: get_file_content → get_file_lodder → is_safe_file_id, get_file_extention
    Note over PC: None (file_id مش آمن أو نوع مش مدعوم) → ProcessResult(False) → 400 processing failed
    PC->>PC: process_file_contents
    PC->>CM: create_instance
    Note over PC: chunks فاضية → ProcessResult(False) → 400 (قبل أي حذف)
    opt do_reset == RESET_CHUNKS_FLAG
        PC->>CM: delete_chunks_by_project_id
    end
    PC->>PC: build_chunk_records
    PC->>CM: insert_many_chunks
    PC-->>Route: ProcessResult(True, inserted_chunks)
    Route-->>Client: 200 {signal, inserted_chunks}
```

### جدول الاعتماديات
| Function | بتستدعي | بتنستدعى من |
|---|---|---|
| `create_app` | `get_settings` (بالـ startup)، الـ routers، `reject_oversized_upload` | `main.py` |
| `reject_oversized_upload` | `is_upload_too_large` → `get_settings` | كل HTTP request |
| `welcome` | `get_settings` | HTTP |
| `validate_project_id` | — | `upload_file`، `process_endpoint` (Depends) |
| `upload_file` | `data_controllers.upload_project_file` | HTTP |
| `process_endpoint` | `process_controllers.__init__`، `process_project_file` | HTTP |
| `base_controllers.__init__` | `get_settings` | كل الـ controllers |
| `upload_project_file` | `project_model.*`، `validate_upload_file`، `generate_unique_filepath`، `save_uploaded_file`، `create_file_asset` | `upload_file` |
| `create_file_asset` | `assets_model.create_instance`، `create_project` | `upload_project_file` |
| `validate_upload_file` | `has_supported_extension`، `has_pdf_signature` | `upload_project_file` |
| `generate_random_string` | — | `generate_unique_filepath` |
| `generate_unique_filepath` | `generate_random_string`، `get_clean_file_name`، `build_file_id`، `project_controllers.get_project_path` | `upload_project_file` |
| `process_controllers.__init__` | `project_controllers.get_project_path` | `process_endpoint` |
| `process_project_file` | `project_model.*`، `get_file_content`، `process_file_contents`، `ChunkModel.*`، `build_chunk_records` | `process_endpoint` |
| `get_file_content` | `get_file_lodder` → `is_safe_file_id`، `get_file_extention` | `process_project_file` |
| `get_project_path` | `os.makedirs` | `generate_unique_filepath`، `process_controllers.__init__` |
| `base_data_model.__init__` | — | كل الـ models |
| `base_data_model.create_instance` | `init_collection` → `schema_class.get_index` | controllers (`upload_project_file`، `create_file_asset`، `process_project_file`) |
| `get_project_or_create_one` | `create_project` | `upload_project_file`، `process_project_file` |
