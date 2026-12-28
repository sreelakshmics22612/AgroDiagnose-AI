from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    ForeignKey,
    Boolean,
    UniqueConstraint
)
from sqlalchemy.orm import relationship

from app.database import Base


class Disease(Base):

    __tablename__ = "diseases"

    __table_args__ = (
        UniqueConstraint(
            "crop_id",
            "name_en",
            name="uq_crop_disease"
        ),
    )

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    crop_id = Column(
        Integer,
        ForeignKey("crops.id"),
        nullable=False,
        index=True
    )

    name_en = Column(String(150), nullable=False)

    name_ml = Column(String(150), nullable=False)

    pathogen_type = Column(String(50), nullable=True)

    pathogen_name = Column(String(200), nullable=True)

    symptoms_en = Column(Text, nullable=True)

    symptoms_ml = Column(Text, nullable=True)

    favorable_conditions = Column(Text, nullable=True)

    model_label = Column(
        String(200),
        unique=True,
        nullable=True
    )

    source_url = Column(String(1000), nullable=True)

    is_active = Column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true"
    )

    crop = relationship(
        "Crop",
        back_populates="diseases"
    )