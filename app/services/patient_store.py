import json
import os
import tempfile
from pathlib import Path
from threading import RLock
from typing import Any


class PatientStoreError(RuntimeError):
    """Raised when the local JSON patient store cannot be read or written."""


class JsonPatientStore:
    """Small JSON-backed store for local learning and demonstration use."""

    def __init__(self, file_path: Path):
        self.file_path = Path(file_path)
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = RLock()
        if not self.file_path.exists():
            self._write({})

    def _read(self) -> dict[str, dict[str, Any]]:
        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except (OSError, json.JSONDecodeError) as exc:
            raise PatientStoreError("The patient data file could not be read.") from exc
        if not isinstance(data, dict):
            raise PatientStoreError("The patient data file must contain a JSON object.")
        return data

    def _write(self, data: dict[str, dict[str, Any]]) -> None:
        temporary_path = None
        try:
            with tempfile.NamedTemporaryFile(
                "w", encoding="utf-8", dir=self.file_path.parent,
                prefix=f"{self.file_path.name}.", suffix=".tmp", delete=False
            ) as file:
                json.dump(data, file, indent=2, ensure_ascii=False)
                file.write("\n")
                temporary_path = Path(file.name)
            os.replace(temporary_path, self.file_path)
        except OSError as exc:
            if temporary_path and temporary_path.exists():
                temporary_path.unlink(missing_ok=True)
            raise PatientStoreError("The patient data file could not be saved.") from exc

    def list_all(self) -> dict[str, dict[str, Any]]:
        with self._lock:
            return self._read()

    def get(self, patient_id: str) -> dict[str, Any] | None:
        with self._lock:
            return self._read().get(patient_id)

    def create(self, patient_id: str, patient_data: dict[str, Any]) -> bool:
        with self._lock:
            data = self._read()
            if patient_id in data:
                return False
            data[patient_id] = patient_data
            self._write(data)
            return True

    def update(self, patient_id: str, patient_data: dict[str, Any]) -> bool:
        with self._lock:
            data = self._read()
            if patient_id not in data:
                return False
            data[patient_id] = patient_data
            self._write(data)
            return True

    def delete(self, patient_id: str) -> bool:
        with self._lock:
            data = self._read()
            if patient_id not in data:
                return False
            del data[patient_id]
            self._write(data)
            return True
