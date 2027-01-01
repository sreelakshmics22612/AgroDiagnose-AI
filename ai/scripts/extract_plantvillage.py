from pathlib import Path
import zipfile
import shutil
from collections import Counter

AI_ROOT = Path(__file__).resolve().parents[1]

ZIP_PATH = AI_ROOT / "datasets/raw/disease/plantvillage/data.zip"

OUTPUT_DIR = AI_ROOT / "datasets/raw/disease/plantvillage/color"

VALID_EXTENSIONS = {".jpg", ".jpeg", ".png"}

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

class_counts = Counter()

print("Extracting tomato images...")

with zipfile.ZipFile(ZIP_PATH, "r") as archive:
    for entry in archive.infolist():

        parts = entry.filename.split("/")

        if (
            entry.is_dir()
            or len(parts) != 4
            or parts[:2] != ["raw", "color"]
            or not parts[2].startswith("Tomato___")
        ):
            continue

        class_name = parts[2]
        filename = parts[3]

        if Path(filename).suffix.lower() not in VALID_EXTENSIONS:
            continue

        if "\\" in filename or "\\" in class_name:
            continue

        class_dir = OUTPUT_DIR / class_name
        class_dir.mkdir(parents=True, exist_ok=True)

        destination = class_dir / filename

        with archive.open(entry) as source:
            with destination.open("wb") as target:
                shutil.copyfileobj(source, target)

        class_counts[class_name] += 1

print("\nExtraction completed successfully!\n")

for class_name, count in sorted(class_counts.items()):
    print(f"{class_name}: {count} images")

print("\nTotal classes:", len(class_counts))
print("Total images:", sum(class_counts.values()))
print("Dataset location:", OUTPUT_DIR)
