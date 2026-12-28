from sqlalchemy import MetaData, Table, select
from app.database import engine


CROPS = [
    {
        "name_en": "Banana",
        "name_ml": "വാഴ",
        "scientific_name": "Musa spp.",
        "description_en": "A tropical fruit crop widely cultivated in Kerala.",
        "description_ml": "കേരളത്തിൽ വ്യാപകമായി കൃഷി ചെയ്യുന്ന ഫലവിള.",
        "is_active": True
    },
    {
        "name_en": "Tomato",
        "name_ml": "തക്കാളി",
        "scientific_name": "Solanum lycopersicum",
        "description_en": "A widely cultivated vegetable crop.",
        "description_ml": "വ്യാപകമായി കൃഷി ചെയ്യുന്ന പച്ചക്കറി വിള.",
        "is_active": True
    },
    {
        "name_en": "Rice",
        "name_ml": "നെല്ല്",
        "scientific_name": "Oryza sativa",
        "description_en": "An important cereal and staple food crop.",
        "description_ml": "പ്രധാനപ്പെട്ട ഒരു ഭക്ഷ്യധാന്യ വിള.",
        "is_active": True
    },
    {
        "name_en": "Coconut",
        "name_ml": "തെങ്ങ്",
        "scientific_name": "Cocos nucifera",
        "description_en": "An important plantation crop in Kerala.",
        "description_ml": "കേരളത്തിലെ പ്രധാന തോട്ടവിള.",
        "is_active": True
    },
    {
        "name_en": "Chilli",
        "name_ml": "മുളക്",
        "scientific_name": "Capsicum annuum",
        "description_en": "A vegetable and spice crop.",
        "description_ml": "പച്ചക്കറിയായും സുഗന്ധവ്യഞ്ജനമായും ഉപയോഗിക്കുന്ന വിള.",
        "is_active": True
    },
    {
        "name_en": "Potato",
        "name_ml": "ഉരുളക്കിഴങ്ങ്",
        "scientific_name": "Solanum tuberosum",
        "description_en": "An important tuber crop.",
        "description_ml": "പ്രധാനപ്പെട്ട ഒരു കിഴങ്ങുവിള.",
        "is_active": True
    },
    {
        "name_en": "Black Pepper",
        "name_ml": "കുരുമുളക്",
        "scientific_name": "Piper nigrum",
        "description_en": "An economically important spice crop.",
        "description_ml": "സാമ്പത്തിക പ്രാധാന്യമുള്ള സുഗന്ധവ്യഞ്ജന വിള.",
        "is_active": True
    },
    {
        "name_en": "Brinjal",
        "name_ml": "വഴുതന",
        "scientific_name": "Solanum melongena",
        "description_en": "A commonly cultivated vegetable crop.",
        "description_ml": "സാധാരണയായി കൃഷി ചെയ്യുന്ന പച്ചക്കറി വിള.",
        "is_active": True
    }
]


def seed_crops():

    metadata = MetaData()

    crops_table = Table(
        "crops",
        metadata,
        autoload_with=engine
    )

    inserted = 0
    skipped = 0

    with engine.begin() as connection:

        for crop in CROPS:

            existing = connection.execute(
                select(crops_table.c.id).where(
                    crops_table.c.name_en == crop["name_en"]
                )
            ).first()

            if existing:
                print(f"Skipped: {crop['name_en']}")
                skipped += 1
                continue

            connection.execute(
                crops_table.insert().values(**crop)
            )

            print(f"Inserted: {crop['name_en']}")
            inserted += 1

    print("\nCrop seeding completed successfully.")
    print(f"Inserted: {inserted}")
    print(f"Skipped: {skipped}")


if __name__ == "__main__":
    seed_crops()