"""Fixed values shared across layers (anything an operator may tune belongs in config.Settings instead)."""

# API
API_V1_PREFIX = "/api/v1"
DATA_ROUTE_PREFIX = f"{API_V1_PREFIX}/data"
UPLOAD_PATH_PREFIX = f"{DATA_ROUTE_PREFIX}/upload/"
LOGGER_NAME = "uvicorn.error"
NLP_ROUTE_PREFIX = f"{API_V1_PREFIX}/nlp"

# Uploads
BYTES_PER_MB = 1024 * 1024
# Multipart boundaries and part headers add bytes on top of the file itself.
MULTIPART_OVERHEAD_BYTES = 64 * 1024
FILES_DIR_RELATIVE_PATH = "assets/file"
# Local vector DB files (e.g. Qdrant) live under here, one subfolder per VECTOR_DB_PATH.
DATABASE_DIR_RELATIVE_PATH = "assets/database"
FILE_ID_RANDOM_LENGTH = 12
DEFAULT_UPLOAD_FILE_NAME = "unnamed"
MAX_FILE_ID_LENGTH = 255
PDF_CONTENT_TYPE = "application/pdf"
PDF_SIGNATURE = b"%PDF-"

# Processing
TEXT_FILE_ENCODING = "utf-8"
DEFAULT_CHUNK_SIZE = 100
DEFAULT_OVERLAP_SIZE = 20
RESET_CHUNKS_FLAG = 1
CHUNK_INSERT_BATCH_SIZE = 100

# Law article chunking (chunking_method="article"). Adjust these patterns once the real law text is seen.
# Arabic-Indic and Persian digits are read like Western digits.
ARTICLE_EXTRA_DIGITS = "٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹"
ARTICLE_WESTERN_DIGITS = "0123456789" * 2
ARTICLE_DIGITS_CLASS = "0-9٠-٩۰-۹"
# A heading is the WHOLE line: "مادة (1)", "المادة 1", "مادة 1", "المادة (١)", "مادة (5) مكرر", "مادة 5 مكرر (2)".
ARTICLE_HEADING_PATTERN = (
    rf"^\s*(?:ال)?مادة\s*\(?\s*(?P<number>[{ARTICLE_DIGITS_CLASS}]+)\s*\)?"
    rf"\s*(?P<repeat>مكرر(?:\s*\(?\s*[{ARTICLE_DIGITS_CLASS}]+\s*\)?)?)?\s*[:.\-]?\s*$"
)
# Any line that STARTS like a heading; the ones that are not whole-line headings go to the report.
ARTICLE_HEADING_PREFIX_PATTERN = rf"^\s*(?:ال)?مادة\s*\(?\s*[{ARTICLE_DIGITS_CLASS}]+"
ARTICLE_REPEAT_WORD = "مكرر"
# Chapter headings, highest level first; a new "الباب" clears the current "الفصل".
CHAPTER_LEVEL_WORDS = ("الباب", "الفصل")
CHAPTER_ORDINAL_WORDS = (
    "الأول", "الثاني", "الثالث", "الرابع", "الخامس", "السادس", "السابع", "الثامن", "التاسع", "العاشر",
    "الحادي عشر", "الثاني عشر", "الثالث عشر", "الرابع عشر", "الخامس عشر", "السادس عشر", "السابع عشر",
    "الثامن عشر", "التاسع عشر", "العشرون",
)
# Longest ordinals first so "الثاني عشر" wins over "الثاني".
CHAPTER_HEADING_PATTERN = (
    rf"^\s*(?P<level>{'|'.join(CHAPTER_LEVEL_WORDS)})\s+"
    rf"(?P<ordinal>{'|'.join(sorted(CHAPTER_ORDINAL_WORDS, key=len, reverse=True))}|\(?[{ARTICLE_DIGITS_CLASS}]+\)?)"
    r"(?:\s*[:\-]\s*(?P<title>.*\S))?\s*$"
)
CHAPTER_TITLE_SEPARATOR = ": "
CHAPTER_LEVEL_SEPARATOR = " / "
# A law text where article 1 comes back has more than one numbered part: the first is the issuance part.
LAW_SECTION_ISSUANCE = "issuance"
LAW_SECTION_LAW = "law"
# Cohere embed v3 reads 512 tokens; about 1500 Arabic characters stay under it.
EMBEDDING_MAX_CHARACTERS = 1500
# Characters shared between the parts of one long article.
ARTICLE_PART_OVERLAP_CHARACTERS = 100
LAW_TEXT_MAX_LENGTH = 200

# Small demo page (src/ui/index.html) served by the app at this path.
UI_PATH_PREFIX = "/ui"
UI_DIRECTORY_NAME = "ui"
