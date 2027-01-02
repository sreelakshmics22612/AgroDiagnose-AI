import sys
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1])
)

import app.models

from app.database import SessionLocal
from app.models.crop import Crop
from app.models.disease import Disease
from app.services.disease_prediction_service import (
    load_tomato_model
)


DISEASE_MAPPING = {
    "Bacterial Spot": "Tomato___Bacterial_spot",
    "Early Blight": "Tomato___Early_blight",
    "Late Blight": "Tomato___Late_blight",
    "Leaf Mold": "Tomato___Leaf_Mold",
    "Septoria Leaf Spot": "Tomato___Septoria_leaf_spot",
    "Yellow Leaf Curl": "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
    "Mosaic Disease": "Tomato___Tomato_mosaic_virus",
    "Target Spot": "Tomato___Target_Spot"
}


def map_tomato_diseases():

    db = SessionLocal()

    try:
        crop = db.query(Crop).filter(
            Crop.name_en == "Tomato",
            Crop.is_active.is_(True)
        ).one_or_none()

        if crop is None:
            raise ValueError("Tomato crop not found.")

        print("Tomato crop ID:", crop.id)

        checkpoint_path = (
            Path(__file__).resolve().parents[2]
            / "ai/models/tomato"
            / "efficientnet_b0_tomato_best.pth"
        )

        import torch

        checkpoint = torch.load(
            checkpoint_path,
            map_location="cpu",
            weights_only=True
        )

        valid_labels = checkpoint["class_to_idx"]

        for disease_name, model_label in DISEASE_MAPPING.items():

            if model_label not in valid_labels:
                raise ValueError(
                    f"Invalid model label: {model_label}"
                )

            disease = db.query(Disease).filter(
                Disease.crop_id == crop.id,
                Disease.name_en == disease_name
            ).one_or_none()

            if disease is None:

                if disease_name != "Target Spot":
                    raise ValueError(
                        f"Missing disease: {disease_name}"
                    )

                disease = Disease(
                    crop_id=crop.id,
                    name_en="Target Spot",
                    name_ml="ടാർഗറ്റ് സ്പോട്ട്",
                    pathogen_type="Fungal",
                    pathogen_name="Corynespora cassiicola",
                    model_label=model_label,
                    is_active=True
                )

                db.add(disease)

                print("Created:", disease_name)

            else:

                disease.model_label = model_label

                print("Mapped:", disease_name)

        db.commit()

        print("\nMapping completed successfully.")

        diseases = db.query(Disease).filter(
            Disease.crop_id == crop.id
        ).order_by(Disease.id).all()

        print("\nFINAL TOMATO DISEASE MAPPING")
        print("=" * 65)

        for disease in diseases:
            print(
                disease.id,
                disease.name_en,
                "->",
                disease.model_label
            )

    except Exception as error:

        db.rollback()

        print("Mapping failed:", error)
        raise

    finally:

        db.close()


if __name__ == "__main__":
    map_tomato_diseases()