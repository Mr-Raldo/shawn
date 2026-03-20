"""
Claim data models
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from app.utils.constants import ClaimStatus


class ClaimBase(BaseModel):
    """Base claim model"""
    deceased_national_id: str = Field(..., min_length=5, max_length=50)
    claimant_national_id: str = Field(..., min_length=5, max_length=50)
    claimant_name: str = Field(..., min_length=1, max_length=200)
    claimant_relationship: str = Field(..., min_length=1, max_length=100)


class ClaimCreate(ClaimBase):
    """Model for creating a new claim"""
    submission_channel: Optional[str] = Field(default="web", max_length=50)
    device_info: Optional[Dict[str, Any]] = None
    location_data: Optional[Dict[str, Any]] = None


class ClaimUpdate(BaseModel):
    """Model for updating claim status"""
    status: Optional[ClaimStatus] = None
    final_decision: Optional[str] = None
    decision_reason: Optional[str] = None


class ClaimInDB(ClaimBase):
    """Claim model as stored in database"""
    id: str
    claim_number: str
    submission_date: datetime
    submission_channel: Optional[str] = None
    device_info: Optional[Dict[str, Any]] = None
    location_data: Optional[Dict[str, Any]] = None
    status: ClaimStatus
    final_decision: Optional[str] = None
    decision_reason: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ClaimResponse(ClaimBase):
    """Claim model for API responses"""
    id: str
    claim_number: str
    submission_date: datetime
    status: ClaimStatus
    final_decision: Optional[str] = None
    decision_reason: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ClaimDetailResponse(ClaimResponse):
    """Detailed claim response with risk information"""
    device_info: Optional[Dict[str, Any]] = None
    location_data: Optional[Dict[str, Any]] = None
    risk_score: Optional[float] = None
    risk_level: Optional[str] = None
    risk_indicators: Optional[list] = []

    class Config:
        from_attributes = True
