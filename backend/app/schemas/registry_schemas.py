"""
Civil Registry CRUD request and response schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime


class SpouseInfo(BaseModel):
    national_id: str = Field(..., min_length=5, max_length=50)
    full_name: str = Field(..., min_length=2, max_length=200)
    date_of_birth: Optional[date] = None
    suffix: Optional[str] = Field(None, max_length=20, description="e.g. Jr., Sr., II")


class ChildInfo(BaseModel):
    national_id: str = Field(..., min_length=5, max_length=50)
    full_name: str = Field(..., min_length=2, max_length=200)
    date_of_birth: Optional[date] = None


class CitizenCreateRequest(BaseModel):
    """Request schema for adding a new citizen to the civil registry"""
    national_id: str = Field(..., min_length=5, max_length=50, description="National ID number")
    full_name: str = Field(..., min_length=2, max_length=200, description="Full legal name")
    date_of_birth: date = Field(..., description="Date of birth")
    gender: Optional[str] = Field(None, description="Gender (Male/Female/Other)")
    place_of_birth: Optional[str] = Field(None, max_length=200, description="Place of birth")
    address: Optional[str] = Field(None, max_length=500, description="Current address")
    phone_number: Optional[str] = Field(None, max_length=20, description="Phone number")
    marital_status: Optional[str] = Field(
        None, description="Marital status: single, married, widowed, divorced"
    )
    spouse: Optional[SpouseInfo] = Field(None, description="Spouse details (if married)")
    children: Optional[List[ChildInfo]] = Field(
        default_factory=list, description="List of children"
    )


class CitizenUpdateRequest(BaseModel):
    """Request schema for updating a citizen record"""
    full_name: Optional[str] = Field(None, min_length=2, max_length=200)
    gender: Optional[str] = None
    place_of_birth: Optional[str] = Field(None, max_length=200)
    address: Optional[str] = Field(None, max_length=500)
    phone_number: Optional[str] = Field(None, max_length=20)
    is_deceased: Optional[bool] = None
    date_of_death: Optional[date] = None
    cause_of_death: Optional[str] = Field(None, max_length=500)
    marital_status: Optional[str] = None
    spouse: Optional[SpouseInfo] = None
    children: Optional[List[ChildInfo]] = None


class CitizenResponse(BaseModel):
    """Response schema for a single citizen"""
    national_id: str
    full_name: str
    date_of_birth: date
    gender: Optional[str] = None
    place_of_birth: Optional[str] = None
    address: Optional[str] = None
    phone_number: Optional[str] = None
    is_deceased: bool = False
    date_of_death: Optional[date] = None
    cause_of_death: Optional[str] = None
    marital_status: Optional[str] = None
    spouse: Optional[SpouseInfo] = None
    children: Optional[List[ChildInfo]] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class CitizenListResponse(BaseModel):
    """Paginated list of citizens"""
    total: int
    page: int
    page_size: int
    citizens: List[CitizenResponse]
