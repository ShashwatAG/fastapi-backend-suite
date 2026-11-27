import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.services.patient_store import JsonPatientStore


class FakePredictionModel:
    def predict(self, frame):
        expected = [
            "bmi", "age_group", "lifestyle_risk", "city_tier", "income_lpa", "occupation"
        ]
        assert list(frame.columns) == expected
        return ["Medium"]


@pytest.fixture
def client(tmp_path):
    store = JsonPatientStore(tmp_path / "patients.json")
    application = create_app(patient_store=store, model_loader=lambda: FakePredictionModel())
    with TestClient(application) as test_client:
        yield test_client
