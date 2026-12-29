from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class ImageQualityResponse(BaseModel):

    blur_score: float
    brightness: float
    contrast: float

    quality_status: Literal[
        "good",
        "acceptable",
        "needs_improvement"
    ]

    is_acceptable: bool

    warnings: list[str] = Field(default_factory=list)


class ImageMetadataResponse(BaseModel):

    original_width: int
    original_height: int

    processed_width: int
    processed_height: int

    original_size_bytes: int
    processed_size_bytes: int

    compression_percentage: float

    format: str


class ImageUploadResponse(BaseModel):

    success: bool
    message: str

    image_id: str | None = None

    status: Literal[
        "ready_for_analysis",
        "needs_improvement"
    ]

    metadata: ImageMetadataResponse

    quality: ImageQualityResponse

    uploaded_at: datetime | None = None


class DiseasePredictionResponse(BaseModel):

    disease_id: int | None = None

    disease_name: str

    model_label: str

    confidence: float = Field(ge=0, le=1)

    pathogen_type: str | None = None

    pathogen_name: str | None = None

    symptoms: str | None = None

    source_url: str | None = None


class BoundingBoxResponse(BaseModel):

    x_min: float = Field(ge=0, le=1)
    y_min: float = Field(ge=0, le=1)
    x_max: float = Field(ge=0, le=1)
    y_max: float = Field(ge=0, le=1)


class PestDetectionResponse(BaseModel):

    pest_id: int | None = None

    pest_name: str

    scientific_name: str | None = None

    confidence: float = Field(ge=0, le=1)

    bounding_box: BoundingBoxResponse

    source_url: str | None = None


class DiagnosisResponse(BaseModel):

    diagnosis_id: int

    crop_id: int

    crop_name: str

    status: Literal[
        "completed",
        "uncertain",
        "needs_improvement",
        "failed"
    ]

    image_id: str

    image_quality: ImageQualityResponse

    disease_prediction: DiseasePredictionResponse | None = None

    alternative_predictions: list[
        DiseasePredictionResponse
    ] = Field(default_factory=list)

    detected_pests: list[
        PestDetectionResponse
    ] = Field(default_factory=list)

    pest_detection_status: Literal[
        "not_run",
        "detected",
        "none_detected",
        "uncertain"
    ] = "not_run"

    heatmap_url: str | None = None

    model_version: str | None = None

    processing_time_ms: float | None = None

    recommendations: list[str] = Field(default_factory=list)

    warnings: list[str] = Field(default_factory=list)

    created_at: datetime

class DiagnosisCreateRequest(BaseModel):
    crop_id: int = Field(gt=0)
    image_id: str = Field(min_length=1, max_length=500)


class DiagnosisRecordResponse(BaseModel):
    diagnosis_id: int
    crop_id: int
    crop_name: str
    image_id: str
    status: str
    disease_status: str
    pest_status: str
    quality_metrics: dict | None = None
    disease_model_version: str | None = None
    pest_model_version: str | None = None
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime
    completed_at: datetime | None = None


class DiagnosisHistoryResponse(BaseModel):
    total: int
    skip: int
    limit: int
    diagnoses: list[DiagnosisRecordResponse]