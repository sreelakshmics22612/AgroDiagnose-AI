from pathlib import Path
from functools import lru_cache
from time import perf_counter

import torch
from torch import nn
from torchvision import models, transforms
from PIL import Image


PROJECT_ROOT = Path(__file__).resolve().parents[3]

MODEL_PATH = (
    PROJECT_ROOT
    / "ai"
    / "models"
    / "tomato"
    / "efficientnet_b0_tomato_best.pth"
)

DEVICE = torch.device("cpu")

# Provisional uncertainty thresholds
CONFIDENCE_THRESHOLD = 0.80
MARGIN_THRESHOLD = 0.15


@lru_cache(maxsize=1)
def load_tomato_model():

    if not MODEL_PATH.is_file():
        raise FileNotFoundError(
            f"Model not found: {MODEL_PATH}"
        )

    checkpoint = torch.load(
        MODEL_PATH,
        map_location=DEVICE,
        weights_only=True
    )

    if checkpoint["architecture"] != "efficientnet_b0":
        raise ValueError("Unsupported model architecture")

    num_classes = checkpoint["num_classes"]

    model = models.efficientnet_b0(
        weights=None
    )

    model.classifier[1] = nn.Linear(
        model.classifier[1].in_features,
        num_classes
    )

    model.load_state_dict(
        checkpoint["model_state_dict"]
    )

    model.to(DEVICE)
    model.eval()

    idx_to_class = {
        int(index): name
        for name, index
        in checkpoint["class_to_idx"].items()
    }

    image_size = checkpoint["image_size"]

    transform = transforms.Compose([
        transforms.Resize(
            (image_size, image_size)
        ),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=checkpoint["normalization_mean"],
            std=checkpoint["normalization_std"]
        )
    ])

    return {
        "model": model,
        "transform": transform,
        "idx_to_class": idx_to_class,
        "model_version": checkpoint["model_version"],
        "num_classes": num_classes
    }


def format_disease_name(model_label: str) -> str:

    name = model_label.split("___", 1)[-1]

    return name.replace("_", " ").strip()


def predict_tomato_disease(
    image_path: str | Path,
    top_k: int = 3
) -> dict:

    start_time = perf_counter()

    bundle = load_tomato_model()

    model = bundle["model"]
    transform = bundle["transform"]
    idx_to_class = bundle["idx_to_class"]

    image_path = Path(image_path)

    if not image_path.is_file():
        raise FileNotFoundError(image_path)

    with Image.open(image_path) as image:

        image = image.convert("RGB")

        input_tensor = transform(image)

    input_tensor = input_tensor.unsqueeze(0).to(DEVICE)

    with torch.inference_mode():

        logits = model(input_tensor)

        probabilities = torch.softmax(
            logits, dim=1
        )[0]

        scores, indices = torch.topk(
            probabilities,
            k=min(max(top_k, 2), bundle["num_classes"])
        )

    top_confidence = float(scores[0].item())

    second_confidence = float(scores[1].item())

    confidence_margin = (
        top_confidence - second_confidence
    )

    is_uncertain = (
        top_confidence < CONFIDENCE_THRESHOLD
        or confidence_margin < MARGIN_THRESHOLD
    )

    predictions = []

    for rank, (score, index) in enumerate(
        zip(scores.tolist(), indices.tolist()),
        start=1
    ):

        model_label = idx_to_class[index]

        is_healthy = (
            model_label.endswith("___healthy")
            and not is_uncertain
        )

        predictions.append({
            "model_label": model_label,
            "predicted_name": format_disease_name(
                model_label
            ),
            "confidence": float(score),
            "rank": rank,
            "is_primary": rank == 1,
            "is_healthy": is_healthy,
            "is_uncertain": is_uncertain
        })

    processing_time_ms = (
        perf_counter() - start_time
    ) * 1000

    return {
        "crop": "Tomato",
        "model_version": bundle["model_version"],
        "status": (
            "uncertain"
            if is_uncertain
            else "completed"
        ),
        "confidence_margin": confidence_margin,
        "primary_prediction": predictions[0],
        "alternative_predictions": predictions[1:],
        "predictions": predictions,
        "processing_time_ms": round(
            processing_time_ms, 2
        )
    }