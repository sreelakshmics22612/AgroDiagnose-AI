
from sqlalchemy import MetaData, Table, select
from sqlalchemy.dialects.postgresql import insert
from app.database import engine


PESTS = [
    (
        "Banana Aphid",
        "വാഴ മുഞ്ഞ",
        "Pentalonia nigronervosa",
        ["Banana"]
    ),
    (
        "Banana Weevil",
        "വാഴ കിഴങ്ങ് വണ്ട്",
        "Cosmopolites sordidus",
        ["Banana"]
    ),
    (
        "Banana Pseudostem Weevil",
        "വാഴ തണ്ട് വണ്ട്",
        "Odoiporus longicollis",
        ["Banana"]
    ),
    (
        "Whitefly",
        "വെള്ളീച്ച",
        "Bemisia tabaci",
        ["Tomato", "Chilli", "Brinjal"]
    ),
    (
        "Cotton Aphid",
        "മുഞ്ഞ",
        "Aphis gossypii",
        ["Tomato", "Chilli", "Brinjal"]
    ),
    (
        "Fruit Borer",
        "കായ്തുരപ്പൻ പുഴു",
        "Helicoverpa armigera",
        ["Tomato", "Chilli", "Brinjal"]
    ),
    (
        "Tomato Leaf Miner",
        "തക്കാളി ഇലതുരപ്പൻ",
        "Tuta absoluta",
        ["Tomato"]
    ),
    (
        "Brown Planthopper",
        "തവിട്ടുനിറമുള്ള ചാഴി",
        "Nilaparvata lugens",
        ["Rice"]
    ),
    (
        "Rhinoceros Beetle",
        "കൊമ്പൻ ചെല്ലി",
        "Oryctes rhinoceros",
        ["Coconut"]
    ),
    (
        "Red Palm Weevil",
        "ചെമ്പൻ ചെല്ലി",
        "Rhynchophorus ferrugineus",
        ["Coconut"]
    ),
    (
        "Shoot and Fruit Borer",
        "തണ്ടും കായും തുരക്കുന്ന പുഴു",
        "Leucinodes orbonalis",
        ["Brinjal"]
    ),
    (
        "Pollu Beetle",
        "പൊള്ളു വണ്ട്",
        "Longitarsus nigripennis",
        ["Black Pepper"]
    )
]


def seed_pests():

    metadata = MetaData()

    crops = Table(
        "crops", metadata,
        autoload_with=engine
    )

    pests = Table(
        "pests", metadata,
        autoload_with=engine
    )

    crop_pests = Table(
        "crop_pests", metadata,
        autoload_with=engine
    )

    inserted = 0
    skipped = 0
    mappings = 0

    with engine.begin() as connection:

        crop_map = {
            row.name_en: row.id
            for row in connection.execute(
                select(crops.c.id, crops.c.name_en)
            )
        }

        for name_en, name_ml, scientific_name, crop_names in PESTS:

            existing_id = connection.execute(
                select(pests.c.id).where(
                    pests.c.scientific_name == scientific_name
                )
            ).scalar_one_or_none()

            if existing_id is None:

                statement = insert(pests).values(
                    name_en=name_en,
                    name_ml=name_ml,
                    scientific_name=scientific_name,
                    description_en=None,
                    description_ml=None,
                    damage_symptoms_en=None,
                    damage_symptoms_ml=None,
                    model_label=None,
                    source_url=None,
                    is_active=False
                ).returning(pests.c.id)

                pest_id = connection.execute(
                    statement
                ).scalar_one()

                inserted += 1

                print(f"Inserted: {name_en}")

            else:

                pest_id = existing_id
                skipped += 1

                print(f"Skipped: {name_en}")

            for crop_name in crop_names:

                crop_id = crop_map.get(crop_name)

                if crop_id is None:
                    raise ValueError(
                        f"Crop not found: {crop_name}"
                    )

                mapping_statement = insert(
                    crop_pests
                ).values(
                    crop_id=crop_id,
                    pest_id=pest_id
                ).on_conflict_do_nothing()

                result = connection.execute(
                    mapping_statement
                )

                mappings += result.rowcount

    print("\nPest seeding completed successfully.")
    print(f"Pests inserted: {inserted}")
    print(f"Pests skipped: {skipped}")
    print(f"New crop-pest mappings: {mappings}")


if __name__ == "__main__":
    seed_pests()
