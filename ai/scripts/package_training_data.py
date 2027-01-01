import zipfile
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]

DATASET_DIR = (
    BASE_DIR / "datasets/raw/disease/plantvillage"
)

MANIFEST_DIR = (
    BASE_DIR / "datasets/processed/tomato"
)

OUTPUT_FILE = (
    BASE_DIR / "datasets/tomato_training_data.zip"
)

image_paths = set()

for split in ["train", "val", "test"]:

    dataframe = pd.read_csv(
        MANIFEST_DIR / f"{split}.csv"
    )

    image_paths.update(dataframe["image_path"])

print("Total images to package:", len(image_paths))

print("\nCreating training dataset ZIP...")

with zipfile.ZipFile(
    OUTPUT_FILE,
    mode="w",
    compression=zipfile.ZIP_STORED
) as archive:

    for index, relative_path in enumerate(
        sorted(image_paths), start=1
    ):

        image_path = DATASET_DIR / relative_path

        if not image_path.is_file():
            raise FileNotFoundError(image_path)

        archive.write(
            image_path,
            arcname=f"images/{relative_path}"
        )

        if index % 2000 == 0:
            print(
                f"Packaged {index}/{len(image_paths)} images"
            )

    for filename in [
        "train.csv",
        "val.csv",
        "test.csv",
        "class_to_idx.json",
        "class_distribution.csv",
        "integrity_report.json",
        "duplicate_resolution.csv"
    ]:

        archive.write(
            MANIFEST_DIR / filename,
            arcname=f"manifests/{filename}"
        )


size_mb = OUTPUT_FILE.stat().st_size / (1024 ** 2)

print("\nPACKAGING COMPLETED")
print("Total images:", len(image_paths))
print(f"ZIP size: {size_mb:.2f} MB")
print("Location:", OUTPUT_FILE)