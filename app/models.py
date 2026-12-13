
from pydantic import BaseModel, EmailStr, Field


class Enquiry(BaseModel):
    name: str = Field(..., min_length=2)
    company: str = Field(..., min_length=2)
    email: EmailStr
    requirement: str = Field(..., min_length=5)
    opted_in: bool


class EnquiryResponse(BaseModel):
    message: str
    enquiry_id: int
    status: str
