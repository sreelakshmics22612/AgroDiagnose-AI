import io
import warnings

import cv2
import numpy as np

from PIL import Image, ImageOps, UnidentifiedImageError
from fastapi import HTTPException


MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_IMAGE_PIXELS = 25_000_000
MIN_IMAGE_SIZE = 224
MAX_IMAGE_DIMENSION = 2048

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}

Image.MAX_IMAGE_PIXELS = MAX_IMAGE_PIXELS


def validate_image(file_bytes: bytes) -> Image.Image:

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="The uploaded image is empty."
        )

    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image size must not exceed 10 MB."
        )

    try:
        with warnings.catch_warnings():
            warnings.simplefilter(
                "error",
                Image.DecompressionBombWarning
            )

            with Image.open(io.BytesIO(file_bytes)) as image:

                if image.format not in ALLOWED_FORMATS:
                    raise HTTPException(
                        status_code=415,
                        detail="Only JPEG, PNG and WebP images are supported."
                    )

                if image.width * image.height > MAX_IMAGE_PIXELS:
                    raise HTTPException(
                        status_code=413,
                        detail="Image resolution is too large."
                    )

                if getattr(image, "is_animated", False):
                    raise HTTPException(
                        status_code=400,
                        detail="Animated images are not supported."
                    )

                image.verify()

            with Image.open(io.BytesIO(file_bytes)) as image:

                image = ImageOps.exif_transpose(image)
                image = image.convert("RGB")

                width, height = image.size

                if width < MIN_IMAGE_SIZE or height < MIN_IMAGE_SIZE:
                    raise HTTPException(
                        status_code=400,
                        detail="Image resolution must be at least 224 x 224 pixels."
                    )

                return image.copy()

    except (
        Image.DecompressionBombError,
        Image.DecompressionBombWarning
    ):
        raise HTTPException(
            status_code=413,
            detail="Image resolution exceeds the safety limit."
        )

    except (UnidentifiedImageError, OSError, ValueError, SyntaxError):
        raise HTTPException(
            status_code=400,
            detail="Invalid or corrupted image."
        )


def assess_image_quality(image: Image.Image) -> dict:

    preview = image.convert("RGB")
    preview.thumbnail((512, 512))

    image_array = np.array(preview)

    gray_image = cv2.cvtColor(
        image_array,
        cv2.COLOR_RGB2GRAY
    )

    blur_score = float(
        cv2.Laplacian(gray_image, cv2.CV_64F).var()
    )

    brightness = float(np.mean(gray_image))
    contrast = float(np.std(gray_image))

    issues = []
    critical_issues = []

    # Blur assessment
    if blur_score < 25:
        critical_issues.append(
            "Image is too blurry. Hold the camera steady."
        )

    elif blur_score < 60:
        issues.append(
            "Image may be slightly blurry."
        )

    # Brightness assessment
    if brightness < 30:
        critical_issues.append(
            "Image is too dark. Move to better lighting."
        )

    elif brightness < 50:
        issues.append(
            "Better lighting is recommended."
        )

    elif brightness > 240:
        critical_issues.append(
            "Image is too bright. Avoid direct glare."
        )

    elif brightness > 220:
        issues.append(
            "Reduce direct sunlight or glare."
        )

    # Contrast assessment
    if contrast < 8:
        critical_issues.append(
            "Very low contrast. Capture the leaf clearly."
        )

    elif contrast < 18:
        issues.append(
            "Image has slightly low contrast."
        )

    all_warnings = critical_issues + issues

    return {
        "blur_score": round(blur_score, 2),
        "brightness": round(brightness, 2),
        "contrast": round(contrast, 2),
        "quality_status": (
            "needs_improvement"
            if all_warnings
            else "good"
        ),
        "is_acceptable": len(critical_issues) == 0,
        "warnings": all_warnings
    }

def optimize_image(image: Image.Image) -> Image.Image:

    optimized = image.copy()

    optimized.thumbnail(
        (MAX_IMAGE_DIMENSION, MAX_IMAGE_DIMENSION),
        Image.Resampling.LANCZOS
    )

    # Create a clean image without original EXIF/GPS metadata
    clean_image = Image.new("RGB", optimized.size)
    clean_image.paste(optimized)

    return clean_image


def compress_image(
    image: Image.Image,
    target_size: int = 300 * 1024
) -> bytes:

    image = image.convert("RGB")

    for quality in (88, 82, 76, 70):

        buffer = io.BytesIO()

        image.save(
            buffer,
            format="JPEG",
            quality=quality,
            optimize=True,
            subsampling=1
        )

        compressed_bytes = buffer.getvalue()

        if len(compressed_bytes) <= target_size:
            return compressed_bytes

    return compressed_bytes

def process_image(file_bytes: bytes) -> dict:

    image = validate_image(file_bytes)

    original_width, original_height = image.size

    quality = assess_image_quality(image)

    optimized_image = optimize_image(image)

    compressed_bytes = compress_image(optimized_image)

    return {
        "image_bytes": compressed_bytes,
        "original_width": original_width,
        "original_height": original_height,
        "processed_width": optimized_image.width,
        "processed_height": optimized_image.height,
        "original_size_bytes": len(file_bytes),
        "processed_size_bytes": len(compressed_bytes),
        "format": "JPEG",
        "quality": quality
    }