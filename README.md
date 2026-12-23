# small-law-rag: AI lawyer for Qatar

A RAG app (FastAPI) that answers questions from documents you upload. Law files can be split **by article**, so every
chunk knows which law and article it came from. Built step by step following the
[mini-rag course](https://github.com/bakrianoo/mini-rag).

```
upload file → process (chunks → MongoDB) → push (Cohere embeddings → Qdrant) → search / answer (LLM: Ollama or OpenAI)
```

## What you need

| Tool | Why |
|---|---|
| Python 3.10+ | the app |
| Docker | MongoDB |
| Cohere API key (free trial works) | embeddings (`embed-multilingual-v3.0`) |
| Ollama on your machine, **or** Google Colab + ngrok | the LLM that writes the answer |

## 1. Get the code and install

```bash
git clone git@github.com:albara-AI/small-law-rag.git
cd small-law-rag
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## 2. Start MongoDB

```bash
cd docker
cp .env.example .env        # set MONGO_INITDB_ROOT_USERNAME and MONGO_INITDB_ROOT_PASSWORD
docker compose up -d
cd ..
```

Mongo listens on `127.0.0.1:27017` only, and keeps its data in `docker/mongodb/`.

## 3. Start the LLM (pick one)

**A. Ollama on this machine**

```bash
ollama serve                # leave this terminal open
ollama pull qwen3:4b        # in another terminal, once
```

**B. Ollama on Google Colab over ngrok** (no GPU needed locally)

Open `notebooks/ollamaColabNgrok.ipynb` in Colab with a T4 GPU, add your ngrok token as the Colab secret
`NGROK_AUTHTOKEN`, and run all cells. It prints the `OPENAI_API_URL` to use in the next step.
The URL changes every time the notebook restarts.

## 4. Configure `.env`

```bash
cp .env.example .env
```

Fill it in. A working local setup:

```ini
APP_NAME="small-law-rag"
APP_VERSION="0.1"
FILE_ALLOWED_TYPES=["text/plain", "application/pdf"]
FILE_MAX_SIZE=10
FILE_DEFAULT_CHUNK_SIZE=512000

MONGODB_URL="mongodb://<user>:<password>@localhost:27017/?authSource=admin"   # same user/password as docker/.env
MONGODB_DATABASE="small-law-rag"

GENERATION_BACKEND=OPENAI
EMBEDDING_BACKEND=COHERE
OPENAI_API_KEY=ollama                         # any text when using Ollama
OPENAI_API_URL=http://localhost:11434/v1      # or the ngrok URL from Colab: https://<id>.ngrok-free.app/v1/
COHERE_API_KEY=<your Cohere key>
GENERATION_MODEL_ID=qwen3:4b
EMBEDDING_MODEL_ID=embed-multilingual-v3.0
EMBEDDING_MODEL_SIZE=1024

DEFAULT_INPUT_MAX_CHARACTERS=6000
DEFAULT_GENERATION_MAX_OUTPUT_TOKENS=3000
DEFAULT_GENERATION_TEMPERATURE=0.1

VECTOR_DB_BACKEND=QDRANT
VECTOR_DB_PATH=qdrant_db
VECTOR_DB_DISTANCE_METHOD=cosine

PRIMARY_LANG=ar
DEFAULT_LANG=en
```

Never commit `.env`: it holds your keys.

## 5. Run the app

From the project root (where `main.py` is):

```bash
.venv/bin/uvicorn main:app --reload --port 5000
```

Wait for `Application startup complete`, then open:

| Page | What |
|---|---|
| http://127.0.0.1:5000/ui/ | **Demo page**: the 5 steps in order, with results explained |
| http://127.0.0.1:5000/docs | Swagger: every endpoint |

## 6. Use it (the demo page walks you through this)

Pick a `project_id` (letters and digits only). Each project has its own files, chunks and vectors.

1. **Upload** a file → you get a `file_id`.
2. **Process** it into chunks.
   - For laws choose **by article** and give the law name, number and year.
   - The response has a report: articles found, missing numbers, duplicates, and lines that look like a heading but
     were not used. Check it.
3. **Push** the chunks to Qdrant (tick reset if you push the same project again, or points are duplicated).
4. **Search**: closest chunks to a question, no LLM.
5. **Answer**: the LLM answers from the found chunks only (about a minute on a local CPU/GPU).

The same with curl (project `law1`):

```bash
curl -F "file=@law.txt;type=text/plain" http://127.0.0.1:5000/api/v1/data/upload/law1

curl -H 'Content-Type: application/json' \
  -d '{"file_id":"<file_id>","chunking_method":"article","law_name":"<name>","law_number":"<n>","law_year":2004,"do_reset":1}' \
  http://127.0.0.1:5000/api/v1/data/process/law1

curl -H 'Content-Type: application/json' -d '{"do_reset":1}' http://127.0.0.1:5000/api/v1/nlp/index/push/law1

curl -H 'Content-Type: application/json' -d '{"text":"<question>","limit":3}' http://127.0.0.1:5000/api/v1/nlp/index/answer/law1
```

## Law files: read this first

- **Use `.txt`.** Many law PDFs (including ones saved from Al Meezan) have broken Arabic text or are scanned images,
  so nothing readable comes out. Copy the text from the law's page on almeezan.qa into a UTF-8 `.txt` file.
- Every article heading must be on **its own line**: `مادة (1)`, `المادة 1`, `مادة (5) مكرر`, Arabic digits are fine.
  A reference inside a sentence (`وفقاً للمادة (1) من ...`) is not a heading.
- `الباب` / `الفصل` lines become the `chapter` of the articles after them.
- If no heading is found, `/process` returns `law_articles_not_found` (it does not fall back to character chunks).
  The heading patterns live in `src/helpers/Constants.py`.

## Troubleshooting

| Problem | Fix |
|---|---|
| `ollama serve`: `address already in use` | Ollama is already running. Check with `ollama list`. |
| `ollama list`: `connection reset by peer` | Ollama stopped. Start `ollama serve` again and keep its terminal open. |
| Answer step: HTTP 500 | Ollama (or the ngrok URL) is not reachable. Check it, then retry. |
| Process step: `no_file_found_with_this_id` | Use the `file_id` from the upload response in the **same** project. |
| `uvicorn`: `Could not import module "main"` | Run it from the project root, not from `src/`. |

## Tests (for development)

The `tests/` folder is kept locally and is not in this repository. If you have it:

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/pytest -q
.venv/bin/ruff check src tests
```
