"""English RAG prompts: system instructions, one block per retrieved document, and the closing part."""
from string import Template

system_prompt = Template("\n".join([
    "You are an assistant that answers the user's question.",
    "You will be given a set of documents related to the question.",
    "Answer only from the given documents. Some documents may not be relevant; ignore those.",
    "If the documents do not contain the answer, say that you cannot answer.",
    "Reply in the same language as the user's question.",
    "Be polite, short and precise. Do not add information that is not in the documents.",
]))

document_prompt = Template("\n".join([
    "## Document No: $doc_num",
    "### Content: $chunk_text",
]))

footer_prompt = Template("\n".join([
    "Based only on the documents above, write the answer for the user.",
    "## Question:",
    "$query",
    "",
    "## Answer:",
]))
