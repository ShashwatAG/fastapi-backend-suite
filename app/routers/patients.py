from typing import Literal

from fastapi import APIRouter, HTTPException, Request, status

from app.schemas.patients import PatientCreate, PatientRecord, PatientUpdate
from app.services.patient_store import JsonPatientStore, PatientStoreError

router = APIRouter(prefix="/api/patients", tags=["Patients"])


def get_store(request: Request) -> JsonPatientStore:
    return request.app.state.patient_store


def to_record(patient_id: str, payload: dict) -> PatientRecord:
    return PatientRecord(id=patient_id, **payload)


@router.get("", response_model=list[PatientRecord])
def list_patients(request: Request):
    try:
        stored = get_store(request).list_all()
        return [to_record(patient_id, details) for patient_id, details in stored.items()]
    except PatientStoreError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.post("", response_model=PatientRecord, status_code=status.HTTP_201_CREATED)
def create_patient(patient: PatientCreate, request: Request):
    payload = patient.model_dump(exclude={"id", "bmi", "bmi_category"})
    try:
        created = get_store(request).create(patient.id, payload)
    except PatientStoreError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    if not created:
        raise HTTPException(status_code=409, detail="A patient with this ID already exists.")
    return to_record(patient.id, payload)


@router.get("/sort", response_model=list[PatientRecord])
def sort_patients(
    request: Request,
    sort_by: Literal["height", "weight", "bmi"],
    order: Literal["asc", "desc"] = "asc",
):
    try:
        stored = get_store(request).list_all()
    except PatientStoreError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    records = [to_record(patient_id, details) for patient_id, details in stored.items()]
    return sorted(records, key=lambda patient: getattr(patient, sort_by), reverse=order == "desc")


@router.get("/{patient_id}", response_model=PatientRecord)
def view_patient(patient_id: str, request: Request):
    try:
        patient = get_store(request).get(patient_id)
    except PatientStoreError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    if patient is None:
        raise HTTPException(status_code=404, detail="Patient not found.")
    return to_record(patient_id, patient)


@router.patch("/{patient_id}", response_model=PatientRecord)
def update_patient(patient_id: str, changes: PatientUpdate, request: Request):
    store = get_store(request)
    try:
        existing = store.get(patient_id)
        if existing is None:
            raise HTTPException(status_code=404, detail="Patient not found.")
        updated = {**existing, **changes.model_dump(exclude_unset=True)}
        # Revalidate the complete record so computed BMI data always matches
        # the updated height and weight.
        validated = PatientRecord(id=patient_id, **updated)
        payload = validated.model_dump(exclude={"id", "bmi", "bmi_category"})
        store.update(patient_id, payload)
        return validated
    except PatientStoreError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_patient(patient_id: str, request: Request):
    try:
        deleted = get_store(request).delete(patient_id)
    except PatientStoreError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    if not deleted:
        raise HTTPException(status_code=404, detail="Patient not found.")
    return None
