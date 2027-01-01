from pathlib import Path
from collections import Counter
from PIL import Image

AI_ROOT = Path(__file__).resolve().parents[1]

ROOT = AI_ROOT / "datasets/raw/disease/plantvillage"
IMAGE_ROOT = ROOT / "color"
SPLIT_ROOT = ROOT / "splits"

def load_split(filename):
    paths = []

    for line in (SPLIT_ROOT / filename).read_text(
        encoding="utf-8"
    ).splitlines():

        line = line.strip().replace("\\", "/")

        if line.startswith("raw/color/Tomato___"):
            paths.append(line.removeprefix("raw/color/"))

    return paths

train = load_split("color_train.txt")
test = load_split("color_test.txt")

train_set = set(train)
test_set = set(test)

overlap = train_set & test_set

all_images = {
    p.relative_to(IMAGE_ROOT).as_posix()
    for p in IMAGE_ROOT.rglob("*")
    if p.is_file()
    and p.suffix.lower() in {".jpg", ".jpeg", ".png"}
}

missing = (train_set | test_set) - all_images
unassigned = all_images - (train_set | test_set)

print("\nDATASET AUDIT")
print("=" * 65)

print("Extracted images:", len(all_images))
print("Training images:", len(train))
print("Testing images:", len(test))
print("Train-test path overlap:", len(overlap))
print("Duplicate training entries:", len(train) - len(train_set))
print("Duplicate testing entries:", len(test) - len(test_set))
print("Missing images:", len(missing))
print("Unassigned images:", len(unassigned))

train_counts = Counter(p.split("/")[0] for p in train)
test_counts = Counter(p.split("/")[0] for p in test)

print("\nCLASS DISTRIBUTION")
print("=" * 65)

for name in sorted(train_counts.keys() | test_counts.keys()):
    print(
        f"{name}: "
        f"Train={train_counts[name]}, "
        f"Test={test_counts[name]}"
    )

print("\nChecking corrupted images...")

corrupted = []

for index, relative_path in enumerate(sorted(all_images), 1):

    try:
        with Image.open(IMAGE_ROOT / relative_path) as image:
            image.verify()

        with Image.open(IMAGE_ROOT / relative_path) as image:
            image.load()

    except Exception:
        corrupted.append(relative_path)

    if index % 2000 == 0:
        print(f"Checked {index}/{len(all_images)} images")

print("\nCorrupted images:", len(corrupted))

for path in corrupted[:10]:
    print(path)

if overlap or missing or unassigned or corrupted or len(train) != len(train_set) or len(test) != len(test_set):
    print("\nAUDIT STATUS: Issues require review")
else:
    print("\nAUDIT STATUS: Basic checks passed")

