from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    Text,
    DateTime,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
    func
)
from sqlalchemy.orm import relationship

from app.database import Base


class DiseasePrediction(Base):

    __tablename__ = "disease_predictions"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    diagnosis_id = Column(
        Integer,
        ForeignKey("diagnoses.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    disease_id = Column(
        Integer,
        ForeignKey("diseases.id"),
        nullable=True,
        index=True
    )

    model_label = Column(
        String(200),
        nullable=False
    )

    predicted_name = Column(
        String(200),
        nullable=False
    )

    confidence = Column(
        Float,
        nullable=False
    )

    rank = Column(
        Integer,
        nullable=False,
        default=1
    )

    is_primary = Column(
        Boolean,
        nullable=False,
        default=False,
        server_default="false"
    )

    is_healthy = Column(
        Boolean,
        nullable=False,
        default=False,
        server_default="false"
    )

    is_uncertain = Column(
        Boolean,
        nullable=False,
        default=False,
        server_default="false"
    )

    gradcam_image_path = Column(
        String(500),
        nullable=True
    )

    explanation = Column(
        Text,
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Relationships

    diagnosis = relationship(
        "Diagnosis",
        back_populates="disease_predictions"
    )

    disease = relationship("Disease")

    # Database constraints

    __table_args__ = (
        CheckConstraint(
            "confidence >= 0 AND confidence <= 1",
            name="ck_disease_prediction_confidence"
        ),

        CheckConstraint(
            "rank >= 1",
            name="ck_disease_prediction_rank"
        ),

        CheckConstraint(
            "NOT (is_healthy AND is_uncertain)",
            name="ck_disease_prediction_health"
        ),

        CheckConstraint(
            "NOT is_primary OR rank = 1",
            name="ck_disease_prediction_primary"
        ),

        UniqueConstraint(
            "diagnosis_id",
            "rank",
            name="uq_disease_prediction_rank"
        ),
    )