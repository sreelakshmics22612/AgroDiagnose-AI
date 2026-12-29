from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    CheckConstraint,
    func
)
from sqlalchemy.orm import relationship

from app.database import Base


class PestDetection(Base):

    __tablename__ = "pest_detections"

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

    pest_id = Column(
        Integer,
        ForeignKey("pests.id"),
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

    # Normalized bounding box coordinates

    x_min = Column(
        Float,
        nullable=False
    )

    y_min = Column(
        Float,
        nullable=False
    )

    x_max = Column(
        Float,
        nullable=False
    )

    y_max = Column(
        Float,
        nullable=False
    )

    is_uncertain = Column(
        Boolean,
        nullable=False,
        default=False,
        server_default="false"
    )

    annotated_image_path = Column(
        String(500),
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
        back_populates="pest_detections"
    )

    pest = relationship("Pest")

    # Database constraints

    __table_args__ = (
        CheckConstraint(
            "confidence >= 0 AND confidence <= 1",
            name="ck_pest_detection_confidence"
        ),

        CheckConstraint(
            "x_min >= 0 AND x_min <= 1",
            name="ck_pest_detection_x_min"
        ),

        CheckConstraint(
            "y_min >= 0 AND y_min <= 1",
            name="ck_pest_detection_y_min"
        ),

        CheckConstraint(
            "x_max >= 0 AND x_max <= 1",
            name="ck_pest_detection_x_max"
        ),

        CheckConstraint(
            "y_max >= 0 AND y_max <= 1",
            name="ck_pest_detection_y_max"
        ),

        CheckConstraint(
            "x_max > x_min AND y_max > y_min",
            name="ck_pest_detection_bbox"
        ),
    )