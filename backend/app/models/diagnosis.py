from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    CheckConstraint,
    func
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship

from app.database import Base


class Diagnosis(Base):

    __tablename__ = "diagnoses"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    crop_id = Column(
        Integer,
        ForeignKey("crops.id"),
        nullable=False,
        index=True
    )

    image_path = Column(
        String(500),
        nullable=False
    )

    status = Column(
        String(30),
        nullable=False,
        default="pending",
        server_default="pending",
        index=True
    )

    quality_metrics = Column(
        JSONB,
        nullable=True
    )

    disease_model_version = Column(
        String(100),
        nullable=True
    )

    pest_model_version = Column(
        String(100),
        nullable=True
    )

    disease_status = Column(
        String(30),
        nullable=False,
        default="pending",
        server_default="pending"
    )

    pest_status = Column(
        String(30),
        nullable=False,
        default="pending",
        server_default="pending"
    )

    error_message = Column(
        Text,
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    completed_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    # Relationships

    user = relationship("User")

    crop = relationship("Crop")

    disease_predictions = relationship(
        "DiseasePrediction",
        back_populates="diagnosis",
        cascade="all, delete-orphan"
    )

    pest_detections = relationship(
        "PestDetection",
        back_populates="diagnosis",
        cascade="all, delete-orphan"
    )

    # Database constraints

    __table_args__ = (
        CheckConstraint(
            "status IN "
            "('pending', 'processing', "
            "'completed', 'partial', 'failed')",
            name="ck_diagnosis_status"
        ),

        CheckConstraint(
            "disease_status IN "
            "('pending', 'processing', "
            "'detected', 'healthy', 'uncertain', "
            "'unsupported', 'failed')",
            name="ck_diagnosis_disease_status"
        ),

        CheckConstraint(
            "pest_status IN "
            "('pending', 'processing', "
            "'detected', 'not_detected', "
            "'uncertain', 'unsupported', 'failed')",
            name="ck_diagnosis_pest_status"
        ),
    )