from fastapi import FastAPI

from app.config import MODEL_PATH, PATIENTS_FILE
from app.routers.insurance import router as insurance_router
from app.routers.patients import router as patients_router
from app.services.insurance_model import load_model
from app.services.patient_store import JsonPatientStore


def create_app(patient_store=None, model_loader=None) -> FastAPI:
    application = FastAPI(
        title="FastAPI Backend APIs",
        description=(
            "Patient record management and an ML-backed insurance premium "
            "category prediction endpoint."
        ),
        version="1.0.0",
    )
    application.state.patient_store = patient_store or JsonPatientStore(PATIENTS_FILE)
    application.state.model_loader = model_loader or load_model

    application.include_router(patients_router)
    application.include_router(insurance_router)

    @application.get("/", tags=["General"])
    def home():
        return {
            "message": "FastAPI Backend APIs",
            "docs": "/docs",
            "available_apis": ["patient management", "insurance premium prediction"],
        }

    @application.get("/health", tags=["General"])
    def health_check():
        return {
            "status": "ok",
            "patient_store_configured": True,
            "model_artifact_available": MODEL_PATH.is_file(),
        }

    return application


app = create_app()
