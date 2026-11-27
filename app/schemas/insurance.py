from typing import Annotated, Literal

from pydantic import BaseModel, Field, computed_field, field_validator


Occupation = Literal[
    "retired",
    "freelancer",
    "student",
    "government_job",
    "business_owner",
    "unemployed",
    "private_job",
]

TIER_1_CITIES = {
    "Mumbai", "Delhi", "Bangalore", "Chennai", "Kolkata", "Hyderabad", "Pune"
}
TIER_2_CITIES = {
    "Jaipur", "Chandigarh", "Indore", "Lucknow", "Patna", "Ranchi",
    "Visakhapatnam", "Coimbatore", "Bhopal", "Nagpur", "Vadodara", "Surat",
    "Rajkot", "Jodhpur", "Raipur", "Amritsar", "Varanasi", "Agra", "Dehradun",
    "Mysore", "Jabalpur", "Guwahati", "Thiruvananthapuram", "Ludhiana", "Nashik",
    "Allahabad", "Udaipur", "Aurangabad", "Hubli", "Belgaum", "Salem",
    "Vijayawada", "Tiruchirappalli", "Bhavnagar", "Gwalior", "Dhanbad",
    "Bareilly", "Aligarh", "Gaya", "Kozhikode", "Warangal", "Kolhapur",
    "Bilaspur", "Jalandhar", "Noida", "Guntur", "Asansol", "Siliguri",
}


class InsurancePredictionInput(BaseModel):
    age: Annotated[int, Field(gt=0, lt=120, description="Age in years")]
    weight: Annotated[float, Field(gt=0, description="Weight in kilograms")]
    height: Annotated[float, Field(gt=0, lt=2.5, description="Height in metres")]
    income: Annotated[float, Field(gt=0, description="Annual income in lakhs")]
    smoker: bool
    city: Annotated[str, Field(min_length=1)]
    occupation: Occupation

    @field_validator("city")
    @classmethod
    def normalize_city(cls, value: str) -> str:
        value = value.strip().title()
        if not value:
            raise ValueError("City cannot be blank.")
        return value

    @computed_field
    @property
    def bmi(self) -> float:
        return round(self.weight / (self.height**2), 2)

    @computed_field
    @property
    def lifestyle_risk(self) -> Literal["high", "medium", "low"]:
        # This is a feature-engineering rule from the supplied course project,
        # not a medical assessment.
        if self.smoker and self.bmi > 30:
            return "high"
        if self.smoker and self.bmi > 27:
            return "medium"
        return "low"

    @computed_field
    @property
    def age_group(self) -> Literal["young", "adult", "middle_aged", "senior"]:
        if self.age < 25:
            return "young"
        if self.age < 45:
            return "adult"
        if self.age < 60:
            return "middle_aged"
        return "senior"

    @computed_field
    @property
    def city_tier(self) -> int:
        if self.city in TIER_1_CITIES:
            return 1
        if self.city in TIER_2_CITIES:
            return 2
        return 3


class InsurancePredictionResponse(BaseModel):
    predicted_category: str
    model_version: str
