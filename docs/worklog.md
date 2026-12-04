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

