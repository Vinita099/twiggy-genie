
from typing import Literal
from pydantic import (
    BaseModel, EmailStr, Field,
    ConfigDict, field_validator
)


DietType = Literal[
    "veg", "jain", "eggetarian", "nonveg"
]

CityType = Literal[
    "Bengaluru", "Mumbai", "Delhi",
    "Hyderabad", "Chennai", "Pune"
]


class UserProfile(BaseModel):
    city: CityType
    diet: DietType = "veg"
    allergens: list[str] = Field(default_factory=list)
    budget: int = Field(default=500, gt=0)

    @field_validator("allergens")
    @classmethod
    def normalize_allergens(cls, values):
        return sorted({
            value.strip().lower()
            for value in values
            if value.strip()
        })


class UserSignup(UserProfile):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    address: str | None = None

    lat: float | None = Field(default=None, ge=-90, le=90)
    lng: float | None = Field(default=None, ge=-180, le=180)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class EvalProfile(UserProfile):
    pass


class TokenResponse(BaseModel):
    token: str


class UserResponse(UserProfile):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    email: EmailStr
    address: str | None = None
    lat: float | None = None
    lng: float | None = None
