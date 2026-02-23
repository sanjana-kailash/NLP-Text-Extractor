from io import BytesIO
from typing import List

from fastapi import APIRouter, File, HTTPException, Query, UploadFile
from pypdf import PdfReader

from src.db.storage import ExtractionStorage
from src.extractors.pipeline import ExtractionPipeline
from src.schemas.payloads import (
    BatchExtractResponse,
    BatchExtractRequest,
    ExtractRequest,
    ExtractResponse,
    RecordResponse,
)

router = APIRouter()
pipeline = ExtractionPipeline()
storage = ExtractionStorage()


def _extract_text_from_upload(file: UploadFile) -> str:
    content = file.file.read()
    suffix = (file.filename or "").lower()

    if suffix.endswith(".pdf"):
        reader = PdfReader(BytesIO(content))
        pages = [page.extract_text() or "" for page in reader.pages]
        text = "\n".join(pages).strip()
        if not text:
            raise HTTPException(status_code=400, detail="Could not extract text from PDF.")
        return text

    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=400, detail="Only UTF-8 text files or PDFs are supported.") from exc

    if not text.strip():
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    return text


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.post("/extract", response_model=ExtractResponse)
def extract(payload: ExtractRequest) -> dict:
    result = pipeline.run(payload.text)
    saved = storage.save(
        source_type="text",
        source_name="inline",
        raw_text=payload.text,
        result=result,
    )
    return {
        "extraction_id": saved["extraction_id"],
        "created_at": saved["created_at"],
        **result,
    }


@router.post("/extract/batch", response_model=BatchExtractResponse)
def extract_batch(payload: BatchExtractRequest) -> dict:
    saved_results = []
    for item in payload.texts:
        result = pipeline.run(item)
        saved = storage.save(
            source_type="text_batch",
            source_name="inline_batch",
            raw_text=item,
            result=result,
        )
        saved_results.append(
            {
                "extraction_id": saved["extraction_id"],
                "created_at": saved["created_at"],
                **result,
            }
        )
    return {"count": len(saved_results), "results": saved_results}


@router.post("/extract/file", response_model=ExtractResponse)
def extract_file(file: UploadFile = File(...)) -> dict:
    text = _extract_text_from_upload(file)
    result = pipeline.run(text)
    saved = storage.save(
        source_type="file",
        source_name=file.filename or "uploaded_file",
        raw_text=text,
        result=result,
    )
    return {
        "extraction_id": saved["extraction_id"],
        "created_at": saved["created_at"],
        **result,
    }


@router.post("/extract/files", response_model=BatchExtractResponse)
def extract_files(files: List[UploadFile] = File(...)) -> dict:
    if len(files) == 0:
        raise HTTPException(status_code=400, detail="No files uploaded.")

    saved_results = []
    for file in files:
        text = _extract_text_from_upload(file)
        result = pipeline.run(text)
        saved = storage.save(
            source_type="file_batch",
            source_name=file.filename or "uploaded_file",
            raw_text=text,
            result=result,
        )
        saved_results.append(
            {
                "extraction_id": saved["extraction_id"],
                "created_at": saved["created_at"],
                **result,
            }
        )
    return {"count": len(saved_results), "results": saved_results}


@router.get("/records", response_model=List[RecordResponse])
def get_records(limit: int = Query(20, ge=1, le=200)) -> List[dict]:
    return storage.get_recent(limit=limit)
