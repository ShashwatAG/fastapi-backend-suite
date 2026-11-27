import pandas as pd
from fastapi import APIRouter, HTTPException, Request, status

from app.config import MODEL_VERSION
from app.schemas.insurance import InsurancePredictionInput, InsurancePredictionResponse
from app.services.insurance_model import ModelArtifactError, load_model

router = APIRouter(prefix="/api/insurance", tags=["Insurance prediction"])


@router.post("/predict", response_model=InsurancePredictionResponse)
def predict_premium(data: InsurancePredictionInput, request: Request):
    model_loader = request.app.state.model_loader
    try:
        model = model_loader()
    except ModelArtifactError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    # These names and categorical values match the supplied model's expected
    # feature columns. Keep this mapping in sync if the model is retrained.
    model_input = pd.DataFrame(
        [
            {
                "bmi": data.bmi,
                "age_group": data.age_group,
                "lifestyle_risk": data.lifestyle_risk,
                "city_tier": data.city_tier,
                "income_lpa": data.income,
                "occupation": data.occupation,
            }
        ]
    )

    try:
        prediction = model.predict(model_input)[0]
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="The prediction could not be generated. Check the model and input feature mapping.",
        ) from exc

    if hasattr(prediction, "item"):
        prediction = prediction.item()

    return InsurancePredictionResponse(
        predicted_category=str(prediction),
        model_version=MODEL_VERSION,
    )
