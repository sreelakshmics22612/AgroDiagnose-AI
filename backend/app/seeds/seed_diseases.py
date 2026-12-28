
from sqlalchemy import MetaData, Table, select
from sqlalchemy.dialects.postgresql import insert
from app.database import engine


# Initial disease catalogue
DISEASES = [
    # BANANA
    (
        "Banana",
        "Black Sigatoka",
        "കറുത്ത സിഗറ്റോക",
        "Fungal",
        "Pseudocercospora fijiensis"
    ),
    (
        "Banana",
        "Yellow Sigatoka",
        "മഞ്ഞ സിഗറ്റോക",
        "Fungal",
        "Pseudocercospora musae"
    ),
    (
        "Banana",
        "Fusarium Wilt",
        "ഫ്യൂസേറിയം വാട്ടം",
        "Fungal",
        "Fusarium oxysporum f. sp. cubense"
    ),
    (
        "Banana",
        "Bunchy Top",
        "ബഞ്ചി ടോപ്പ് രോഗം",
        "Viral",
        "Banana bunchy top virus"
    ),

    # TOMATO
    (
        "Tomato",
        "Early Blight",
        "ആദ്യകാല ഇലപ്പുള്ളി രോഗം",
        "Fungal",
        "Alternaria solani"
    ),
    (
        "Tomato",
        "Late Blight",
        "വൈകിയുള്ള ഇലപ്പൊള്ളൽ രോഗം",
        "Oomycete",
        "Phytophthora infestans"
    ),
    (
        "Tomato",
        "Bacterial Spot",
        "ബാക്ടീരിയൽ ഇലപ്പുള്ളി",
        "Bacterial",
        "Xanthomonas spp."
    ),
    (
        "Tomato",
        "Leaf Mold",
        "ഇല പൂപ്പൽ രോഗം",
        "Fungal",
        "Passalora fulva"
    ),
    (
        "Tomato",
        "Septoria Leaf Spot",
        "സെപ്റ്റോറിയ ഇലപ്പുള്ളി",
        "Fungal",
        "Septoria lycopersici"
    ),
    (
        "Tomato",
        "Yellow Leaf Curl",
        "മഞ്ഞ ഇലചുരുളൽ രോഗം",
        "Viral",
        "Tomato yellow leaf curl virus"
    ),
    (
        "Tomato",
        "Mosaic Disease",
        "മൊസൈക് രോഗം",
        "Viral",
        "Tomato mosaic virus"
    )
]


def seed_diseases():

    metadata = MetaData()

    crops_table = Table(
        "crops",
        metadata,
        autoload_with=engine
    )

    diseases_table = Table(
        "diseases",
        metadata,
        autoload_with=engine
    )

    inserted = 0
    skipped = 0

    with engine.begin() as connection:

        crop_records = connection.execute(
            select(
                crops_table.c.id,
                crops_table.c.name_en
            )
        ).all()

        crop_map = {
            row.name_en: row.id
            for row in crop_records
        }

        for disease in DISEASES:

            (
                crop_name,
                name_en,
                name_ml,
                pathogen_type,
                pathogen_name
            ) = disease

            crop_id = crop_map.get(crop_name)

            if crop_id is None:
                raise ValueError(
                    f"Crop not found: {crop_name}"
                )

            statement = insert(diseases_table).values(
                crop_id=crop_id,
                name_en=name_en,
                name_ml=name_ml,
                pathogen_type=pathogen_type,
                pathogen_name=pathogen_name,
                symptoms_en=None,
                symptoms_ml=None,
                favorable_conditions=None,
                model_label=None,
                source_url=None,
                is_active=False
            )

            statement = statement.on_conflict_do_nothing(
                index_elements=["crop_id", "name_en"]
            )

            result = connection.execute(statement)

            if result.rowcount == 1:
                inserted += 1
                print(f"Inserted: {crop_name} - {name_en}")

            else:
                skipped += 1
                print(f"Skipped: {crop_name} - {name_en}")

    print("\nDisease seeding completed successfully.")
    print(f"Inserted: {inserted}")
    print(f"Skipped: {skipped}")


if __name__ == "__main__":
    seed_diseases()
