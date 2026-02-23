from typing import Dict, List
from pydantic import BaseModel, Field


class ExtractRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Input text to extract entities from")


class BatchExtractRequest(BaseModel):
    texts: List[str] = Field(..., min_length=1, description="List of input texts")


class ExtractResponse(BaseModel):
    extraction_id: int
    created_at: str
    cleaned_text: str
    entities: Dict[str, List[str]]
    confidence: Dict[str, float]


class BatchExtractResponse(BaseModel):
    count: int
    results: List[ExtractResponse]


class RecordResponse(ExtractResponse):
    source_type: str
    source_name: str | None
    raw_text: str
