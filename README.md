# NLP Text Extractor (End-to-End Portfolio Project)

Portfolio-ready NLP system that extracts structured entities from text and files, stores results in SQLite, and exposes both API and UI.

## Features
- `POST /extract`: Extract from raw text
- `POST /extract/batch`: Extract from multiple text inputs
- `POST /extract/file`: Extract from one uploaded `.txt` or `.pdf`
- `POST /extract/files`: Extract from multiple uploaded files
- `GET /records`: Fetch recent extraction history from SQLite
- `GET /health`: API health check
- Streamlit UI for text/file extraction + history view

## Tech Stack
- FastAPI
- spaCy (`en_core_web_sm`)
- SQLite (`sqlite3`)
- Streamlit
- Pytest
- Docker / Docker Compose

## Project Structure
- `src/main.py`: FastAPI app entrypoint
- `src/api/routes.py`: API routes
- `src/extractors/`: preprocess + NER + regex pipeline
- `src/db/storage.py`: SQLite persistence layer
- `src/schemas/payloads.py`: Pydantic models
- `streamlit_app.py`: UI client
- `tests/`: unit + API tests

## Local Setup
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

## Run API
```bash
python -m uvicorn src.main:app --reload --port 8000
```

Docs:
- `http://127.0.0.1:8000/docs`

## Run UI
```bash
streamlit run streamlit_app.py
```

UI:
- `http://127.0.0.1:8501`

## Run Tests
```bash
python -m pytest -q
```

## Demo Screenshots
### File Upload Extraction
![File Upload Extraction](assets/screenshots/file-upload-result.png)

### Text Extraction
![Text Extraction](assets/screenshots/text-result.png)

## Docker
```bash
docker compose up --build
```

Services:
- API: `http://127.0.0.1:8000/docs`
- UI: `http://127.0.0.1:8501`
