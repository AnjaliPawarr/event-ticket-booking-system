from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterRequest(BaseModel):
    # There is no role field, so a client cannot choose one
    email: EmailStr
    password: str = Field(min_length=8)


class UserResponse(BaseModel):
    # Only these fields are ever sent back
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    role: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
