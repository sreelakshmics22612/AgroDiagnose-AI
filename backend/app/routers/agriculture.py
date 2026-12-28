
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db

from app.schemas.agriculture import (
    CropResponse,
    DiseaseResponse,
    PestResponse
)

from app.services.agriculture_service import (
    get_crops,
    get_crop_by_id,
    get_crop_diseases,
    get_crop_pests,
    get_disease_by_id,
    get_pest_by_id
)


router = APIRouter(
    prefix="/api",
    tags=["Agriculture"]
)


# Browse and search crops
@router.get(
    "/crops",
    response_model=list[CropResponse]
)
def list_crops(
    search: Optional[str] = Query(
        default=None,
        max_length=100
    ),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    return get_crops(db, search, skip, limit)


# Get crop details
@router.get(
    "/crops/{crop_id}",
    response_model=CropResponse
)
def crop_details(
    crop_id: int,
    db: Session = Depends(get_db)
):
    return get_crop_by_id(db, crop_id)


# Get diseases associated with a crop
@router.get(
    "/crops/{crop_id}/diseases",
    response_model=list[DiseaseResponse]
)
def crop_diseases(
    crop_id: int,
    db: Session = Depends(get_db)
):
    return get_crop_diseases(db, crop_id)


# Get pests associated with a crop
@router.get(
    "/crops/{crop_id}/pests",
    response_model=list[PestResponse]
)
def crop_pests(
    crop_id: int,
    db: Session = Depends(get_db)
):
    return get_crop_pests(db, crop_id)


# Get disease details
@router.get(
    "/diseases/{disease_id}",
    response_model=DiseaseResponse
)
def disease_details(
    disease_id: int,
    db: Session = Depends(get_db)
):
    return get_disease_by_id(db, disease_id)


# Get pest details
@router.get(
    "/pests/{pest_id}",
    response_model=PestResponse
)
def pest_details(
    pest_id: int,
    db: Session = Depends(get_db)
):
    return get_pest_by_id(db, pest_id)
