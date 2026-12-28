from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    ForeignKey,
    Table
)
from sqlalchemy.orm import relationship

from app.database import Base


crop_pests = Table(
    "crop_pests",
    Base.metadata,

    Column(
        "crop_id",
        Integer,
        ForeignKey("crops.id", ondelete="CASCADE"),
        primary_key=True
    ),

    Column(
        "pest_id",
        Integer,
        ForeignKey("pests.id", ondelete="CASCADE"),
        primary_key=True
    )
)


class Pest(Base):

    __tablename__ = "pests"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name_en = Column(
        String(150),
        nullable=False
    )

    name_ml = Column(
        String(150),
        nullable=False
    )

    scientific_name = Column(
        String(200),
        nullable=True
    )

    description_en = Column(Text, nullable=True)

    description_ml = Column(Text, nullable=True)

    damage_symptoms_en = Column(Text, nullable=True)

    damage_symptoms_ml = Column(Text, nullable=True)

    model_label = Column(
        String(200),
        nullable=True,
        unique=True
    )

    source_url = Column(String(1000), nullable=True)

    is_active = Column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true"
    )

    crops = relationship(
        "Crop",
        secondary=crop_pests,
        back_populates="pests"
    )