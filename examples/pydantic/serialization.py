"""Examples of converting Pydantic models to dictionaries."""

from pydantic import BaseModel


class Address(BaseModel):
    city: str
    state: str
    pin: int


class Patient(BaseModel):
    name: str
    age: int
    address: Address


if __name__ == "__main__":
    patient = Patient(
        name="Sam",
        age=23,
        address={"city": "Gurugram", "state": "Haryana", "pin": 122001},
    )
    print("Full data:", patient.model_dump())
    print("Without state:", patient.model_dump(exclude={"address": {"state"}}))
