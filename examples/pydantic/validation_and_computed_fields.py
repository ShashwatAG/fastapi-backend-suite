"""A small example of field validation and computed fields in Pydantic v2."""

from pydantic import AnyUrl, BaseModel, EmailStr, Field, computed_field, field_validator


class UserProfile(BaseModel):
    name: str = Field(max_length=50)
    email: EmailStr
    website: AnyUrl
    age: int = Field(gt=0, lt=120)
    weight: float = Field(gt=0, description="Weight in kilograms")
    height: float = Field(gt=0, description="Height in metres")

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Name cannot be blank.")
        return value

    @computed_field
    @property
    def bmi(self) -> float:
        return round(self.weight / (self.height**2), 2)


if __name__ == "__main__":
    profile = UserProfile(
        name="Sam",
        email="sam@example.com",
        website="https://example.com",
        age=23,
        weight=68,
        height=1.72,
    )
    print(profile.model_dump())
