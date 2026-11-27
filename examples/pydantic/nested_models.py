"""A small example of using one Pydantic model inside another."""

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
    print(patient.model_dump())
    print(patient.address.city)
