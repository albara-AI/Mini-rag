# نقاط تعلمتها من الكورس والكود

1. قبل ما أبلّش، بفكّر بالـ structure المناسب لملفات الـ API.
2. كل اشي بكتبه إله parent (base class)، عشان إذا غلطت باشي بعدّله من مكان واحد.
3. برسم الـ pipeline اللي رح تمشي فيه الملفات والـ data.
4. بحدد الـ parameters من الأول، قبل ما أفوت بنص الشغل.
5. بفكّر بالـ parameters أكتر: شو ممكن يدخل على الـ model، وشو ممكن يغيّر نتيجته، وكيف أضبطها.
6. بقسّم الملفات حسب حاجتي وحسب الـ data اللي عندي.
7. الـ interface (ABC) بيفصل الكود عن الـ provider: متل `LLMInterface`، بغيّر OpenAI لـ Cohere بدون ما ألمس باقي المشروع (تطبيق لنقطة 2).
8. الـ routes خفيفة والـ logic بالـ controllers: الـ route بيستقبل الـ request ويرجّع الـ response بس.
9. بثبّت الـ versions بـ `requirements.txt` (مثلاً `openai==3.66.0`)، وبشتغل بـ venv وحدة.
10. naming موحّد بكل المشروع: camelCase للملفات، snake_case للـ functions، PascalCase للـ classes.
11. commits صغيرة برسالة واضحة، بتسهّل أرجع لأي نقطة.
12. الـ async مع MongoDB: بستعمل Motor (async client) مع FastAPI، وبحط `await` قبل كل operation على الـ database، عشان الـ server ما يوقف وهو مستني الـ database، ويقدر يخدم requests تانية بنفس الوقت.
