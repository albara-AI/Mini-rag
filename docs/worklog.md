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

### 2026-12-04 — 4.10 تسجيل الملاحظات اللي برا النطاق
- **Item:** 4.10 تسجيل الملاحظات اللي برا النطاق بـ `docs/tech-debt-tracker.md` (🔴)
- **Files:** `docs/tech-debt-tracker.md` (TD-005 لـ TD-009)
- **Functions:** ما في
- **Why:** هدول أشياء بتغيّر السلوك أو بدها قرار، فما بتنعمل بـ refactor، بس لازم ما تنتسى
- **Tests:** `.venv/bin/pytest -q` → 134 passed
- **Security:** TD-005 (`langchain-community` sunset) بيأثر على الأمان على المدى البعيد
- **Notes:** الـ 5 entries:
  - TD-005: `langchain-community` sunset
  - TD-006: API § 6، ومعه ملاحظات لقيتها خلال الشغل (3 أشكال errors، و 500 للملف المفقود، والـ project بينعمل قبل الـ validation)
  - TD-007: `on_event`
  - TD-008: `exclude_none` مقابل `exclude_unset`
  - TD-009: side effect بـ `get_project_path`
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: الـ tech-debt tracker هو "قائمة الأشياء اللي شفناها وقررنا ما نصلّحها هلأ"، مع السبب والحل.
  - ليش هيك: بالـ refactor مهم ما نصلّح كل اشي بنشوفه، وإلا السلوك بيتغيّر بدون ما حدا يقرر. التسجيل بيخلي القرار إلك.
  - اقرأ: `docs/tech-debt-tracker.md` (من TD-001 لـ TD-009)
  - جرّب: —


### 2026-12-04 — 4.9 منطق الـ process انتقل للـ controller
- **Item:** 4.9 نقل منطق الـ process من الـ route لـ `process_controllers`
- **Files:** `app/controllers/process_controllers.py`، `app/routers/data_routers.py`، `tests/controllers/test_process_controllers_use_case.py` (جديد)، `docs/architecture.md` (الـ flow والطبقات انرسموا من جديد)
- **Functions:**
  - أُضيفت `ProcessOptions` و `ProcessResult` (dataclasses)، و `process_controllers.process_project_file`، و `process_controllers.build_chunk_records`.
  - `process_controllers.__init__` رجع يحفظ `self.project_id`، لأنه صار في حدا بيقرأه (`process_project_file`).
  - `process_endpoint` صار بيبني `ProcessOptions` وبيحوّل النتيجة بس.
- **Why:** الـ route كان 67 سطر، وبيحكي مع `project_model` و `ChunkModel` مباشرة
- **Tests:** `.venv/bin/pytest -q` → 134 passed. كل tests الـ 0.7 (بعد تعديلات B و S) مرقت بدون تعديل. والـ 5 الجداد: happy، و نوع مش مدعوم، و ملف فاضي مع reset، و `build_chunk_records` (ترتيب و edge). وأمر طول الـ functions بيطلع **0 function أطول من 30 سطر** بكل `app/`
- **Security:** ok. فحص `is_safe_file_id` لسا بنفس المكان (`get_file_lodder`)
- **Notes:**
  - `data_routers.py` ما عاد يعمل import لأي model.
  - فرق صغير بالترتيب: فولدر الـ project بينعمل (بـ `process_controllers(...)`) قبل ما ينعمل الـ project بالـ DB. قبل كان العكس، وهاد بيبيّن بس إذا الـ DB وقع (500 بالحالتين).
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: `ProcessOptions` بيفصل الـ controller عن الـ HTTP schema (`process_request`). الـ controller ما بيعرف إنه في field اسمه `chunck_size` بالـ API، هو بيشوف `chunk_size` بس.
  - ليش هيك: لما ييجي وقت TD-001 ونصلّح اسم الـ field بالـ API، بنغيّر سطر واحد بالـ route، والـ controller ما بينلمس.
  - اقرأ: `app/routers/data_routers.py::process_endpoint`، بعدين `app/controllers/process_controllers.py::process_project_file`
  - جرّب: `.venv/bin/pytest -q tests/controllers/test_process_controllers_use_case.py -v`


### 2026-12-04 — 4.8 منطق الـ upload انتقل للـ controller
- **Item:** 4.8 نقل منطق الـ upload (project و asset) من الـ route للـ controller
- **Files:** `app/controllers/data_controllers.py`، `app/routers/data_routers.py`، `tests/controllers/test_data_controllers_upload.py` (جديد)، `docs/architecture.md` (الـ flow انرسم من جديد)
- **Functions:** أُضيفت `UploadResult` (dataclass)، و `data_controllers.upload_project_file`، و `data_controllers.create_file_asset`. و `upload_file` صار 19 سطر: بيستدعي الـ controller وبيحوّل النتيجة لـ `JSONResponse`
- **Why:** الـ route كان بيحكي مع `project_model` و `assets_model` مباشرة، وهاد ضد route ← controller ← model (`docs/rules.md` § 2)
- **Tests:** `.venv/bin/pytest -q` → 129 passed. كل tests الـ 0.7 للـ upload مرقت بدون تعديل. والـ 5 الجداد: success، و validation فاشل، و save فاشل، و حجم الـ asset، و duplicate
- **Security:** ok
- **Notes:**
  - الترتيب ما تغيّر: الـ project لسا بينعمل **قبل** الـ validation، متل قبل (شوف ملاحظة S1).
  - imports الـ models اللي ضلت بـ `data_routers.py` تبع `process_endpoint`، وبتروح بـ 4.9.
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: الـ route صار "مترجم" بس: بياخد HTTP، وبيعطي الـ controller بيانات عادية، وبيرجّع النتيجة كـ HTTP. و `UploadResult` هو الجسر بينهم.
  - ليش هيك: الـ controller ما بيعرف شي عن `JSONResponse` أو status codes، فبتقدر تعيد استعماله (مثلاً upload من script)، وبتختبره بدون `TestClient`.
  - اقرأ: `app/routers/data_routers.py::upload_file`، بعدين `app/controllers/data_controllers.py::upload_project_file`
  - جرّب: `.venv/bin/pytest -q tests/controllers/test_data_controllers_upload.py -v`


### 2026-12-04 — 4.7 كتابة الملف صارت بالـ controller
- **Item:** 4.7 نقل كتابة الملف لـ `data_controllers.save_uploaded_file(file, file_path) -> bool` (async)
- **Files:** `app/controllers/data_controllers.py`، `app/routers/data_routers.py`، `tests/controllers/test_data_controllers.py`، `docs/architecture.md`
- **Functions:** أُضيفت `data_controllers.save_uploaded_file`. وتعدّلت `upload_file` (انشال الـ `try/aiofiles`، وانشال الـ `logger` و import الـ `logging` و `aiofiles` من الـ router)
- **Why:** الكتابة على الـ disk business logic، مش شغل HTTP (`docs/rules.md` § 2)
- **Tests:** `.venv/bin/pytest -q` → 124 passed. test الـ write error بـ 0.7 (`patch("aiofiles.open")` → 400 `file_upload_failed`) مرق بدون تعديل. والـ 3 الجداد: كتابة كاملة، وملف فاضي، وفولدر مش موجود بيرجع `False`
- **Security:** ok. رسالة الـ error بتنكتب بالـ log بس، ما بترجع للـ client
- **Notes:** `grep aiofiles app/routers/data_routers.py` فاضي
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: الـ controller بيرجع `bool` بسيط، والـ route بيقرر شو الـ HTTP response. فكل طبقة بتعرف شغلتها بس.
  - ليش هيك: هلأ بتقدر تختبر الكتابة على الـ disk بدون HTTP أبداً (test بيستدعي الـ method مباشرة)، وبتقدر تستعملها من أي مكان تاني (CLI أو background job).
  - اقرأ: `app/controllers/data_controllers.py::save_uploaded_file`، بعدين `app/routers/data_routers.py::upload_file`
  - جرّب: `.venv/bin/pytest -q -k save_uploaded_file -v`


### 2026-12-04 — 4.6 dependency injection بالـ controllers
- **Item:** 4.6 Dependency injection بالـ controllers
- **Files:** `app/controllers/{base,data,process}_controllers.py`، `app/routers/data_routers.py`، `tests/controllers/test_controller_injection.py` (جديد)، `docs/architecture.md`
- **Functions:** تعدّلت `base_controllers.__init__` (`settings=None`)، و `data_controllers.__init__` (`settings=None`، `project_controller=None`)، و `process_controllers.__init__` (نفس الشي)، و `generate_unique_filepath` (بتستعمل `self.project_controller`). وبـ `upload_file` صار `data_controllers` بينبنى مرة وحدة، وبياخد الـ settings تبع الـ request
- **Why:** `docs/rules.md` § 2: الـ dependencies بتيجي من برا. قبل كان `project_controllers()` بينبنى جوا الـ methods، و `data_controllers()` مرتين بنفس الـ request
- **Tests:** `.venv/bin/pytest -q` → 121 passed. كل القديمة بدون تعديل. والـ 4 الجداد: settings injected، وحد حجم من الـ settings الـ injected، و `FakeProjectController` لـ data و process
- **Security:** ok
- **Notes:** الـ defaults بتحافظ على السلوك القديم، فأي كود بيستدعي `data_controllers()` بدون arguments لسا شغّال متل قبل
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: بدل ما الـ class "يجيب" الـ dependency لحاله (`project_controllers()` جوا الـ method)، بنعطيه ياها من برا (`project_controller=...`).
  - ليش هيك: هيك بالـ test بنقدر نعطيه نسخة مزيّفة (`FakeProjectController`)، ونتأكد إنه انستدعى صح، بدون ما نلمس الـ disk الحقيقي. والـ default بيخلي الاستعمال العادي سهل متل قبل.
  - اقرأ: `app/controllers/data_controllers.py::__init__`، بعدين `tests/controllers/test_controller_injection.py`
  - جرّب: `.venv/bin/pytest -q tests/controllers/test_controller_injection.py -v`


### 2026-12-04 — 4.5 build_file_id
- **Item:** 4.5 شيل تكرار `random_key + "_" + cleaned_file_name`
- **Files:** `app/controllers/data_controllers.py`، `tests/controllers/test_data_controllers.py`، `docs/architecture.md`
- **Functions:** أُضيفت `data_controllers.build_file_id`، وتعدّلت `generate_unique_filepath` (صارت أقصر، والـ path بينبني من `file_id`)
- **Why:** نفس الـ concatenation كان مكتوب 3 مرات بنفس الـ function
- **Tests:** `.venv/bin/pytest -q` → 117 passed. الـ tests القديمة (الشكل والـ collision) مرقت بدون تعديل. والـ 2 الجداد لـ `build_file_id`: happy و edge
- **Security:** ok
- **Notes:** —
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: أي "صيغة" (format) متكررة بتصير function، فلو بدك تغيّرها (مثلاً `-` بدل `_`) بتغيّرها بمكان واحد.
  - ليش هيك: قبل، لو تغيّرت الصيغة بمكان ونسيت التاني، كان الـ path المفحوص يختلف عن الاسم اللي بيرجع، وهيك بيصير bug صعب تلاقيه.
  - اقرأ: `app/controllers/data_controllers.py::generate_unique_filepath`
  - جرّب: `.venv/bin/pytest -q -k "unique_filepath or build_file_id" -v`


### 2026-12-04 — 4.4 توحيد create_instance و init_collection
- **Item:** 4.4 توحيد `create_instance` و `init_collection` بـ `base_data_model`
- **Files:** `app/models/base_data_model.py`، `app/models/{project_models,assets_model,chunk_model}.py`، `tests/models/test_base_data_model.py` (جديد)، `docs/architecture.md`
- **Functions:** انتقلت لـ `base_data_model`: الـ `__init__` (ربط الـ collection)، و `create_instance`، و `init_collection`. وأُضيف `IndexedSchema` (Protocol). وانحذفوا من الـ 3 models (`__init__` و `create_instance` و `init_collection`)، وكل model صار يعرّف `collection_name` و `schema_class` بس
- **Why:** 3 نسخ متطابقة من نفس الـ ~30 سطر، والفرق بس اسم الـ collection والـ schema
- **Tests:** `.venv/bin/pytest -q` → 115 passed. tests الـ indexes بـ 0.6 مرقت بدون تعديل. الـ 3 tests الجداد: الـ factory بيرجع الـ subclass الصح، و collection موجودة ما بتنعملها indexes، والـ models الحقيقية لسا مربوطة بأسمائها
- **Security:** ok
- **Notes:** شلت سطر `self.collection = self.db_client[...]` المكرر جوا `init_collection`، لأنه نفس الـ collection اللي انربطت بالـ `__init__`. وصار في early return بدل nesting
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: "Template method": الـ base class فيه الخطوات المشتركة، والـ subclass بيعبّي بس الفراغات (`collection_name` و `schema_class`).
  - ليش هيك: هلأ لو بدك تضيف collection رابع (مثلاً embeddings)، بتكتب 3 أسطر بدل 30. والـ `TypeVar` بيخلي `ChunkModel.create_instance(...)` يرجع `ChunkModel` مش `base_data_model`، فالـ editor بيعرف الـ methods.
  - اقرأ: `app/models/base_data_model.py`، بعدين `app/models/chunk_model.py` (شوف قديش صار قصير)
  - جرّب: `.venv/bin/pytest -q tests/models -v`


### 2026-12-04 — 4.3 cache للـ settings
- **Item:** 4.3 `@lru_cache` على `get_settings`
- **Files:** `app/helpers/config.py`، `tests/conftest.py` (الـ `cache_clear()` مطلوب بالـ item)، `tests/helpers/test_config.py` (جديد)، `docs/architecture.md`
- **Functions:** تعدّلت `get_settings` (صار عليها `@lru_cache`، والـ docstring اتحدّث)، وتعدّل الـ fixture `test_env` (بيمسح الـ cache قبل وبعد كل test)
- **Why:** كل controller وكل request (والـ middleware كمان) كان يبني `Settings()` جديد ويقرأ `.env` من الـ disk
- **Tests:** `.venv/bin/pytest -q` → 112 passed. الـ 3 tests الجداد: نفس الـ object، و reload بعد `cache_clear`، و `ValidationError` لقيمة غلط
- **Security:** ok
- **Notes:** تعديل الـ `.env` وقت التشغيل ما عاد يوصل للـ app إلا بعد restart. وهاد السلوك المتوقع لـ config
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: `@lru_cache` بيحفظ نتيجة الـ function أول مرة، وبيرجعها لكل استدعاء بعدها. فصار `get_settings()` singleton فعلياً.
  - ليش هيك: هاد النمط الرسمي اللي بتنصح فيه FastAPI للـ settings. والـ tests لازم تعمل `cache_clear()`، وإلا أول test بيثبّت القيم لكل الـ tests اللي بعده.
  - اقرأ: `app/helpers/config.py::get_settings`، بعدين `tests/conftest.py::test_env`
  - جرّب: `.venv/bin/pytest -q tests/helpers -v`


### 2026-12-04 — 4.2 type hints بكل مكان، وبدون type: ignore
- **Item:** 4.2 Type hints + شيل الـ `# type: ignore`
- **Files:** `app/app_factory.py`، `app/helpers/config.py`، `app/controllers/*.py`، `app/models/*.py`، `app/models/db_schemes/*.py`، `app/routers/{base,data}_routers.py`، `docs/architecture.md`
- **Functions:** return types لـ 38 function. وأُضيف class `MiniRagApp(FastAPI)` فيه `mongo_conn: AsyncIOMotorClient` و `db_client: AsyncIOMotorDatabase`، و `create_app` بيرجعه
- **Why:** `docs/rules.md` § 2 (type hints على كل signature). وكان في 8 `# type: ignore` مخبّيين أسئلة حقيقية عن الـ types
- **Tests:** `.venv/bin/pytest -q` → 109 passed بدون تعديل. `ruff --select ANN --ignore ANN401` → All checks passed، و Grep على `type: ignore` بـ `app/` فاضي
- **Security:** ok
- **Notes:**
  - **انحراف بسيط عن الـ SPECS:** الـ item كان بيقترح نقل الـ client لـ `app.state`، بس test الـ S12 (`client.app.mongo_conn`) بيقرأ الـ attribute مباشرة، وممنوع نعدّل tests بـ Unit 4. فبدل `app.state` عملت subclass فيه typed attributes. هيك الـ `type: ignore` راح، والـ tests ما انلمست.
  - `project.id` صار `cast(ObjectId, project.id)`. الـ id دايماً موجود بعد `get_project_or_create_one`، و `cast` ما بيغيّر اشي وقت التشغيل.
  - `file.size` صار `cast(int, ...)` مع comment. Starlette دايماً بيعبّيه بالـ multipart، والسلوك متل قبل.
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: `# type: ignore` بيسكّت الـ type checker، و `cast` بيحكيله "أنا متأكد من النوع هون وهاد السبب". والأحسن تصمم الكود بحيث ما تحتاج الاتنين (subclass بـ attributes معلنة).
  - ليش هيك: الـ return type متل `tuple[bool, str]` على `validate_upload_file` كان رح يمسك bug الـ S1 (`"False types"`) من أول يوم.
  - اقرأ: `app/app_factory.py::MiniRagApp`، بعدين `app/controllers/data_controllers.py::validate_upload_file`
  - جرّب: `.venv/bin/ruff check app --select ANN`


### 2026-12-04 — 4.1 magic values → constants.py
- **Item:** 4.1 Magic values → `app/helpers/constants.py`
- **Files:** `app/helpers/constants.py` (جديد)، `app/app_factory.py`، `app/routers/{base,data}_routers.py`، `app/routers/schemes/data_schemes.py`، `app/controllers/{base,data,process}_controllers.py`، `app/models/chunk_model.py`، `app/models/db_schemes/{project,assite,data_chunk}.py`، `docs/architecture.md`
- **Functions:** ما في تعديل على الـ logic، بس الـ literals صارت أسماء
- **Why:** نفس الرقم كان مكتوب بأكتر من مكان: `100` و `20` بالـ schema والـ controller، و `"/api/v1"` بـ 3 أماكن، و `1024*1024` مرتين. لو تغيّر بمكان ونسيناه بالتاني، بيصير bug صامت
- **Tests:** `.venv/bin/pytest -q` → 109 passed بدون تعديل. `ruff check app main.py` → All checks passed. Grep على الـ literals برا `constants.py` ما بيلاقي ولا وحدة (إلا ذكر `%PDF-` جوا docstring)
- **Security:** ok
- **Notes:**
  - نقلت كمان الـ constants اللي انعملت بالـ Security items (`PDF_*`، و `UPLOAD_PATH_PREFIX`، و `MULTIPART_OVERHEAD_BYTES`، و `MAX_FILE_ID_LENGTH`) لنفس الملف.
  - اتجاه الـ index صار `pymongo.ASCENDING` (قيمته 1)، فالـ indexes بالـ DB نفسها.
  - `SUPPORTED_EXTENSIONS` ضل بـ `data_controllers.py`، لأنه محسوب من `procces_enums` مش literal.
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: الـ constant اسم بيشرح معنى الرقم. `RESET_CHUNKS_FLAG` بيحكيلك شو يعني `1` بـ `do_reset == 1`.
  - ليش هيك: الفرق بين `constants.py` و `config.Settings`: الـ constants ثابتة بالكود (متل توقيع الـ PDF)، والـ settings بتتغيّر حسب البيئة من `.env` (متل `FILE_MAX_SIZE`).
  - اقرأ: `app/helpers/constants.py`
  - جرّب: غيّر `DEFAULT_CHUNK_SIZE` لـ 200، وشوف كيف الـ schema والـ controller الاتنين بيتغيّروا


### 2026-12-04 — 3.7 .env.example كامل
- **Item:** 3.7 `.env.example` فيه كل مفاتيح `Settings` بدون قيم
- **Files:** `.env.example`
- **Functions:** ما في
- **Why:** كان فيه `APP_NAME` و `APP_VERSION` بس، فأي حدا بيعمل clone ما بيعرف شو لازم يعبّي، والـ app بيوقع بـ `ValidationError`
- **Tests:** `.venv/bin/pytest -q` → 109 passed. script قارن مفاتيح الملف مع `Settings.model_fields`: ما في ناقص ولا زيادة، وولا سطر فيه قيمة
- **Security:** ok. ما في قيم حقيقية، و `.env` ما انلمس
- **Notes:** ضفت comments بتشرح الصيغة. مثلاً `FILE_ALLOWED_TYPES` لازم يكون JSON list، وهاد مش واضح أبداً من اسمه
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: `.env.example` هو "دليل الإعداد". بيحكي شو المفاتيح المطلوبة وشو صيغتها، بدون أسرار.
  - ليش هيك: pydantic-settings بيقرأ `list[str]` من الـ env كـ JSON. فلو كتبت `text/plain,application/pdf` بدون أقواس، رح يوقع، ورسالة الـ error مش واضحة.
  - اقرأ: `.env.example`، بعدين `app/helpers/config.py::Settings`
  - جرّب: `cp .env.example /tmp/e && grep -c "=" /tmp/e`


### 2026-12-04 — 3.6 comments بتشرح "ليش"
- **Item:** 3.6 Inline comments بتشرح **ليش**
- **Files:** `app/controllers/data_controllers.py`، `app/models/{project_models,assets_model,chunk_model}.py`، `app/routers/data_routers.py`
- **Functions:** ما في تعديل على الـ logic
- **Why:** الأماكن الخمسة كانت بتعمل اشي مش واضح السبب من الكود لحاله
- **Tests:** `.venv/bin/pytest -q` → 109 passed بدون تعديل
- **Security:** ok
- **Notes:** comment الـ `utf-8` انعمل بـ 1.7. الأماكن هي:
  - الـ `while os.path.exists`
  - `exclude_none` (project و asset)
  - `exclude_unset` (chunk)
  - الـ batching
  - `do_reset == 1`
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: `exclude_none` و `exclude_unset` الاتنين بيشيلوا `_id` الفاضي، بس بطريقة مختلفة. الأول بيشيل أي field قيمته `None`، والتاني بيشيل أي field ما انحطله قيمة.
  - ليش هيك: لو بعتنا `_id: None` لـ Mongo، رح يخزّن `null` كـ id بدل ما يولّد واحد، وتاني insert بيوقع بـ duplicate key.
  - اقرأ: `app/models/chunk_model.py::insert_many_chunks`
  - جرّب: `grep -rn "# " app --include=*.py`


### 2026-12-04 — 3.5 docstrings للـ schemas والـ enums
- **Item:** 3.5 `app/models/db_schemes/` و `app/models/enums/`
- **Files:** `app/models/db_schemes/{project,assite,data_chunk}.py`، `app/models/enums/{AssetTypeEnum,data_base_enums,procces_enums,responses_enums}.py`
- **Functions:** docstrings لـ 7 classes، و `Project.validate_project_id`، و 3 `get_index`، ومعهم 7 module docstrings
- **Why:** `docs/rules.md` § 4
- **Tests:** `.venv/bin/pytest -q` → 109 passed. `ruff --select D100,D101,D102,D103,D106,D107` على **كل** `app/` و `main.py` → All checks passed، وكل docstring فيه `Purpose:`
- **Security:** ok
- **Notes:** docstring الـ `get_index` بيحذّر إنه أسماء الـ indexes لازم تضل ثابتة. وهيك ما ضل ولا function أو class بالمشروع بدون docstring
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: حتى الـ enums والـ schemas الصغيرة إلها docstring، لأنها بتحكي **ليش** موجودة (مثلاً `data_base_enums` هو المكان الوحيد لأسماء الـ collections).
  - ليش هيك: الـ schema هي العقد مع الـ DB. لما تعرف إنه `Project.id` هو `_id` تبع Mongo و `project_id` هو الـ id العام، ما بتخلط بينهم.
  - اقرأ: `app/models/db_schemes/project.py`
  - جرّب: `.venv/bin/ruff check app --select D1`


### 2026-12-04 — 3.4 docstrings للـ models
- **Item:** 3.4 `app/models/*.py` (الـ models والـ base)
- **Files:** `app/models/base_data_model.py`، `app/models/project_models.py`، `app/models/assets_model.py`، `app/models/chunk_model.py`
- **Functions:** docstrings لـ 4 classes و 15 method، ومعهم 4 module docstrings
- **Why:** `docs/rules.md` § 4
- **Tests:** `.venv/bin/pytest -q` → 109 passed. `ruff --select D1xx` على الـ 4 ملفات → All checks passed، وكل docstring فيه `Purpose:`
- **Security:** ok
- **Notes:** docstring الـ `assets_model.create_project` بيوضح إنه الاسم غلط (بيعمل asset) وبيأشّر على TD-001، لأنه الـ rename مأجّل
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: لما ما بتقدر تصلّح اسم غلط هلأ (هون الـ rename مأجّل)، الـ docstring بيحمي القارئ من الغلط.
  - ليش هيك: `create_instance` و `init_collection` مكررين بـ 3 models بنفس الـ docstring. هاد بحد ذاته علامة إنه لازم يتوحّدوا، وهاد item 4.4.
  - اقرأ: `app/models/project_models.py::get_project_or_create_one`
  - جرّب: `.venv/bin/pytest -q tests/models -v`


### 2026-12-04 — 3.3 docstrings للـ controllers
- **Item:** 3.3 `app/controllers/`
- **Files:** `app/controllers/{base,data,process,project}_controllers.py`
- **Functions:** docstrings لـ 4 classes و 12 function (كل الـ methods ما عدا اللي كان إلها من قبل: `is_safe_file_id`، و `has_supported_extension`، و `has_pdf_signature`)، ومعهم 4 module docstrings
- **Why:** `docs/rules.md` § 4
- **Tests:** `.venv/bin/pytest -q` → 109 passed. `ruff --select D1xx` على `app/controllers` → All checks passed، وكل docstring فيه `Purpose:`
- **Security:** ok
- **Notes:** الـ docstrings بتوثّق الـ exceptions الحقيقية: `get_file_lodder` بيرمي `ValueError` إذا الـ PDF مش موجود، و `get_file_content` بيرمي إذا الـ `.txt` مش موجود. هدول مصدر الـ 500 اللي لسا موجودة بـ `/process` للملفات المفقودة
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: قسم `Raises` بالـ docstring بيحكيلك وين ممكن تطلع 500، فبتعرف وين لازم تمسك الـ exception.
  - ليش هيك: لما تكتب "Raises" بصراحة، بتنتبه لحالات ما فكرت فيها. متلاً: ليش ملف مش موجود بيرجع 500 بدل 404؟ هاد بيروح ملاحظة لـ API § 6.
  - اقرأ: `app/controllers/process_controllers.py` (كل الـ docstrings بالترتيب)
  - جرّب: `.venv/bin/python -c "from app.controllers.process_controllers import process_controllers as p; help(p.get_file_lodder)"`


### 2026-12-04 — 3.2 docstrings للـ routers والـ schemas
- **Item:** 3.2 `app/routers/` و `app/routers/schemes/`
- **Files:** `app/routers/base_routers.py`، `app/routers/data_routers.py`، `app/routers/schemes/data_schemes.py`
- **Functions:** docstrings لـ `welcome`، و `upload_file`، و `process_endpoint`، و class `process_request`، ومعهم module docstrings. و `validate_project_id` و `validate_overlap_smaller_than_chunk` كان إلهم docstrings من قبل
- **Why:** `docs/rules.md` § 4
- **Tests:** `.venv/bin/pytest -q` → 109 passed. `ruff --select D1xx` على `app/routers` → All checks passed، وكل docstring فيه `Purpose:`
- **Security:** ok
- **Notes:** FastAPI بيعرض docstring الـ route كـ description بـ `/docs` (OpenAPI). فصار الـ Swagger يشرح كل endpoint والـ responses تبعه
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: docstring الـ route بيكتب الـ status codes والـ bodies الممكنة، فاللي بيستعمل الـ API بيعرف شو يتوقع.
  - ليش هيك: هيك الـ docs والكود بمكان واحد. لما يتغيّر الـ response، بتتغيّر الـ docstring بنفس الـ commit (`docs/rules.md` § 4).
  - اقرأ: `app/routers/data_routers.py::upload_file`
  - جرّب: `uvicorn main:app --reload` وافتح `http://localhost:8000/docs`


### 2026-12-04 — 3.1 docstrings للـ entry والـ config
- **Item:** 3.1 `main.py` و `app/app_factory.py` و `app/helpers/config.py`
- **Files:** `main.py`، `app/app_factory.py`، `app/helpers/config.py`
- **Functions:** docstrings لـ `create_app`، و `startup_db_client`، و `shutdown_db_client`، و `Settings`، و `get_settings`، ومعهم module docstring لكل ملف
- **Why:** `docs/rules.md` § 4: كل function و class لازم يكون إلها docstring بالشكل `Purpose / Args / Returns / Raises`
- **Tests:** `.venv/bin/pytest -q` → 109 passed. `ruff --select D100,D101,D102,D103,D106,D107` → All checks passed، وكل docstring فيه `Purpose:`
- **Security:** ok
- **Notes:** تنظيف بسيط للمسافات الفاضية بـ `config.py`. ما في تغيير بالـ logic
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: الـ docstring بيشرح الـ "عقد" تبع الـ function: شو بتعمل، وشو بتاخد، وشو بترجع، وشو ممكن ترمي.
  - ليش هيك: لما تقرأ `get_settings` بتعرف فوراً إنها بتقرأ `.env` بكل استدعاء، وإنها بترمي `ValidationError` إذا في مفتاح ناقص، بدون ما تفتح pydantic.
  - اقرأ: `app/helpers/config.py`
  - جرّب: `.venv/bin/python -c "import app.helpers.config as c; help(c.get_settings)"`


### 2026-12-04 — 1.9 requirements.txt بالـ dependencies المباشرة بس
- **Item:** 1.9 `requirements.txt` بالـ dependencies المباشرة بس
- **Files:** `requirements.txt` (من 61 سطر لـ 11)، `requirements-dev.txt` (ضفت `httpx`)، `docs/tech-debt-tracker.md` (TD-004)، `docs/architecture.md`
- **Functions:** ما في
- **Why:** الملف كان `pip freeze` كامل، وفيه `matplotlib` و `pandas` و `langgraph` وغيرهم. ولا وحدة منهم بتنعمل import، وكانوا جايبين 42 ثغرة بـ `pillow`
- **Tests:**
  - شلت 16 package صاروا orphans من `.venv` (`matplotlib`، `pandas`، `pillow`، `langchain`، `langgraph*`...)، وبعدها `pip install -r requirements.txt -r requirements-dev.txt` مرق.
  - `.venv/bin/python -m pip check` → No broken requirements found.
  - `.venv/bin/pytest -q` → 109 passed.
- **Security:** `pip-audit` بيطلع هلأ `dnspython` بس (2 ثغرات، TD-004). الـ 42 تبع `pillow` راحوا
- **Notes:**
  - `httpx` انتقل لـ `requirements-dev.txt`، لأنه الـ app ما بيستعمله، بس الـ `TestClient` بيحتاجه.
  - `langchain-text-splitters` صار مكتوب صراحة، لأنه الكود بيستورده مباشرة. قبل كان جاي بالصدفة كـ transitive dependency.
  - `mini-rag-env` تبعك ما انلمس، لسا فيه الـ packages القديمة.
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: `requirements.txt` لازم يحكي "شو الكود تبعي محتاج"، مش "شو منصّب على جهازي". فيه الـ packages اللي بتعملها import بس، وpip بيجيب الباقي لحاله.
  - ليش هيك: `pip freeze` بيجمّد كل اشي، حتى أدوات جرّبتها مرة ونسيتها. والنتيجة install أبطأ، وثغرات أكتر، وما حدا بيعرف مين محتاج مين.
  - اقرأ: `requirements.txt`، بعدين `requirements-dev.txt`
  - جرّب: `python3 -m venv /tmp/t && /tmp/t/bin/pip install -r requirements.txt` وشوف قديش صار أسرع


### 2026-12-04 — 1.8 نقل ملاحظة ObjectId للـ learnings
- **Item:** 1.8 الـ string literal المعلّق بنص `data_routers.py`
- **Files:** `app/routers/data_routers.py`، `docs/learnings.md`
- **Functions:** ما في
- **Why:** string بنص الملف (مش أول سطر) ما بيصير docstring ولا comment. هو expression ميتة بتنحسب وقت الـ import وبتنرمى
- **Tests:** `.venv/bin/pytest -q` → 109 passed بدون تعديل
- **Security:** ok
- **Notes:** المحتوى ما راح، صار entry بـ `docs/learnings.md` مع اقتراح نضيفه لـ `rules.md` § 6
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: بايثون بيعتبر الـ string docstring بس إذا كان أول statement بالـ module أو الـ function أو الـ class. غير هيك هو قيمة ما إلها استعمال.
  - ليش هيك: الملاحظة التعليمية مفيدة، بس مكانها الـ docs. هيك بتلاقيها بمكان واحد بدل ما تدوّر عليها بالكود.
  - اقرأ: `docs/learnings.md`
  - جرّب: —


### 2026-12-04 — 1.7 comments ما إلها قيمة
- **Item:** 1.7 Comments ما إلها قيمة أو بتعيد الكود
- **Files:** `app/routers/data_routers.py`، `app/controllers/data_controllers.py`، `app/controllers/process_controllers.py`، `app/models/project_models.py`، `app/models/assets_model.py`، `app/models/chunk_model.py`
- **Functions:** ما في تعديل على الـ logic
- **Why:** comments بتعيد شو بيعمل الكود (`#create new project`)، أو مكررة (`# store the assets...` مرتين)، أو ملاحظات شخصية (`## same project.dict()`، `# خلّي السطر الأول...`)، أو فيها أغلاط إملائية
- **Tests:** `.venv/bin/pytest -q` → 109 passed بدون تعديل
- **Security:** ok
- **Notes:**
  - comment الـ `utf-8` ضل، بس صار بالإنجليزي الصح وفوق السطر: `# utf-8 is required so Arabic and mixed Arabic/English text files decode correctly.`
  - comment الـ regex بـ `get_clean_file_name` ضل، لأنه بيشرح regex مش واضح.
  - الـ comments تبع `get_all_projects` راحت مع الـ function بـ 1.6.
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: الـ comment لازم يجاوب "ليش"، مش "شو". الـ "شو" مكتوبة بالكود نفسه.
  - ليش هيك: الـ comment اللي بيعيد الكود بيصير كذب أول ما يتغيّر الكود ويضل هو. وملاحظاتك الشخصية للتعلّم مكانها `docs/learnings.md` أو الـ worklog، مش الكود.
  - اقرأ: `app/controllers/process_controllers.py::get_file_lodder` (مثال على comment "ليش")
  - جرّب: `grep -rn "#" app --include=*.py`


### 2026-12-04 — 1.6 حذف functions ما حدا بيستدعيها
- **Item:** 1.6 ⚠️ Functions ما حدا بيستدعيها
- **Files:** `app/models/project_models.py`، `app/models/chunk_model.py`، `app/models/assets_model.py`، `docs/architecture.md`
- **Functions:** انحذفت `project_model.get_all_projects`، و `ChunkModel.create_chunk`، و `ChunkModel.get_chunk`، و `assets_model.get_all_project_assets`. وكمان import الـ `ObjectId` بـ `assets_model.py` اللي صار مش مستعمل
- **Why:** ولا مكان بالكود بيستدعيهم (`docs/rules.md` § 3)
- **Tests:** `.venv/bin/pytest -q` → 109 passed بدون تعديل. Grep على الأسماء الأربعة بـ `app/` فاضي
- **Security:** ok. `get_all_project_assets` كان فيه `to_list(length=None)` بدون حد، وراح معه
- **Notes:** ⚠️ إذا احتجتهم بحلقة جاية من الكورس، رجّعهم من الـ git: `git show e2fc1f6:app/models/project_models.py`. والأحسن ترجعهم مع tests
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: كود "يمكن نحتاجه بعدين" هو حشو. الـ git بيحفظه، فبتقدر ترجعه بأي وقت.
  - ليش هيك: كل function موجودة لازم تنصان وتنفحص. والـ function اللي ما بتنستعمل بتخرب بصمت، متل `create_chunk` اللي كان فيه bug (`chunk._id`) بالنسخة الأصلية تبع الكورس.
  - اقرأ: `git show HEAD --stat`
  - جرّب: `git log -p -S get_all_projects -- app/models/project_models.py`


### 2026-12-04 — 1.5 حذف __init__ الفاضي
- **Item:** 1.5 `project_controllers.__init__` (wrapper فاضي)
- **Files:** `app/controllers/project_controllers.py`، `docs/architecture.md`
- **Functions:** انحذفت `project_controllers.__init__`
- **Why:** كانت بتستدعي `super().__init__()` بس، وبايثون بيعمل هاد لحاله إذا ما في `__init__`
- **Tests:** `.venv/bin/pytest -q` → 109 passed بدون تعديل
- **Security:** ok
- **Notes:** —
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: إذا الـ subclass ما عرّف `__init__`، بايثون بيستعمل تبع الـ parent تلقائياً.
  - ليش هيك: `__init__` اللي بيستدعي `super()` بس هو wrapper ما بيضيف ولا اشي (`docs/rules.md` § 3).
  - اقرأ: `app/controllers/project_controllers.py`
  - جرّب: `.venv/bin/python -c "from app.controllers.project_controllers import project_controllers; print(project_controllers.__init__)"`، ورح يطلع `base_controllers.__init__`


### 2026-12-04 — 1.4 attributes ما حدا بيقرأها
- **Item:** 1.4 Attributes ما حدا بيقرأها
- **Files:** `app/controllers/process_controllers.py`، `app/models/base_data_model.py`، `docs/architecture.md`
- **Functions:** تعدّلت `process_controllers.__init__` (انشال `self.project_id`) و `base_data_model.__init__` (انشال `self.app_settings` و import الـ `get_settings`)
- **Why:** ولا مكان بيقرأ هدول الـ attributes
- **Tests:** `.venv/bin/pytest -q` → 109 passed بدون تعديل
- **Security:** ok
- **Notes:** طبقة الـ models ما عادت تعتمد على الـ config أبداً (انشال السهم `models → config` من الرسمة). وهيك إنشاء model ما عاد يقرأ `.env` بكل request
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: attribute بينعمل بالـ constructor وما حدا بيستعمله بيكلّف (هون كان يقرأ `.env` مع كل model)، وبيوحي بـ dependency مش موجودة.
  - ليش هيك: الـ repository (model) شغلته الـ DB بس. إذا احتاج config بالمستقبل، بيجيه من برا (injection) بـ item 4.6.
  - اقرأ: `app/models/base_data_model.py`
  - جرّب: Grep على `app_settings` بـ `app/models`، والنتيجة فاضية


### 2026-12-04 — 1.3 حذف replace الميت
- **Item:** 1.3 `.replace(" ", "_")` الميت والـ comment تبعه بـ `get_clean_file_name`
- **Files:** `app/controllers/data_controllers.py`
- **Functions:** تعدّلت `data_controllers.get_clean_file_name`
- **Why:** `re.sub(r'[^\w.]', '', ...)` بيشيل كل حرف مش word أو نقطة، ومنهم المسافة. فبعده ما بيضل ولا مسافة يستبدلها الـ `replace`
- **Tests:** `.venv/bin/pytest -q` → 109 passed بدون تعديل (`"my file!.txt"` لسا بيطلع `"myfile.txt"`)
- **Security:** ok
- **Notes:** إذا كان المقصود الأصلي إنه المسافات تصير `_`، فهاد تغيير سلوك وبدّه item لحاله. حالياً الأسماء بتنلزق (`myfile`)
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: ترتيب العمليات على الـ string مهم. الـ regex شال المسافات قبل ما يوصل الـ `replace`.
  - ليش هيك: لو بدك `my_file.txt`، الصح تعمل `replace(" ", "_")` **قبل** الـ `re.sub`. هيك كان الكود بيوهم إنه بيعمل اشي هو ما بيعمله.
  - اقرأ: `app/controllers/data_controllers.py::get_clean_file_name`
  - جرّب: `.venv/bin/pytest -q -k clean_file_name -v`


### 2026-12-04 — 1.2 dead code بـ data_routers
- **Item:** 1.2 Dead code بـ `data_routers.py`
- **Files:** `app/routers/data_routers.py`، `docs/architecture.md`
- **Functions:** تعدّلت `upload_file` (انشال `project_dir_path`) و `process_endpoint` (انشال `_ =`، وتصلّحت الـ indentation)
- **Why:** `project_dir_path` ما حدا كان يقرأه، والفولدر أصلاً بينعمل جوا `generate_unique_filepath`. و `_ =` ما إله داعي
- **Tests:** `.venv/bin/pytest -q` → 109 passed بدون تعديل. `ruff --select F401,F841` → All checks passed
- **Security:** ok
- **Notes:** import الـ `project_controllers` بالـ router انشال كمان، لأنه صار مش مستعمل
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: سطر بيستدعي function وبيحفظ النتيجة بـ variable ما حدا بيقرأه هو dead code. إلا إذا الـ function إلها side effect ضروري، وهون الـ side effect (`makedirs`) بيصير بمكان تاني أصلاً.
  - ليش هيك: قبل ما تحذف سطر، اسأل حالك: "شو بيصير إذا انشال؟". إذا الجواب "ولا اشي، والـ tests بتمرق"، فهو حشو.
  - اقرأ: `app/routers/data_routers.py::upload_file`
  - جرّب: `.venv/bin/ruff check app --select F841`


### 2026-12-04 — 1.1 حذف الـ imports اللي مش مستعملة
- **Item:** 1.1 Imports مش مستعملة
- **Files:** `app/controllers/{base,data,project}_controllers.py`، `app/controllers/__init__.py`، `app/models/base_data_model.py`، `app/models/project_models.py`، `app/models/__init__.py`، `app/routers/{base,data}_routers.py`
- **Functions:** ما في
- **Why:** 10 imports ما حدا بيستعملهم (`FastAPI` و `APIRouter` و `Depends` و `UploadFile` و `Settings` و `ObjectId` و `responses_signal`)
- **Tests:** `.venv/bin/pytest -q` → 109 passed. `ruff check app main.py --select F401` → All checks passed
- **Security:** ok
- **Notes:**
  - بالـ `__init__.py` تبع `controllers` و `models` ضفت `__all__`، لأنهم re-exports مقصودة (`from app.models import responses_signal`) مش imports زيادة.
  - شلت re-export الـ `data_base_enums` من `app/models/__init__.py`، لأنه ولا مكان بيستورده من هناك.
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: `ruff --select F401` بيلاقي الـ imports اللي ما إلها استعمال. و `__all__` بيحكي لـ ruff (وللقارئ): "هدول مقصود يطلعوا من الـ package".
  - ليش هيك: import زيادة بيبطّئ التحميل وبيضلل القارئ، لأنه بيفكر في dependency بين الملفين وهي مش موجودة.
  - اقرأ: `app/models/__init__.py`
  - جرّب: `.venv/bin/ruff check app --select F401`


### 2026-12-04 — S12 timeout صريح لـ Mongo
- **Item:** S12 (Low) timeout صريح لـ Motor
- **Files:** `app/helpers/config.py`، `app/app_factory.py`، `.env.example`، `tests/test_app_factory.py`، `docs/architecture.md`
- **Functions:** تعدّلت `create_app.startup_db_client` (بتمرّر `serverSelectionTimeoutMS`)، و `Settings` (field جديد `MONGODB_TIMEOUT_MS: int = 30000`)
- **Why:** الـ timeout كان ضمني. هلأ صار واضح، وبيتغيّر من الـ config بدون ما نلمس الكود
- **Tests:** `.venv/bin/pytest -q` → 109 passed. الـ tests الجداد: الـ default بيطلع 30 ثانية، و `MONGODB_TIMEOUT_MS=5000` بيطلع 5 ثواني
- **Security:** ok
- **Notes:** بـ `.env.example` حطيت المفتاح **كـ comment** (`# MONGODB_TIMEOUT_MS=30000`) بدل سطر فاضي. السبب إنه `MONGODB_TIMEOUT_MS=` فاضي بيوقّع الـ int parsing تبع pydantic لو حدا نسخ الملف متل ما هو. و `.env` ما انلمس
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: `serverSelectionTimeoutMS` هو قديش Motor بيستنى يلاقي Mongo قبل ما يعطي error.
  - ليش هيك: بدون timeout واضح، لما يكون Mongo طافي كل request بيعلق 30 ثانية وما حدا بيعرف ليش. هلأ الرقم موثّق وبيتغيّر من الـ config.
  - اقرأ: `app/helpers/config.py::Settings`، بعدين `app/app_factory.py::startup_db_client`
  - جرّب: طفّي الـ docker، وحط `MONGODB_TIMEOUT_MS=2000` بالـ `.env`، وابعت upload، ورح يفشل بعد ثانيتين


### 2026-12-04 — S11 حدود على process_request
- **Item:** S11 (Low) حدود على `process_request`
- **Files:** `app/routers/schemes/data_schemes.py`، `tests/routers/schemes/test_data_schemes.py` (جديد)، `tests/routers/test_process_endpoint.py`، `docs/architecture.md`
- **Functions:** أُضيفت `process_request.validate_overlap_smaller_than_chunk` (model validator). والـ fields صار عليهم `Field(...)` بحدود. وفي constant جديد `MAX_FILE_ID_LENGTH`
- **Why:** `chunck_size` سالب، أو overlap أكبر من الـ chunk، كان يوصل للـ text splitter ويوقع بـ 500
- **Tests:** `.venv/bin/pytest -q` → 107 passed. الـ 11 tests الجداد: الـ defaults ما تغيّرت، و edge (overlap 0، و id طوله 255)، و 6 حالات error للـ schema، و 3 API tests بترجع 422
- **Security:** ok
- **Notes:** اسم الـ field `chunck_size` ما تغيّر (TD-001). والـ defaults نفسها. وفي اشي بيتغيّر: `overlap_size == chunck_size` صار مرفوض حسب الـ SPECS (`<` مش `<=`)
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: الـ validation على مستوى الـ field بـ `Field(gt=0)`، وعلى مستوى علاقة بين two fields بـ `@model_validator(mode="after")`.
  - ليش هيك: كل ما الـ validation يصير أبكر (بالـ schema)، كل ما الـ error يكون أوضح (422 مع السبب) بدل 500 من جوا library ما إلها علاقة.
  - اقرأ: `app/routers/schemes/data_schemes.py`
  - جرّب: `POST /api/v1/data/process/abc1` مع `{"file_id":"a.txt","chunck_size":5,"overlap_size":10}`، ورح يرجع 422


### 2026-12-04 — S10 file IDs بـ secrets
- **Item:** S10 (Low) `secrets.choice` بدل `random.choices`
- **Files:** `app/controllers/base_controllers.py`، `docs/architecture.md`
- **Functions:** تعدّلت `base_controllers.generate_random_string`
- **Why:** `random` بيعتمد على Mersenne Twister، وهاد بينتوقع إذا حدا شاف outputs كفاية، فالـ file IDs بتصير قابلة للتخمين
- **Tests:** `.venv/bin/pytest -q` → 96 passed. tests الطول والحروف بـ 0.5 مرقت بدون تعديل
- **Security:** ok
- **Notes:** نفس الشكل والطول (12 حرف `[a-z0-9]`)
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: `secrets` هو الـ module الصح لأي اشي "سري" أو لازم ما ينتوقع (tokens، و ids، و passwords). و `random` للمحاكاة والألعاب بس.
  - ليش هيك: الـ file id هون نص اسم الملف على الـ disk. إذا قدر حدا يتوقعه، بيسهّل عليه يوصل لملفات غيره (خصوصاً مع TD-002).
  - اقرأ: `app/controllers/base_controllers.py::generate_random_string`
  - جرّب: `.venv/bin/python -c "from app.controllers.base_controllers import base_controllers"` (بدّه env)، أو `pytest -k random_string -v`


### 2026-12-04 — S9 فحص الـ dependencies
- **Item:** S9 (Medium) فحص الـ dependencies
- **Files:** `docs/tech-debt-tracker.md` (TD-004)
- **Functions:** ما في
- **Why:** ما حدا كان فاحص الـ packages
- **Tests:** `.venv/bin/pytest -q` → 96 passed. `pip-audit` لقى 44 ثغرة بـ 2 packages
- **Security:** `pillow` 12.3.0 فيه 42 ثغرة (الحل بـ 13.0.0)، بس مش مستعمل بالكود وبيروح مع 1.9. و `dnspython` 2.8.0 فيه 2 (الحل بـ 2.9.2)، وهاد مستعمل فعلاً عن طريق pymongo. و `langchain-community` sunset
- **Notes:** ما في ترقية بهاد الـ item حسب الـ SPECS. أنصح بـ item جديد يعمل pin لـ `dnspython>=2.9.2`
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: `pip-audit` بيقارن إصدارات الـ packages المنصّبة مع قواعد بيانات الثغرات (PyPI advisory و GitHub).
  - ليش هيك: أغلب الثغرات بتيجي من packages ما بتعرف إنها عندك أصلاً (transitive). `pillow` هون إجا مع `matplotlib` اللي إجا مع `pip freeze`. وكل package زيادة هو attack surface زيادة، وهاد ليش 1.9 مهم.
  - اقرأ: `docs/tech-debt-tracker.md#td-004`
  - جرّب: `.venv/bin/pip-audit -r requirements.txt`


### 2026-12-04 — S8 تسجيل غياب الـ rate limiting
- **Item:** S8 (Medium) Rate limiting
- **Files:** `docs/tech-debt-tracker.md` (TD-003)
- **Functions:** ما في
- **Why:** الـ rate limiting بدّه dependency جديدة (`slowapi`) أو reverse proxy، وهاد قرارك
- **Tests:** `.venv/bin/pytest -q` → 96 passed
- **Security:** **لسا مفتوحة (Medium)**. موثّقة بـ TD-003
- **Notes:** —
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: الـ rate limiting بيحدد كم طلب مسموح لكل client بفترة زمنية، والزيادة بترجع 429.
  - ليش هيك: الـ endpoints المكلفة (upload و process، وبالمستقبل الـ LLM) هي أول هدف لأي abuse. وبالـ LLM كل طلب إله تكلفة مصاري.
  - اقرأ: `docs/tech-debt-tracker.md#td-003`
  - جرّب: —


### 2026-12-04 — S7 MongoDB على localhost بس
- **Item:** S7 (Medium) MongoDB على localhost بس
- **Files:** `docker/docker-compose.yaml`، `docs/architecture.md` (§ Stack)
- **Functions:** ما في
- **Why:** `"27017:27017"` بيفتح Mongo على كل الـ interfaces (`0.0.0.0`)، يعني أي جهاز على نفس الشبكة بيقدر يوصله
- **Tests:** `.venv/bin/pytest -q` → 96 passed (ما في كود تغيّر)
- **Security:** ok
- **Notes:** لازم تعمل `docker compose up -d` من جديد عشان يتطبّق التغيير. الـ app لسا بيوصل عن طريق `localhost:27017` متل قبل
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: `"HOST_IP:HOST_PORT:CONTAINER_PORT"`. لما ما تحط IP، Docker بيعمل bind على كل الـ interfaces.
  - ليش هيك: Docker بيعدّي على الـ firewall (ufw) بقواعده الخاصة، فـ Mongo بيكون مكشوف للشبكة حتى لو مفكّر إنه الـ firewall مسكّر. و `127.0.0.1` بيخليه لجهازك بس.
  - اقرأ: `docker/docker-compose.yaml` (قسم `ports`)
  - جرّب: `cd docker && docker compose up -d && ss -ltnp | grep 27017` ورح يطلع `127.0.0.1:27017`


### 2026-12-04 — S6 رفض الـ upload الكبير قبل ما يوصل
- **Item:** S6 (Medium) رفض الـ upload الكبير قبل قراءة الـ body
- **Files:** `app/app_factory.py`، `tests/test_app_factory.py` (جديد)، `tests/routers/test_upload_file.py`، `docs/architecture.md`
- **Functions:** أُضيفت `is_upload_too_large` و `reject_oversized_upload` (middleware). وتعدّلت `create_app` (بتسجّل الـ middleware). وفي constants جديدة على مستوى الملف: `UPLOAD_PATH_PREFIX` و `BYTES_PER_MB` و `MULTIPART_OVERHEAD_BYTES`
- **Why:** FastAPI بيقرأ الـ multipart body كامل (وبيكتبه بـ temp file) قبل ما يوصل للـ route، فالفحص بـ `validate_upload_file` كان يصير بعد ما الضرر صار (disk و bandwidth)
- **Tests:** `.venv/bin/pytest -q` → 96 passed. الـ 5 tests الجداد: ملف أكبر من الحد بـ 100KB بيترفض وما بينعمل project بالـ DB (دليل إنه الـ route ما اشتغل)، وملف تحت الحد بشوي بيمرق، و 3 unit tests لـ `is_upload_too_large` (فوق الحد، بدون header، paths تانية أو قيمة مش رقم)
- **Security:** ok. الطلبات بدون `Content-Length` (chunked) لسا بتوصل للفحص القديم بالـ controller
- **Notes:** الـ response نفس الشكل والـ signal (`400 file_size_exceeded`). بين `FILE_MAX_SIZE` و `FILE_MAX_SIZE + 64KB` الفحص بيصير بالـ controller متل قبل
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: الـ middleware بيشتغل على الـ request قبل أي route، وبيقدر يقرأ الـ headers بدون ما يقرأ الـ body.
  - ليش هيك: `Content-Length` بيحكيلنا حجم الـ body قبل ما يوصل. فإذا كبير، بنسكّر الطلب فوراً بدل ما نستقبل 500MB ونرميهم. وزدنا 64KB هامش، لأنه الـ multipart بيضيف boundaries و headers فوق حجم الملف نفسه.
  - اقرأ: `app/app_factory.py::is_upload_too_large`، بعدين `reject_oversized_upload`
  - جرّب: `curl -X POST localhost:8000/api/v1/data/upload/a1 -F file=@big.pdf` لملف أكبر من `FILE_MAX_SIZE`


### 2026-12-04 — S5 فحص الامتداد وتوقيع الـ PDF
- **Item:** S5 (Medium) فحص الامتداد + magic bytes للـ PDF
- **Files:** `app/controllers/data_controllers.py`، `tests/controllers/test_data_controllers.py`، `tests/routers/test_upload_file.py`، `docs/architecture.md`
- **Functions:** أُضيفت `data_controllers.has_supported_extension` و `data_controllers.has_pdf_signature`. وتعدّلت `validate_upload_file`. وفي constants جديدة على مستوى الملف: `PDF_CONTENT_TYPE` و `PDF_SIGNATURE` و `SUPPORTED_EXTENSIONS`
- **Why:** النوع كان يتفحص من الـ content-type اللي بيبعته الـ client بس، وهاد بيتزوّر بسهولة
- **Tests:** `.venv/bin/pytest -q` → 91 passed. الـ 7 tests الجداد: `.exe` بـ `text/plain`، وامتداد كبير (`.TXT`)، و PDF مزوّر، و PDF حقيقي مع فحص إنه مكان القراءة رجع للبداية، وملف بدون امتداد، و 2 API tests
- **Security:** ok. ملاحظة: `text/plain` ما إله توقيع ثابت، فبنعتمد على الامتداد بس
- **Notes:** الامتداد بينفحص case-insensitive، فـ `NOTES.TXT` لسا بينقبل بالـ upload متل قبل
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: "magic bytes" هي أول كم byte بالملف، وبتحدد نوعه الحقيقي. كل PDF بيبلش بـ `%PDF-` مهما كان اسمه.
  - ليش هيك: الـ content-type والاسم الاتنين جايين من الـ client، فممكن يكذب فيهم. الـ bytes هي الشي الوحيد اللي ما بيقدر يزوّره بدون ما يكون فعلاً PDF. ولازم نرجّع مكان القراءة (`seek(0)`)، وإلا الحفظ بيبلش من الـ byte السادس والملف بينخرب.
  - اقرأ: `app/controllers/data_controllers.py::validate_upload_file`، بعدين `has_pdf_signature`
  - جرّب: غيّر امتداد ملف `.exe` لـ `.pdf` وارفعه، ورح يرجع 400 `file_type_not_supported`


### 2026-12-04 — S4 فحص project_id بالـ route وحماية فولدر الـ project
- **Item:** S4 (Medium) validation لـ `project_id` بالـ route + containment بـ `get_project_path`
- **Files:** `app/routers/data_routers.py`، `app/controllers/project_controllers.py`، `tests/routers/test_upload_file.py`، `tests/routers/test_process_endpoint.py`، `tests/controllers/test_project_controllers.py`، `docs/architecture.md`
- **Functions:** أُضيفت `data_routers.validate_project_id` (dependency). وتعدّلت `upload_file` و `process_endpoint` (`project_id` بيجي من الـ dependency)، و `project_controllers.get_project_path` (فحص containment)
- **Why:** الـ `project_id` كان يوصل لـ `os.makedirs` بدون فحص بالـ route. الحماية الوحيدة كانت إنه الـ `Project` validator بيشتغل قبل بالصدفة، والنتيجة 500
- **Tests:** `.venv/bin/pytest -q` → 84 passed. الـ test المعدّل (مسموح بالـ SPECS): `test_upload_invalid_project_id_returns_422` (كان `..._returns_500`). والجداد: `test_upload_arabic_project_id_is_accepted`، و `test_process_invalid_project_id_returns_422`، و 4 حالات لـ `get_project_path`
- **Security:** ok. صار في طبقتين حماية: الـ route والـ controller
- **Notes:** الـ id الغلط بيرجع هلأ `{"detail": "project_id must be alphanumeric"}` مع 422، وما بينعمل project بالـ DB. الشكل هاد مش متل باقي الـ responses (`signal`)، وهاد بيروح مع ملاحظة API § 6 بـ 4.10
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: الـ dependency (`Depends(validate_project_id)`) بتشتغل قبل الـ route نفسه، فالـ input الغلط ما بيوصل لا للـ DB ولا للـ disk.
  - ليش هيك: استعملنا `isalnum()` (نفس قاعدة `Project`) بدل regex `[A-Za-z0-9]`، عشان ids عربية متل `مشروع1` تضل شغّالة متل قبل. والفحص بـ `get_project_path` هو "defense in depth": لو حدا بالمستقبل استدعاها من مكان تاني بدون validation، لسا محمية.
  - اقرأ: `app/routers/data_routers.py::validate_project_id`، بعدين `app/controllers/project_controllers.py::get_project_path`
  - جرّب: `curl -X POST localhost:8000/api/v1/data/upload/bad-id -F file=@a.txt` ورح يرجع 422


### 2026-12-04 — S3 تسجيل غياب الـ auth كـ tech-debt
- **Item:** S3 (High) ما في auth ولا ownership
- **Files:** `docs/tech-debt-tracker.md` (TD-002)، `app/routers/data_routers.py` (comment بس)
- **Functions:** ما في
- **Why:** الـ auth feature كاملة وبدها قرار منك (API key أو JWT)، فما بتنعمل بالـ refactor
- **Tests:** `.venv/bin/pytest -q` → 78 passed
- **Security:** **لسا مفتوحة (High)**. موثّقة بـ TD-002 مع الخيارين
- **Notes:** القرار عندك: إذا الـ API رح يستعمله غيرك، JWT مع ownership ضروري
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: authentication يعني "مين إنت"، و authorization يعني "شو مسموحلك". هلأ ما في ولا وحدة منهم.
  - ليش هيك: IDOR يعني إنك تغيّر الـ id بالـ URL فتوصل لبيانات غيرك. عندنا هاد أسهل كمان، لأنه ما في أصلاً "غيرك".
  - اقرأ: `docs/tech-debt-tracker.md#td-002`
  - جرّب: —


### 2026-12-04 — S2 سكّرنا الـ path traversal بـ /process
- **Item:** S2 (High) Path traversal بـ `file_id` تبع `/process`
- **Files:** `app/controllers/process_controllers.py`، `tests/controllers/test_process_controllers.py`، `tests/routers/test_process_endpoint.py`، `docs/architecture.md`
- **Functions:** أُضيفت `process_controllers.is_safe_file_id`، وتعدّلت `get_file_lodder` (بترجع `None` إذا الـ id مش آمن)
- **Why:** `os.path.join(project_path, file_id)` كان بيقبل `"../other/x.txt"` و `"/etc/x.txt"`، فأي حدا كان يقدر يقرأ أي `.txt` أو `.pdf` على السيرفر ويخزنه chunks
- **Tests:** `.venv/bin/pytest -q` → 78 passed. الـ test المعدّل (مسموح بالـ SPECS): `test_process_path_traversal_returns_400` (كان `..._currently_reads_outside_project`). وفي 13 test جديد: happy، و edge (`""`، `.`، `..`)، و error (absolute، `../`، `\`، `a/../../`، symlink لبرا)
- **Security:** الثغرة انسكّرت. الفحص بيستعمل `realpath` فبيمسك الـ symlinks كمان
- **Notes:** `file_id` بـ `/` جوّاته (متل `sub/x.txt`) صار مرفوض. هاد ما بيكسر اشي، لأنه الـ upload دايماً بيولّد اسم بدون فولدرات
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: أي input من المستخدم بيصير جزء من path لازم يتفحص إنه ما بيطلع برا الفولدر المسموح.
  - ليش هيك: `os.path.join("/app/files/1", "/etc/passwd")` بيرجع `/etc/passwd`، لأنه الـ join بيرمي كل اشي قبل الـ absolute path. وكمان `../` بيطلع لفوق. فعملنا فحصين: الاسم لازم يكون اسم ملف بس (بدون أي separator)، والـ path الحقيقي بعد `realpath` لازم يكون جوا فولدر الـ project.
  - اقرأ: `app/controllers/process_controllers.py::is_safe_file_id`، بعدين `get_file_lodder`
  - جرّب: `POST /api/v1/data/process/1` مع `{"file_id": "../2/x.pdf"}`، ورح يرجع 400


### 2026-12-04 — S1 تفعيل فحص النوع والحجم بالـ upload
- **Item:** S1 (High) فحص النوع والحجم معطّل
- **Files:** `app/controllers/data_controllers.py`، `tests/controllers/test_data_controllers.py`، `tests/routers/test_upload_file.py`، `docs/architecture.md`
- **Functions:** تعدّلت `data_controllers.validate_upload_file`
- **Why:** الـ function كانت ترجع `"False types"` و `"False size"`، وهدول strings truthy، فـ `if not is_valid` ما كان يتحقق أبداً، وأي ملف بأي حجم كان ينقبل
- **Tests:** `.venv/bin/pytest -q` → 65 passed. الـ tests المعدّلة (مسموح بالـ SPECS):
  - `test_validate_upload_file_wrong_type_returns_false`
  - `test_validate_upload_file_oversized_returns_false`
  - `test_upload_wrong_type_returns_400` (بتفحص كمان إنه ما انكتب ملف ولا asset)
  - `test_upload_oversized_returns_400`
- **Security:** الثغرة انسكّرت. لسا الـ content type من الـ client (S5)، والملف بيوصل كامل قبل الفحص (S6)
- **Notes:** الـ project document لسا بينعمل بالـ DB حتى لو الملف انرفض، لأنه `get_project_or_create_one` قبل الـ validation. ما غيّرته لأنه برا هاد الـ item
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: ببايثون أي string مش فاضي هو `True` بالشروط. فـ `not "False types"` = `False`، والـ `if` ما بيدخل أبداً.
  - ليش هيك: الـ function اللي اسمها `validate_` لازم ترجع `bool` حقيقي. لما تخلط types بنفس الخانة (`str` مرة و `bool` مرة)، هاد النوع من الـ bugs بيتخبّى. الـ type hint (`-> tuple[bool, str]`) بيكشفه، وهاد جاي بـ item 4.2.
  - اقرأ: `app/controllers/data_controllers.py::validate_upload_file`، بعدين `app/routers/data_routers.py::upload_file` (الـ `if not is_valid`)
  - جرّب: ارفع ملف `.exe` بـ Postman، ورح يرجع 400 `file_type_not_supported`


### 2026-12-04 — B5 صيغة docker/.env.example
- **Item:** B5 `docker/.env.example` بـ `KEY:` بدل `KEY=`
- **Files:** `docker/.env.example`
- **Functions:** ما في
- **Why:** ملفات الـ `.env` اللي بيقرأها docker compose لازم تكون `KEY=VALUE`، والصيغة `KEY:` ما بتنقرا
- **Tests:** `.venv/bin/pytest -q` → 65 passed (ما في كود تغيّر)
- **Security:** ok. القيم فاضية، و `docker/.env` الحقيقي ما انلمس
- **Notes:** —
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: صيغة `KEY: value` هي YAML (متل `docker-compose.yaml`)، بس ملف `.env` صيغته `KEY=value`.
  - ليش هيك: الخلط بين الصيغتين بيخلي المتغير يوصل فاضي، و Mongo بيقلع بدون root user بدون ما يحكيلك.
  - اقرأ: `docker/.env.example`، بعدين `docker/docker-compose.yaml` (قسم `environment`)
  - جرّب: `cp docker/.env.example docker/.env.check && docker compose -f docker/docker-compose.yaml --env-file docker/.env.check config`


### 2026-12-04 — B4 الـ reset ما بيحذف إذا الـ processing فشل
- **Item:** B4 الـ `do_reset` بيحذف قبل ما يتأكد إنه الـ chunking نجح
- **Files:** `app/routers/data_routers.py`، `tests/routers/test_process_endpoint.py`، `docs/architecture.md` (الـ flow)
- **Functions:** تعدّلت `data_routers.process_endpoint` (ترتيب الخطوات بس)
- **Why:** ملف فاضي مع `do_reset=1` كان يمسح كل chunks الـ project، وبعدها يرجع `processing failed`
- **Tests:** `.venv/bin/pytest -q` → 65 passed. الـ test المعدّل (مسموح بالـ SPECS): `test_process_empty_file_with_reset_keeps_chunks` (كان `..._deletes_chunks`) بيتوقع إنه الـ 5 chunks بيضلوا
- **Security:** ok (بيمنع خسارة بيانات)
- **Notes:** الـ response نفسه (400 `processing failed`)، اللي تغيّر بس إنه البيانات ما بتنحذف
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: أي عملية بتحذف بيانات لازم تيجي **بعد** ما نتأكد إنه البديل جاهز.
  - ليش هيك: هاد نفس مبدأ "validate first, then mutate". إذا الحذف صار أول وبعدين فشلنا، المستخدم بيخسر بيانات بدون مقابل.
  - اقرأ: `app/routers/data_routers.py::process_endpoint` (الجزء بعد `ChunkModel.create_instance`)
  - جرّب: `.venv/bin/pytest -q -k reset -v`


### 2026-12-04 — B3 فحص الفولدر الغلط بـ get_project_path
- **Item:** B3 `get_project_path` بيفحص `os.path.exists(project_id)` بدل فولدر الـ project
- **Files:** `app/controllers/project_controllers.py`، `tests/controllers/test_project_controllers.py`
- **Functions:** تعدّلت `project_controllers.get_project_path`
- **Why:** الشرط كان يفحص path نسبي من الـ CWD. إذا كان في فولدر بنفس اسم الـ id (مثلاً `app`)، فولدر الـ project ما كان ينعمل
- **Tests:** `.venv/bin/pytest -q` → 65 passed. الـ test الجديد `test_get_project_path_creates_folder_even_if_cwd_has_same_name` فشل قبل التصليح ومرق بعده
- **Security:** ok
- **Notes:** `os.makedirs(..., exist_ok=True)` لحاله بيغطي حالة "الفولدر موجود"، فالشرط ما كان إله لزوم أصلاً
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: شلنا `if` كان بيفحص الاسم الغلط، وخلّينا `makedirs` مع `exist_ok=True`.
  - ليش هيك: `exist_ok=True` معناه "اعمله إذا مش موجود، وإذا موجود ما تعمل error". فأي فحص قبله زيادة، وهون كمان كان غلط.
  - اقرأ: `app/controllers/project_controllers.py::get_project_path`
  - جرّب: `.venv/bin/pytest -q tests/controllers/test_project_controllers.py -v`


### 2026-12-04 — B2 الـ PDF صار يشتغل
- **Item:** B2 `PyMuPDFLoader(file_path, encoding="utf-8")` بيوقع بـ `TypeError`
- **Files:** `app/controllers/process_controllers.py`، `tests/controllers/test_process_controllers.py`، `tests/routers/test_process_endpoint.py`
- **Functions:** تعدّلت `process_controllers.get_file_lodder`
- **Why:** الـ `encoding` بيوصل لـ `page.get_text()` تبع PyMuPDF، وهي ما بتقبله، فكل PDF كان يرجع 500
- **Tests:** `.venv/bin/pytest -q` → 64 passed. الـ tests المعدّلة (مسموح بالـ SPECS): `test_process_pdf_returns_200` (كان `..._currently_returns_500`)، و `test_get_file_content_reads_pdf`
- **Security:** ok
- **Notes:** الـ `TextLoader` لسا `utf-8`، وهاد صح وضروري للعربي
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: الـ PDF ما إله "encoding" متل ملف النص. PyMuPDF بيقرأ النص من جوا الـ PDF كـ Unicode لحاله.
  - ليش هيك: الـ `**kwargs` بالـ loaders بتنبعت لـ functions داخلية. فأي argument زيادة ممكن يوقع وقت الـ `load()` مش وقت الإنشاء، وهيك بيتخبّى الـ bug لحد أول PDF.
  - اقرأ: `app/controllers/process_controllers.py::get_file_lodder`
  - جرّب: ارفع PDF، وبعدين `POST /api/v1/data/process/<id>` مع الـ `file_id`


### 2026-12-04 — 0.7 API characterization tests
- **Item:** 0.7 API characterization tests
- **Files:** `tests/routers/conftest.py` (helpers: `upload_file`، `process_file`، `run_async`، `build_pdf_bytes`)، `tests/routers/test_upload_file.py`، `tests/routers/test_process_endpoint.py`
- **Functions:** ما في تعديل على الكود
- **Why:** نثبّت سلوك الـ endpoints من الـ request للـ DB والـ disk، مع الـ bugs والثغرات الحالية
- **Tests:** `.venv/bin/pytest -q` → 64 passed, 0 failed
- **Security:** الـ tests بتوثّق S1 (أي نوع وأي حجم بينقبل)، و S2 (`../other/secret.txt` بينقرا وبيتخزن)، و S4 (`bad-id` بيرجع 500)
- **Notes:** `app/assets/file` ما انلمس (لسا فيه `1`، `2`، `3` بس). وهيك Unit 0 خلص
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: هدول tests "end-to-end": بيبعتوا HTTP request حقيقي للـ app، وبيفحصوا الـ response كامل، والملف على الـ disk، والـ document بالـ DB.
  - ليش هيك: الـ unit tests لحالها ما بتكفي، لأنه الـ bugs الأخطر (متل S2) بتطلع من طريقة ربط الطبقات مع بعض.
  - اقرأ: `tests/routers/test_process_endpoint.py::test_process_path_traversal_currently_reads_outside_project`
  - جرّب: `.venv/bin/pytest -q -v tests/routers`


### 2026-12-04 — 0.6 tests للـ models
- **Item:** 0.6 Tests للـ models مع `mongomock-motor`
- **Files:** `tests/models/test_{project_models,assets_model,chunk_model,db_schemes}.py` (جداد)
- **Functions:** ما في تعديل على الكود
- **Why:** نثبّت شغل الـ DB (indexes، create/get، batching، delete) قبل الـ refactor
- **Tests:** `.venv/bin/pytest -q` → 47 passed, 0 failed
- **Security:** ok
- **Notes:** ما في tests لـ `get_all_projects` و `create_chunk` و `get_chunk` و `get_all_project_assets`، لأنهم رح ينحذفوا بـ 1.6
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: `mongomock-motor` هو Mongo مزيّف بالذاكرة، بيحكي نفس الـ async API تبع Motor. فالـ model بيشتغل عليه بدون ما يعرف.
  - ليش هيك: الـ test اللي بيفحص أسماء الـ indexes مهم. إذا غيّرنا اسم index بالـ refactor، Mongo بيعمل index جديد جنب القديم بدل ما يستبدله.
  - اقرأ: `tests/models/test_chunk_model.py::test_insert_many_chunks_batches_by_100`
  - جرّب: `.venv/bin/pytest -q -v tests/models`


### 2026-12-04 — 0.5 tests للـ controllers
- **Item:** 0.5 Unit tests للـ controllers (السلوك الحالي مع الـ bugs)
- **Files:** `tests/controllers/test_{base,data,process,project}_controllers.py` (جداد)
- **Functions:** ما في تعديل على الكود
- **Why:** نثبّت السلوك الحالي قبل أي refactor
- **Tests:** `.venv/bin/pytest -q` → 30 passed, 0 failed
- **Security:** ok. الـ tests بتوثّق bug الـ S1 (`"False types"` truthy) وbug الـ B2 (`TypeError` بالـ PDF)
- **Notes:** لقيت إنه `PyMuPDFLoader` بيفحص وجود الملف وقت الإنشاء، فـ PDF مش موجود بيرمي `ValueError` من `get_file_lodder` نفسها. ووثّقت هاد بـ test
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: "characterization tests" بتصوّر شو الكود بيعمل **هلأ**، حتى لو غلط. الـ tests اللي اسمها فيها `currently` بتوثّق bug رح يتصلّح بـ item معيّن.
  - ليش هيك: بالـ refactor بدنا نتأكد إنه ما تغيّر اشي. فالـ test لازم يمسك السلوك الحالي، مش اللي "لازم يكون".
  - اقرأ: `tests/controllers/test_data_controllers.py`، بعدين `test_process_controllers.py`
  - جرّب: `.venv/bin/pytest -q -v tests/controllers`


### 2026-12-04 — 0.4 conftest + smoke test
- **Item:** 0.4 `tests/conftest.py` + smoke test + تأكيد § Stack
- **Files:** `tests/conftest.py` (جديد)، `tests/routers/test_base_routers.py` (جديد)، `docs/architecture.md` (§ Stack)
- **Functions:** fixtures جديدة: `test_env`، و `files_dir`، و `mongo_db`، و `client`
- **Why:** نقدر نشغّل الـ app كامل بالـ tests بدون Mongo حقيقي، وبدون `.env`، وبدون ما نكتب بـ `app/assets/file`
- **Tests:** `.venv/bin/pytest -q` → 2 passed, 0 failed
- **Security:** ok. الـ tests ما بتقرأ secrets، وكل القيم وهمية
- **Notes:** الـ `client` fixture بيحط الـ mock DB بـ `app.db_client` و `app.state.db_client` الاتنين، عشان يضل شغّال بعد item 4.2
- **Learn (للمستخدم، بالشامي):**
  - الفكرة: الـ conftest بيجهّز لكل test بيئة نضيفة: settings وهمية، و DB بالذاكرة، وفولدر مؤقت للملفات.
  - ليش هيك: الـ tests لازم تكون سريعة ومستقلة عن جهازك. لو استعملنا Mongo الحقيقي، كل test رح يوسّخ الـ DB ويعتمد على الـ docker.
  - اقرأ: `tests/conftest.py::client`، بعدين `tests/routers/test_base_routers.py`
  - جرّب: `.venv/bin/pytest -q -v tests/routers`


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

