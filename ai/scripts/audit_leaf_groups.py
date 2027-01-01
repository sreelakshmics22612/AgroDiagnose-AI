
import json
from pathlib import Path
from collections import Counter, defaultdict

BASE_DIR = Path(__file__).resolve().parents[1]

DATASET_DIR = (
    BASE_DIR / "datasets/raw/disease/plantvillage"
)

LEAF_MAP_PATH = DATASET_DIR / "leaf_grouping/leaf-map.json"

with open(LEAF_MAP_PATH, encoding="utf-8-sig") as file:
    raw_leaf_map = json.load(file)


def normalize(value):
    return " ".join(value.strip().casefold().split())


leaf_map = {
    normalize(key): values
    for key, values in raw_leaf_map.items()
}


def read_split(filename):
    path = DATASET_DIR / "splits" / filename

    return [
        line.strip()
        for line in path.read_text(
            encoding="utf-8-sig"
        ).splitlines()
        if line.strip().startswith("raw/color/Tomato___")
    ]


def find_leaf_group(image_path):

    path = Path(image_path)

    class_name = path.parent.name

    # Remove the UUID prefix from the filename
    original_name = path.stem.split("___", 1)[-1]

    candidates = leaf_map.get(
        normalize(original_name), []
    )

    matching_groups = [
        group for group in candidates
        if group.startswith(class_name + ":::")
    ]

    if len(set(matching_groups)) == 1:
        return matching_groups[0]

    return None


train_images = read_split("color_train.txt")
test_images = read_split("color_test.txt")

split_groups = defaultdict(set)
unmatched = []
class_counts = Counter()

for split_name, images in [
    ("train", train_images),
    ("test", test_images)
]:

    for image_path in images:

        group = find_leaf_group(image_path)

        if group is None:
            unmatched.append((split_name, image_path))
        else:
            split_groups[split_name].add(group)
            class_counts[Path(image_path).parent.name] += 1


overlap = (
    split_groups["train"] &
    split_groups["test"]
)

total = len(train_images) + len(test_images)
matched = total - len(unmatched)

print("\n========== LEAF GROUP AUDIT ==========")

print("Training images:", len(train_images))
print("Testing images:", len(test_images))
print("Total images:", total)

print("\nMatched images:", matched)
print("Unmatched images:", len(unmatched))

print(
    "Mapping coverage:",
    round(matched / total * 100, 2) if total else 0,
    "%"
)

print("\nUnique training leaf groups:",
      len(split_groups["train"]))

print("Unique testing leaf groups:",
      len(split_groups["test"]))

print("Overlapping known leaf groups:", len(overlap))

print("\n========== CLASS COVERAGE ==========")

for class_name, count in sorted(class_counts.items()):
    print(f"{class_name}: {count}")

if unmatched:
    print("\nFirst 10 unmatched images:")

    for item in unmatched[:10]:
        print(item)

if overlap:
    print("\nWARNING: Leaf group leakage detected!")

    for group in sorted(overlap)[:10]:
        print(group)

elif unmatched:
    print("\nNo overlap among matched leaf groups.")
    print("Unmatched images require further inspection.")

else:
    print("\nAll images mapped without leaf-group overlap.")

print("\n========== AUDIT COMPLETED ==========")
