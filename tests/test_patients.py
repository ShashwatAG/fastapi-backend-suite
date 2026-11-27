def sample_patient(patient_id="P100"):
    return {
        "id": patient_id,
        "name": "Test Patient",
        "city": "noida",
        "age": 28,
        "gender": "others",
        "height": 1.7,
        "weight": 68.5,
    }


def test_create_patient_returns_computed_bmi(client):
    response = client.post("/api/patients", json=sample_patient())
    assert response.status_code == 201
    body = response.json()
    assert body["city"] == "Noida"
    assert body["bmi"] == 23.7
    assert body["bmi_category"] == "normal"


def test_duplicate_patient_id_is_rejected(client):
    client.post("/api/patients", json=sample_patient())
    response = client.post("/api/patients", json=sample_patient())
    assert response.status_code == 409


def test_get_missing_patient_returns_404(client):
    response = client.get("/api/patients/UNKNOWN")
    assert response.status_code == 404


def test_patch_patient_recalculates_bmi(client):
    client.post("/api/patients", json=sample_patient())
    response = client.patch("/api/patients/P100", json={"weight": 90})
    assert response.status_code == 200
    assert response.json()["bmi"] == 31.14
    assert response.json()["bmi_category"] == "obese"


def test_delete_patient(client):
    client.post("/api/patients", json=sample_patient())
    response = client.delete("/api/patients/P100")
    assert response.status_code == 204
    assert client.get("/api/patients/P100").status_code == 404


def test_sort_patients_by_bmi(client):
    client.post("/api/patients", json=sample_patient("P100"))
    second = sample_patient("P101")
    second["weight"] = 90
    client.post("/api/patients", json=second)
    response = client.get("/api/patients/sort", params={"sort_by": "bmi", "order": "desc"})
    assert response.status_code == 200
    assert response.json()[0]["id"] == "P101"


def test_invalid_height_is_rejected(client):
    payload = sample_patient()
    payload["height"] = 0
    response = client.post("/api/patients", json=payload)
    assert response.status_code == 422
