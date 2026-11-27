from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator, model_validator


Gender = Literal["male", "female", "others"]
BMIStatus = Literal["underweight", "normal", "overweight", "obese"]


class PatientFields(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=80, examples=["Sample Patient"])
    city: str = Field(min_length=1, max_length=80, examples=["Noida"])
    age: int = Field(gt=0, le=120, examples=[28])
    gender: Gender
    height: float = Field(gt=0, lt=2.5, description="Height in metres", examples=[1.70])
    weight: float = Field(gt=0, le=500, description="Weight in kilograms", examples=[68.5])

    @field_validator("name", "city")
    @classmethod
    def reject_blank_text(cls, value: str) -> str:
        if not value:
            raise ValueError("This field cannot be blank.")
        return value

    @field_validator("city")
    @classmethod
    def title_case_city(cls, value: str) -> str:
        return value.title()

    @computed_field
    @property
    def bmi(self) -> float:
        return round(self.weight / (self.height**2), 2)

    @computed_field
    @property
    def bmi_category(self) -> BMIStatus:
        if self.bmi < 18.5:
            return "underweight"
        if self.bmi < 25:
            return "normal"
        if self.bmi < 30:
            return "overweight"
        return "obese"


class PatientCreate(PatientFields):
    id: str = Field(min_length=1, max_length=24, examples=["P006"])


class PatientRecord(PatientFields):
    id: str


class PatientUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=80)
    city: str | None = Field(default=None, min_length=1, max_length=80)
    age: int | None = Field(default=None, gt=0, le=120)
    gender: Gender | None = None
    height: float | None = Field(default=None, gt=0, lt=2.5)
    weight: float | None = Field(default=None, gt=0, le=500)

    @field_validator("name", "city")
    @classmethod
    def reject_blank_optional_text(cls, value: str | None) -> str | None:
        if value is not None and not value:
            raise ValueError("This field cannot be blank.")
        return value

    @field_validator("city")
    @classmethod
    def title_case_optional_city(cls, value: str | None) -> str | None:
        return value.title() if value is not None else None

    @model_validator(mode="after")
    def require_at_least_one_change(self):
        if not self.model_fields_set:
            raise ValueError("Provide at least one field to update.")
        if any(getattr(self, field_name) is None for field_name in self.model_fields_set):
            raise ValueError("Do not send null values. Omit fields you do not want to change.")
        return self
