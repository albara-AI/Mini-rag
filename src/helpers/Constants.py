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
