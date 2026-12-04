# Rules

> القواعد هون إلزامية. إذا تعارضت قاعدة مع طلب المستخدم: نبّهه بسطر، وبعدها اتبع قراره وسجّله بـ `docs/tech-debt-tracker.md`.

## 1. حدود الدور
- نفّذ اللي بـ `SPECS.md` بس. ممنوع features أو ملفات أو abstractions مش موجودة فيه.
- ممنوع تنسخ كود من GitHub أو repos خارجية. اكتب من الصفر حسب المعمارية تبعنا.
- إذا طلب المستخدم "شرح" بس: ممنوع تعدّل الكود.
- كل تغيير لازم يكون مشروح بقسم Learn بـ `docs/worklog.md`، عشان المستخدم يفهمه لحاله.

## 2. Clean Code
- **Single Responsibility:** كل function بتعمل اشي واحد. إذا اسمها فيه "and" غالباً لازم تتقسم.
- **Function size:** الهدف < 30 سطر. إذا أطول، قسّمها أو برّر ليش.
- **Parameters:** الحد الأقصى 4. إذا أكتر، استعمل object أو dataclass أو schema.
- **No magic values:** الأرقام والـ strings الثابتة بتروح على constants أو enums أو config.
- **Early return** بدل الـ nesting العميق (الحد الأقصى 3 مستويات).
- **No duplication:** إذا تكرر نفس الـ logic مرتين، اعمله function.
- **Fail loudly:** ممنوع `except: pass` أو تبلع الـ errors. سجّل الـ error ورجّع error واضح.
- **Type hints** على كل function signature.
- **Dependencies** بتدخل من برا (injection)، مش بتنبنى جوا الـ function.
- الطبقات بتحكي مع بعض من فوق لتحت بس: route ← service ← repository. ممنوع route يحكي مع الـ DB مباشرة.

## 3. ممنوع كود الحشو
- ممنوع: كود ميت، functions مش مستعملة، imports زيادة، كود معمول له comment، `print` للـ debugging، `TODO` بدون entry بـ tech-debt.
- ممنوع: wrapper ما بيضيف ولا اشي، أو abstraction لحالة وحدة "يمكن نحتاجها بعدين".
- ممنوع: comments بتعيد شو بيعمل الكود حرفياً (`# increment i`).
- كل سطر لازم يكون إله سبب. إذا ما في سبب، احذفه.

## 4. Comments و Docstrings
- **كل function و class لازم يكون فوقها docstring** بالشكل هاد:
  ```python
  def get_user_by_email(email: str) -> User | None:
      """
      Purpose: Fetch a single user by email from the users table.
      Args:
          email: normalized (lowercase) user email.
      Returns:
          User if found, otherwise None.
      Raises:
          DatabaseError: if the query fails.
      """
  ```
- الـ inline comments بتشرح **ليش**، مش **شو** (`# Batch to avoid hitting the API rate limit`).
- كل ملف بيبلش بـ module docstring بسطر أو سطرين: شو مسؤولية الملف.
- لما تعدّل function: حدّث الـ docstring تبعها بنفس الخطوة.

## 5. التسمية وترتيب الملفات
- **Files:** `snake_case.py`، والاسم بيوصف المسؤولية (`user_repository.py` مش `utils2.py`).
- **Classes:** `PascalCase`. **Functions و variables:** `snake_case`. **Constants:** `UPPER_SNAKE_CASE`.
- **Functions** بتبلش بفعل: `get_`، `create_`، `update_`، `delete_`، `validate_`، `build_`، `parse_`.
- **Booleans:** `is_`، `has_`، `can_`.
- ممنوع الاختصارات الغامضة (`usr`، `tmp2`، `data1`).
- كل طبقة إلها فولدر: `routes/`، `services/` أو `controllers/`، `models/`، `schemas/`، `stores/`، `core/` (config و security)، `tests/`.
- الـ tests بتعكس نفس شجرة الكود: `services/user_service.py` ← `tests/services/test_user_service.py`.
- إعادة تسمية أو نقل ملف بتصير بـ item لحالها، مع تحديث كل الـ imports و `architecture.md`.

## 6. قواعد الـ API (لأي endpoint جديد)
- **Versioning:** `/api/v1/...`. أي breaking change بيعني version جديدة.
- **Resources** بأسماء جمع: `/users`، `/users/{id}`. ما في أفعال بالـ URL.
- **Methods:** `GET` للقراءة، `POST` للإنشاء، `PUT`/`PATCH` للتعديل، `DELETE` للحذف.
- **Status codes صح:** 200، 201، 204، 400، 401، 403، 404، 409، 422، 429، 500.
- **Validation** على كل input بـ schema (مثلاً Pydantic). ممنوع `dict` خام.
- **Response format** موحّد لكل الـ endpoints، ونفس الشكل للـ errors:
  `{"error": {"code": "...", "message": "..."}}`
- **Pagination** لأي list: `limit` و `offset` (أو cursor) مع حد أقصى.
- **Idempotency** للعمليات الحساسة اللي ممكن تتكرر.
- **Docs:** كل endpoint إله summary و response models (OpenAPI).
- ممنوع ترجع stack traces أو تفاصيل داخلية بالـ response.

## 7. Software design للميزات الجديدة (لما تنطلب بس)
- قبل الكود: اكتب `tasks/<branch>/specs.md` فيه الهدف، والطبقات المتأثرة، والـ functions الجديدة، والـ tests، وتعريف Done.
- قسّم الشغل لـ logical units: الأساسيات المشتركة أول، بعدين اللي بيعتمد عليها.
- interface أول، بعدين implementation.
- اسأل المستخدم عن أي ثغرة بالخطة قبل التنفيذ.

## 8. Git
- branch لكل تغيير مهم: `feature/...`، `fix/...`، `refactor/...`، `docs/...`، `test/...`
- الـ specs تبعت كل branch بـ `tasks/<branch-name>/specs.md`
- شكل الـ commit message:
  ```
  <type>(<scope>): <short summary>

  What: what changed (files/functions)
  Why: the reason / item from SPECS.md
  Tests: what was run + result
  ```
- ممنوع تعمل commit لـ `.env` أو secrets أو ملفات data كبيرة.

## 9. Done
تعريف Done موجود بـ `docs/testing.md`. الـ item اللي ما وصل Done ما بياخد ✅.
