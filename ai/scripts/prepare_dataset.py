import json
import hashlib
from pathlib import Path
from collections import defaultdict

import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold


BASE_DIR = Path(__file__).resolve().parents[1]

DATASET_DIR = (
    BASE_DIR / "datasets/raw/disease/plantvillage"
)

OUTPUT_DIR = (
    BASE_DIR / "datasets/processed/tomato"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

SEED = 42


def normalize(value):
    return " ".join(value.strip().casefold().split())


# Load leaf grouping information
with open(
    DATASET_DIR / "leaf_grouping/leaf-map.json",
    encoding="utf-8-sig"
) as file:
    raw_map = json.load(file)


leaf_map = defaultdict(set)

for key, values in raw_map.items():
    leaf_map[normalize(key)].update(values)


def get_leaf_group(relative_path, class_name):

    original_name = Path(relative_path).stem.split(
        "___", 1
    )[-1]

    key = normalize(original_name)

    candidates = set(leaf_map.get(key, set()))

    matches = {
        group for group in candidates
        if group.startswith(class_name + ":::")
    }

    if len(matches) == 1:
        return next(iter(matches)), True

    return "unknown::" + relative_path, False


def load_split(filename, split_name):

    split_path = DATASET_DIR / "splits" / filename

    records = []

    for line in split_path.read_text(
        encoding="utf-8-sig"
    ).splitlines():

        line = line.strip()

        if not line.startswith("raw/color/Tomato___"):
            continue

        relative_path = line.removeprefix("raw/")
        image_path = DATASET_DIR / relative_path

        if not image_path.is_file():
            raise FileNotFoundError(image_path)

        class_name = image_path.parent.name

        group, mapped = get_leaf_group(
            relative_path, class_name
        )

        records.append({
            "image_path": relative_path,
            "class_name": class_name,
            "leaf_group": group,
            "group_mapped": mapped,
            "official_split": split_name
        })

    return pd.DataFrame(records)


print("Loading official dataset splits...")

official_train = load_split(
    "color_train.txt", "train"
)

test_df = load_split(
    "color_test.txt", "test"
)

all_df = pd.concat(
    [official_train, test_df],
    ignore_index=True
)

assert len(all_df) == 18160
assert all_df["image_path"].is_unique

classes = sorted(all_df["class_name"].unique())

class_to_idx = {
    name: index
    for index, name in enumerate(classes)
}

assert len(classes) == 10


# Check official leaf group separation
official_overlap = (
    set(official_train["leaf_group"])
    & set(test_df["leaf_group"])
)

if official_overlap:
    raise RuntimeError(
        f"Official group overlap: {len(official_overlap)}"
    )


# Create training and validation splits
splitter = StratifiedGroupKFold(
    n_splits=8,
    shuffle=True,
    random_state=SEED
)

train_idx, val_idx = next(
    splitter.split(
        official_train,
        official_train["class_name"],
        groups=official_train["leaf_group"]
    )
)

train_df = official_train.iloc[train_idx].copy()
val_df = official_train.iloc[val_idx].copy()
test_df = test_df.copy()


datasets = {
    "train": train_df,
    "val": val_df,
    "test": test_df
}


def check_group_separation(datasets):

    for first, second in [
        ("train", "val"),
        ("train", "test"),
        ("val", "test")
    ]:

        overlap = (
            set(datasets[first]["leaf_group"])
            & set(datasets[second]["leaf_group"])
        )

        if overlap:
            raise RuntimeError(
                f"Group leakage: {first} / {second}"
            )


print("\nChecking group separation...")

check_group_separation(datasets)


# Calculate exact image hashes
print("\nCalculating image hashes...")

image_hashes = {}

for split_name, dataframe in datasets.items():

    for relative_path in dataframe["image_path"]:

        image_path = DATASET_DIR / relative_path

        image_hashes[relative_path] = hashlib.sha256(
            image_path.read_bytes()
        ).hexdigest()

    print(
        f"{split_name}: checked {len(dataframe)} images"
    )


# Remove cross-split duplicates
# Priority: test > validation > training

print("\nResolving cross-split duplicates...")

hash_owners = {}
removed_duplicates = []

for split_name in ["test", "val", "train"]:

    dataframe = datasets[split_name]

    keep_indices = []

    for index, row in dataframe.iterrows():

        relative_path = row["image_path"]
        digest = image_hashes[relative_path]

        previous = hash_owners.get(digest)

        if previous and previous["split"] != split_name:

            if previous["class_name"] != row["class_name"]:
                raise RuntimeError(
                    f"Conflicting labels for duplicate: "
                    f"{relative_path}"
                )

            removed_duplicates.append({
                "kept_split": previous["split"],
                "kept_image": previous["image_path"],
                "removed_split": split_name,
                "removed_image": relative_path,
                "class_name": row["class_name"],
                "sha256": digest
            })

            continue

        if previous is None:

            hash_owners[digest] = {
                "split": split_name,
                "image_path": relative_path,
                "class_name": row["class_name"]
            }

        keep_indices.append(index)

    datasets[split_name] = dataframe.loc[
        keep_indices
    ].copy().reset_index(drop=True)


duplicate_columns = [
    "kept_split",
    "kept_image",
    "removed_split",
    "removed_image",
    "class_name",
    "sha256"
]

pd.DataFrame(
    removed_duplicates,
    columns=duplicate_columns
).to_csv(
    OUTPUT_DIR / "duplicate_resolution.csv",
    index=False
)

print(
    "Cross-split duplicate images excluded:",
    len(removed_duplicates)
)


# Final integrity verification
print("\nRunning final integrity checks...")

check_group_separation(datasets)

split_hashes = {
    split_name: {
        image_hashes[path]
        for path in dataframe["image_path"]
    }
    for split_name, dataframe in datasets.items()
}


for first, second in [
    ("train", "val"),
    ("train", "test"),
    ("val", "test")
]:

    overlap = (
        split_hashes[first]
        & split_hashes[second]
    )

    if overlap:
        raise RuntimeError(
            f"Duplicate leakage: {first} / {second}"
        )


final_df = pd.concat(
    datasets.values(),
    ignore_index=True
)

assert final_df["image_path"].is_unique

assert (
    len(final_df) + len(removed_duplicates)
    == len(all_df)
)


# Check all classes before exporting
for split_name, dataframe in datasets.items():

    if set(dataframe["class_name"]) != set(classes):

        raise RuntimeError(
            f"Missing classes in {split_name}"
        )


# Export dataset manifests
print("\nSaving dataset manifests...")

for split_name, dataframe in datasets.items():

    dataframe["label"] = dataframe[
        "class_name"
    ].map(class_to_idx)

    dataframe.to_csv(
        OUTPUT_DIR / f"{split_name}.csv",
        index=False
    )


with open(
    OUTPUT_DIR / "class_to_idx.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(class_to_idx, file, indent=4)


# Dataset summary
print("\n========== DATASET SUMMARY ==========")

for split_name, dataframe in datasets.items():

    percentage = (
        len(dataframe) / len(final_df) * 100
    )

    print(
        f"{split_name}: {len(dataframe)} images "
        f"({percentage:.2f}%)"
    )


# Class distribution
print("\n========== CLASS DISTRIBUTION ==========")

distribution = pd.DataFrame({
    name: dataframe["class_name"].value_counts()
    for name, dataframe in datasets.items()
}).fillna(0).astype(int)

print(distribution.to_string())

distribution.to_csv(
    OUTPUT_DIR / "class_distribution.csv"
)


# Final report
integrity_report = {
    "original_images": len(all_df),
    "final_images": len(final_df),
    "excluded_duplicates": len(removed_duplicates),
    "total_classes": len(classes),
    "train_images": len(datasets["train"]),
    "validation_images": len(datasets["val"]),
    "test_images": len(datasets["test"]),
    "mapped_images": int(
        final_df["group_mapped"].sum()
    ),
    "unmapped_images": int(
        (~final_df["group_mapped"]).sum()
    ),
    "known_group_leakage": 0,
    "exact_cross_split_duplicates": 0,
    "seed": SEED
}

with open(
    OUTPUT_DIR / "integrity_report.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(integrity_report, file, indent=4)


print("\n========== INTEGRITY REPORT ==========")

for key, value in integrity_report.items():
    print(f"{key}: {value}")

print(
    "\nNote: Unmapped leaf groups may still contain "
    "unverified relationships between images."
)

print("\nOutput directory:", OUTPUT_DIR)

print("\nDATASET PREPARATION COMPLETED")