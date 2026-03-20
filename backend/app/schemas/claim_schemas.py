"""
Claim API request and response schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from app.utils.constants import ClaimStatus


class ClaimSubmissionRequest(BaseModel):
    """Request schema for submitting a new claim"""
    deceased_national_id: str = Field(..., min_length=5, max_length=50, description="National ID of deceased person")
    claimant_national_id: str = Field(..., min_length=5, max_length=50, description="National ID of claimant")
    claimant_name: str = Field(..., min_length=1, max_length=200, description="Full name of claimant")
    claimant_relationship: str = Field(..., min_length=1, max_length=100, description="Relationship to deceased")
    submission_channel: Optional[str] = Field(default="web", max_length=50, description="Channel used for submission")
    device_info: Optional[Dict[str, Any]] = Field(default=None, description="Device information")
    location_data: Optional[Dict[str, Any]] = Field(default=None, description="Location data")


class ClaimSubmissionResponse(BaseModel):
    """Response schema after claim submission"""
    claim_id: str
    claim_number: str
    status: ClaimStatus
    message: str
    submitted_at: datetime


class ClaimStatusResponse(BaseModel):
    """Response schema for claim status check"""
    claim_id: str
    claim_number: str
    deceased_national_id: str
    claimant_name: str
    status: ClaimStatus
    submission_date: datetime
    final_decision: Optional[str] = None
    decision_reason: Optional[str] = None


class ClaimListResponse(BaseModel):
    """Response schema for listing claims"""
    total: int
    page: int
    page_size: int
    claims: List[ClaimStatusResponse]


class ClaimInvestigationRequest(BaseModel):
    """Request schema for manual investigation"""
    notes: str = Field(..., min_length=1, max_length=1000, description="Investigation notes")
    new_status: ClaimStatus = Field(..., description="New claim status after investigation")
    investigator_decision: str = Field(..., min_length=1, max_length=500, description="Investigator's decision")


class ClaimInvestigationResponse(BaseModel):
    """Response schema after investigation"""
    claim_id: str
    claim_number: str
    previous_status: ClaimStatus
    new_status: ClaimStatus
    investigated_by: str
    investigated_at: datetime
    decision: str
