# Security Checklist

> بتمشي على هاي القائمة مع كل تغيير. إذا لاقيت ثغرة: بلّغ المستخدم فوراً مع الـ severity (High / Medium / Low) والحل المقترح.
> إذا الحل مش ضمن المهمة الحالية: سجّلها بـ `docs/tech-debt-tracker.md` كـ 🔴.

## Input
- [ ] كل input بيعدي على validation بـ schema (النوع، والطول، والـ range)
- [ ] ما في SQL مبني بـ string concatenation أو f-string (فقط parameterized queries أو ORM)
- [ ] أسماء الملفات والمسارات من المستخدم بتتنضف (path traversal: `../`)
- [ ] الـ file uploads: نوع الملف مفحوص، والحجم إله حد، والاسم بيتولّد من السيرفر
- [ ] ما في `eval` أو `exec` أو `pickle.load` أو `shell=True` على input من المستخدم

## Secrets & Config
- [ ] ما في keys أو passwords أو tokens بالكود. كلها بالـ `.env`
- [ ] `.env` موجود بالـ `.gitignore`، و `.env.example` ما فيه قيم حقيقية
- [ ] الـ logs ما بتطبع secrets أو بيانات شخصية

## Auth & Access
- [ ] كل endpoint محمي مفحوص فيه الـ authentication أول اشي
- [ ] Authorization: المستخدم بيوصل بس لبياناته (IDOR: فحص الـ ownership على `{id}`)
- [ ] الـ passwords بتنخزن hashed (bcrypt أو argon2)

## Output & Errors
- [ ] الـ errors ما بترجع stack trace أو تفاصيل DB أو مسارات داخلية
- [ ] ما في بيانات حساسة زيادة بالـ response (password hash، internal ids لما ما في داعي)

## Abuse
- [ ] rate limiting على الـ endpoints المكلفة (LLM، upload، login)
- [ ] حدود على الـ pagination وحجم الـ request
- [ ] timeouts على أي call خارجي

## LLM-specific (إذا في LLM بالمشروع)
- [ ] Prompt injection: النص المسترجع أو تبع المستخدم بينحط بقسم معزول، والـ system prompt ما بيعتمد عليه
- [ ] ما في secrets أو system instructions حساسة جوا الـ prompt
- [ ] الـ output تبع الـ LLM ما بيتنفّذ كـ code أو query

## Dependencies
- [ ] أي مكتبة جديدة: هل في إلها حاجة فعلاً؟ وهل هي maintained؟
- [ ] افحص الـ dependencies دورياً (مثلاً `pip-audit`)
