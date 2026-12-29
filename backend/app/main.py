
from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.database import engine
from app.routers.agriculture import router as agriculture_router
from app.routers.diagnosis import router as diagnosis_router
from app.routers.auth import router as auth_router
app = FastAPI(
    title="AgroDiagnose AI",
    description=(
        "AI-powered plant disease diagnosis, pest identification "
        "and intelligent treatment recommendation system."
    ),
    version="1.0.0"
)

# Register authentication router
app.include_router(auth_router)
app.include_router(agriculture_router)
app.include_router(diagnosis_router)

@app.get("/", tags=["System"])
def home():
    return {
        "message": "Welcome to AgroDiagnose AI",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/api/health", tags=["System"])
def health_check():
    return {
        "status": "healthy",
        "service": "AgroDiagnose AI Backend"
    }


@app.get("/api/database/health", tags=["Database"])
def database_health():
    try:
        with engine.connect() as connection:
            database_name = connection.execute(
                text("SELECT current_database()")
            ).scalar()

        return {
            "status": "connected",
            "database": database_name,
            "message": "PostgreSQL connection successful"
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )
