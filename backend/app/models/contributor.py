"""
Contributor/Deceased Person data models
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import date, datetime
from decimal import Decimal


class ContributorBase(BaseModel):
    """Base contributor model"""
    national_id: str = Field(..., min_length=5, max_length=50)
    full_name: str = Field(..., min_length=1, max_length=200)
    date_of_birth: date
    date_of_death: Optional[date] = None
    gender: Optional[str] = None
    nationality: Optional[str] = None
    country: Optional[str] = None
    contribution_start_date: Optional[date] = None
    contribution_end_date: Optional[date] = None


class ContributorCreate(ContributorBase):
    """Model for creating a contributor"""
    total_contributions: Decimal = Field(default=Decimal("0.00"), ge=0)
    is_eligible: bool = True


class ContributorUpdate(BaseModel):
    """Model for updating contributor information"""
    full_name: Optional[str] = Field(None, min_length=1, max_length=200)
    date_of_death: Optional[date] = None
    total_contributions: Optional[Decimal] = Field(None, ge=0)
    contribution_end_date: Optional[date] = None
    is_eligible: Optional[bool] = None


class ContributorInDB(ContributorBase):
    """Contributor model as stored in database"""
    id: str
    total_contributions: Decimal
    is_eligible: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ContributorResponse(ContributorBase):
    """Contributor model for API responses"""
    id: str
    total_contributions: Decimal
    is_eligible: bool
    created_at: datetime

    class Config:
        from_attributes = True
