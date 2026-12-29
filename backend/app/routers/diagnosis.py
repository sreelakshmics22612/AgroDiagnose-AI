from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile
)
from starlette.concurrency import run_in_threadpool

from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.diagnosis import (
    ImageUploadResponse,
    ImageMetadataResponse,
    ImageQualityResponse
)

from app.utils.image_processing import process_image
from app.services.storage_service import save_diagnosis_image


router = APIRouter(
    prefix="/api/diagnosis",
    tags=["Diagnosis"]
)

MAX_FILE_SIZE = 10 * 1024 * 1024

ALLOWED_CONTENT_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp"
}


@router.post(
    "/upload",
    response_model=ImageUploadResponse
)
async def upload_diagnosis_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):

    try:

        # Validate image content type
        if file.content_type not in ALLOWED_CONTENT_TYPES:
            raise HTTPException(
                status_code=415,
                detail="Only JPEG, PNG and WEBP images are supported."
            )

        # Read image with size restriction
        image_bytes = await file.read(MAX_FILE_SIZE + 1)

        if not image_bytes:
            raise HTTPException(
                status_code=400,
                detail="The uploaded image is empty."
            )

        if len(image_bytes) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Image size must not exceed 10 MB."
            )

        # Process image without blocking the event loop
        try:
            result = await run_in_threadpool(
                process_image,
                image_bytes
            )

        except (ValueError, OSError):
            raise HTTPException(
                status_code=400,
                detail="Invalid or unreadable image."
            )

        quality = ImageQualityResponse(
            **result["quality"]
        )

        original_size = result["original_size_bytes"]
        processed_size = result["processed_size_bytes"]

        compression_percentage = round(
            (1 - processed_size / original_size) * 100,
            2
        ) if original_size else 0.0

        metadata = ImageMetadataResponse(
            original_width=result["original_width"],
            original_height=result["original_height"],
            processed_width=result["processed_width"],
            processed_height=result["processed_height"],
            original_size_bytes=original_size,
            processed_size_bytes=processed_size,
            compression_percentage=compression_percentage,
            format=result["format"]
        )

        # Reject poor-quality images before storage
        if not quality.is_acceptable:

            return ImageUploadResponse(
                success=False,
                message="Please capture a clearer image.",
                status="needs_improvement",
                metadata=metadata,
                quality=quality
            )

        # Securely store the processed image
        saved_image = await run_in_threadpool(
            save_diagnosis_image,
            result["image_bytes"],
            current_user.id
        )

        return ImageUploadResponse(
            success=True,
            message="Image uploaded successfully.",
            image_id=saved_image["image_path"],
            status="ready_for_analysis",
            metadata=metadata,
            quality=quality,
            uploaded_at=saved_image["created_at"]
        )

    finally:
        await file.close()