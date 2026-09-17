from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from uuid import uuid4

from fastapi import FastAPI, File, Form, UploadFile
from pydantic import BaseModel
from sqlalchemy import Column, DateTime, Float, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


# =========================================================
# FASTAPI APPLICATION
# =========================================================

app = FastAPI(
    title="Eco-Link API",
    description="AI-Enabled Smart Waste Management and E-Waste Recycling System",
    version="1.0.0",
)


# =========================================================
# DATABASE CONFIGURATION
# =========================================================

DATABASE_URL = "sqlite:///./eco_link.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()


# =========================================================
# WASTE REPORT DATABASE TABLE
# =========================================================

class WasteReportDB(Base):
    __tablename__ = "waste_reports"

    id = Column(Integer, primary_key=True, index=True)

    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

    image_path = Column(String, nullable=True)
    original_filename = Column(String, nullable=True)

    status = Column(String, default="REPORTED")

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
    )


# Create database tables
Base.metadata.create_all(bind=engine)


# =========================================================
# UPLOAD STORAGE
# =========================================================

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


# =========================================================
# JSON DATA MODEL
# =========================================================

class WasteReport(BaseModel):
    latitude: float
    longitude: float
    image_path: Optional[str] = None


# =========================================================
# HOME
# =========================================================

@app.get("/")
def home():
    return {
        "message": "Eco-Link Backend is running!",
        "status": "success",
    }


# =========================================================
# HEALTH CHECK
# =========================================================

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Eco-Link API",
        "database": "SQLite",
    }


# =========================================================
# CREATE REPORT USING JSON
# =========================================================

@app.post("/reports")
def create_report(report: WasteReport):

    db = SessionLocal()

    try:

        new_report = WasteReportDB(
            latitude=report.latitude,
            longitude=report.longitude,
            image_path=report.image_path,
            status="REPORTED",
        )

        db.add(new_report)
        db.commit()
        db.refresh(new_report)

        return {
            "message": "Waste report created successfully",
            "report": {
                "report_id": new_report.id,
                "latitude": new_report.latitude,
                "longitude": new_report.longitude,
                "image_path": new_report.image_path,
                "status": new_report.status,
                "created_at": new_report.created_at.isoformat(),
            },
        }

    finally:
        db.close()


# =========================================================
# UPLOAD ACTUAL WASTE IMAGE
# =========================================================

@app.post("/reports/upload")
async def upload_waste_report(
    latitude: float = Form(...),
    longitude: float = Form(...),
    image: UploadFile = File(...),
):

    allowed_extensions = {
        ".jpg",
        ".jpeg",
        ".png",
        ".webp",
    }

    original_name = Path(
        image.filename or "waste_image.jpg"
    ).name

    file_extension = Path(
        original_name
    ).suffix.lower()

    if file_extension not in allowed_extensions:

        return {
            "message": "Unsupported image format",
            "allowed_formats": list(allowed_extensions),
        }

    # Generate unique filename
    unique_filename = (
        f"{uuid4().hex}{file_extension}"
    )

    file_path = UPLOAD_DIR / unique_filename

    # Read and save image
    image_data = await image.read()

    file_path.write_bytes(image_data)

    # Save report to database
    db = SessionLocal()

    try:

        new_report = WasteReportDB(
            latitude=latitude,
            longitude=longitude,
            image_path=str(file_path),
            original_filename=original_name,
            status="REPORTED",
        )

        db.add(new_report)
        db.commit()
        db.refresh(new_report)

        return {
            "message": "Waste report with image created successfully",
            "report": {
                "report_id": new_report.id,
                "latitude": new_report.latitude,
                "longitude": new_report.longitude,
                "image_path": str(file_path),
                "original_filename": original_name,
                "status": new_report.status,
                "created_at": new_report.created_at.isoformat(),
            },
        }

    finally:
        db.close()


# =========================================================
# GET ALL REPORTS FROM DATABASE
# =========================================================

@app.get("/reports")
def get_reports():

    db = SessionLocal()

    try:

        reports = (
            db.query(WasteReportDB)
            .order_by(WasteReportDB.id)
            .all()
        )

        return {
            "total_reports": len(reports),
            "reports": [
                {
                    "report_id": report.id,
                    "latitude": report.latitude,
                    "longitude": report.longitude,
                    "image_path": report.image_path,
                    "original_filename": report.original_filename,
                    "status": report.status,
                    "created_at": (
                        report.created_at.isoformat()
                        if report.created_at
                        else None
                    ),
                }
                for report in reports
            ],
        }

    finally:
        db.close()