# backend/models/metadata.py
from pydantic import BaseModel
from typing import List, Any

class VolumeMetadata(BaseModel):
    volume_id: str
    format: str
    dimensions: List[int]
    spacing: List[float]
    origin: List[float] = None
    direction: List[float] = None
    affine: Any = None
    extra: Any = None
