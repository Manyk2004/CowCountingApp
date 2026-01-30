from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class DetectionRequest(BaseModel):
    """Модель запроса на детекцию"""
    image_url: Optional[str] = None  # Для загрузки по URL (опционально)
    confidence: float = 0.25

class BoundingBox(BaseModel):
    """Модель bounding box"""
    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float
    width: float
    height: float

class DetectionResult(BaseModel):
    """Модель результата детекции"""
    filename: str
    timestamp: str
    total_objects: int
    cow_count: int
    confidence_threshold: float
    bounding_boxes: List[BoundingBox]
    average_confidence: Optional[float] = None
    original_image_path: str
    processed_image_path: str

class HistoryEntry(BaseModel):
    """Запись в истории"""
    id: str
    request_time: str
    filename: str
    cow_count: int
    confidence_threshold: float
    processing_time: float
    result_path: str