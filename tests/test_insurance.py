def test_insurance_prediction_builds_model_features(client):
    payload = {
        "age": 32,
        "weight": 80,
        "height": 1.75,
        "income": 12,
        "smoker": True,
        "city": "mumbai",
        "occupation": "private_job",
    }
    response = client.post("/api/insurance/predict", json=payload)
    assert response.status_code == 200
    assert response.json() == {
        "predicted_category": "Medium",
        "model_version": "1.0.0",
    }


def test_invalid_occupation_is_rejected(client):
    payload = {
        "age": 32,
        "weight": 80,
        "height": 1.75,
        "income": 12,
        "smoker": True,
        "city": "mumbai",
        "occupation": "private employee",
    }
    response = client.post("/api/insurance/predict", json=payload)
    assert response.status_code == 422
