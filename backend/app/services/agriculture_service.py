
from fastapi import HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.models.crop import Crop
from app.models.disease import Disease
from app.models.pest import Pest, crop_pests


# Get all active crops with search and pagination
def get_crops(
    db: Session,
    search: str = None,
    skip: int = 0,
    limit: int = 50
):
    query = db.query(Crop).filter(
        Crop.is_active.is_(True)
    )

    if search and search.strip():
        keyword = f"%{search.strip()}%"

        query = query.filter(
            or_(
                Crop.name_en.ilike(keyword),
                Crop.name_ml.ilike(keyword),
                Crop.scientific_name.ilike(keyword)
            )
        )

    return (
        query.order_by(Crop.name_en)
        .offset(skip)
        .limit(limit)
        .all()
    )


# Get individual crop details
def get_crop_by_id(db: Session, crop_id: int):

    crop = db.query(Crop).filter(
        Crop.id == crop_id,
        Crop.is_active.is_(True)
    ).first()

    if not crop:
        raise HTTPException(
            status_code=404,
            detail="Crop not found"
        )

    return crop


# Get diseases associated with a crop
def get_crop_diseases(db: Session, crop_id: int):

    get_crop_by_id(db, crop_id)

    return db.query(Disease).filter(
        Disease.crop_id == crop_id,
        Disease.is_active.is_(True)
    ).order_by(Disease.name_en).all()


# Get pests associated with a crop
def get_crop_pests(db: Session, crop_id: int):

    get_crop_by_id(db, crop_id)

    return (
        db.query(Pest)
        .join(
            crop_pests,
            Pest.id == crop_pests.c.pest_id
        )
        .filter(
            crop_pests.c.crop_id == crop_id,
            Pest.is_active.is_(True)
        )
        .order_by(Pest.name_en)
        .all()
    )


# Get individual disease details
def get_disease_by_id(db: Session, disease_id: int):

    disease = db.query(Disease).join(
        Crop, Disease.crop_id == Crop.id
    ).filter(
        Disease.id == disease_id,
        Disease.is_active.is_(True),
        Crop.is_active.is_(True)
    ).first()

    if not disease:
        raise HTTPException(
            status_code=404,
            detail="Disease not found"
        )

    return disease


# Get individual pest details
def get_pest_by_id(db: Session, pest_id: int):

    pest = db.query(Pest).filter(
        Pest.id == pest_id,
        Pest.is_active.is_(True)
    ).first()

    if not pest:
        raise HTTPException(
            status_code=404,
            detail="Pest not found"
        )

    return pest
