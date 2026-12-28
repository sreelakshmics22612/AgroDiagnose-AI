
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class CropResponse(BaseModel):
    id: int
    name_en: str
    name_ml: str
    scientific_name: Optional[str] = None
    description_en: Optional[str] = None
    description_ml: Optional[str] = None
    image_path: Optional[str] = None
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DiseaseResponse(BaseModel):
    id: int
    crop_id: int
    name_en: str
    name_ml: str
    pathogen_type: Optional[str] = None
    pathogen_name: Optional[str] = None
    symptoms_en: Optional[str] = None
    symptoms_ml: Optional[str] = None
    favorable_conditions: Optional[str] = None
    model_label: Optional[str] = None
    source_url: Optional[str] = None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class PestResponse(BaseModel):
    id: int
    name_en: str
    name_ml: str
    scientific_name: Optional[str] = None
    description_en: Optional[str] = None
    description_ml: Optional[str] = None
    damage_symptoms_en: Optional[str] = None
    damage_symptoms_ml: Optional[str] = None
    model_label: Optional[str] = None
    source_url: Optional[str] = None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
