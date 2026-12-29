from fastapi import HTTPException
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.exc import SQLAlchemyError

from app.models.diagnosis import Diagnosis
from app.models.crop import Crop
from app.services.storage_service import get_owned_image_path


def create_diagnosis(
    db: Session,
    user_id: int,
    crop_id: int,
    image_id: str
) -> Diagnosis:

    # Validate the selected crop

    crop = db.query(Crop).filter(
        Crop.id == crop_id,
        Crop.is_active.is_(True)
    ).first()

    if crop is None:
        raise HTTPException(
            status_code=404,
            detail="Crop not found or inactive."
        )

    # Validate image ownership

    image_path = get_owned_image_path(
        image_id,
        user_id
    )

    if not image_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Uploaded image not found."
        )

    # Create a pending diagnosis

    diagnosis = Diagnosis(
        user_id=user_id,
        crop_id=crop_id,
        image_path=image_id,
        status="pending",
        disease_status="pending",
        pest_status="pending"
    )

    try:

        db.add(diagnosis)
        db.commit()
        db.refresh(diagnosis)

        return diagnosis

    except SQLAlchemyError:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to create diagnosis."
        )


def get_diagnosis_by_id(
    db: Session,
    diagnosis_id: int,
    user_id: int
) -> Diagnosis:

    diagnosis = db.query(Diagnosis).options(
        selectinload(Diagnosis.crop),
        selectinload(Diagnosis.disease_predictions),
        selectinload(Diagnosis.pest_detections)
    ).filter(
        Diagnosis.id == diagnosis_id,
        Diagnosis.user_id == user_id
    ).first()

    if diagnosis is None:
        raise HTTPException(
            status_code=404,
            detail="Diagnosis not found."
        )

    return diagnosis


def get_user_diagnoses(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 20
) -> list[Diagnosis]:

    if skip < 0 or limit < 1 or limit > 100:
        raise HTTPException(
            status_code=422,
            detail="Invalid pagination parameters."
        )

    return db.query(Diagnosis).options(
        selectinload(Diagnosis.crop),
        selectinload(Diagnosis.disease_predictions),
        selectinload(Diagnosis.pest_detections)
    ).filter(
        Diagnosis.user_id == user_id
    ).order_by(
        Diagnosis.created_at.desc(),
        Diagnosis.id.desc()
    ).offset(skip).limit(limit).all()


def count_user_diagnoses(
    db: Session,
    user_id: int
) -> int:

    return db.query(Diagnosis).filter(
        Diagnosis.user_id == user_id
    ).count()