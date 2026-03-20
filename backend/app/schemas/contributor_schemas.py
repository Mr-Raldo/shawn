"""
Contributor API request and response schemas
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import date, datetime
from decimal import Decimal


class ContributorRegistrationRequest(BaseModel):
    """Request schema for registering a new contributor"""
    national_id: str = Field(
        ...,
        min_length=5,
        max_length=50,
        description="National ID of the person to register"
    )


class ContributorRegistrationResponse(BaseModel):
    """Response schema after contributor registration"""
    contributor_id: str
    national_id: str
    full_name: str
    ss_record_id: str
    message: str
    registered_at: datetime


class ContributorDetailResponse(BaseModel):
    """Response schema for contributor details"""
    id: str
    national_id: str
    full_name: str
    date_of_birth: date
    date_of_death: Optional[date] = None
    total_contributions: Decimal
    contribution_start_date: Optional[date] = None
    contribution_end_date: Optional[date] = None
    is_eligible: bool
    eligibility_reason: Optional[str] = None
    ss_record_id: Optional[str] = None
    created_at: datetime
