from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    DateTime,
    func
)
from sqlalchemy.orm import relationship

from app.database import Base


class Crop(Base):

    __tablename__ = "crops"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name_en = Column(
        String(100),
        nullable=False,
        unique=True
    )

    name_ml = Column(
        String(100),
        nullable=False
    )

    scientific_name = Column(
        String(150),
        nullable=True
    )

    description_en = Column(Text, nullable=True)

    description_ml = Column(Text, nullable=True)

    image_path = Column(String(500), nullable=True)

    is_active = Column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true"
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    diseases = relationship(
        "Disease",
        back_populates="crop"
    )

    pests = relationship(
        "Pest",
        secondary="crop_pests",
        back_populates="crops"
    )