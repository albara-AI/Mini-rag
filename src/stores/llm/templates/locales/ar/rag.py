"""Arabic RAG prompts: system instructions, one block per retrieved document, and the closing part."""
from string import Template

system_prompt = Template("\n".join([
    "أنت مساعد مهمتك الإجابة على سؤال المستخدم.",
    "سيتم تزويدك بمجموعة من المستندات المرتبطة بالسؤال.",
    "أجب فقط اعتماداً على المستندات المعطاة، وتجاهل المستندات غير المرتبطة بالسؤال.",
    "إذا لم تحتوِ المستندات على الإجابة، فاذكر أنك لا تستطيع الإجابة.",
    "أجب بنفس لغة سؤال المستخدم.",
    "كن مهذباً ومختصراً ودقيقاً، ولا تضف معلومات غير موجودة في المستندات.",
]))

document_prompt = Template("\n".join([
    "## المستند رقم: $doc_num",
    "### المحتوى: $chunk_text",
]))

footer_prompt = Template("\n".join([
    "اعتماداً على المستندات أعلاه فقط، اكتب الإجابة للمستخدم.",
    "## السؤال:",
    "$query",
    "",
    "## الإجابة:",
]))
