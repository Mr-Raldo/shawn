"""
Audit log data models
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from app.utils.constants import ProcessingStage, AuditStatus


class AuditLogBase(BaseModel):
    """Base audit log model"""
    stage: ProcessingStage
    action: str = Field(..., min_length=1, max_length=200)
    status: AuditStatus


class AuditLogCreate(AuditLogBase):
    """Model for creating an audit log entry"""
    claim_id: str
    input_data: Optional[Dict[str, Any]] = None
    output_data: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    user_id: Optional[str] = None


class AuditLogInDB(AuditLogBase):
    """Audit log as stored in database"""
    id: str
    claim_id: str
    input_data: Optional[Dict[str, Any]] = None
    output_data: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    timestamp: datetime
    user_id: Optional[str] = None

    class Config:
        from_attributes = True


class AuditLogResponse(AuditLogBase):
    """Audit log for API responses"""
    id: str
    claim_id: str
    timestamp: datetime
    error_message: Optional[str] = None

    class Config:
        from_attributes = True


class AuditLogDetailResponse(AuditLogResponse):
    """Detailed audit log with full data"""
    input_data: Optional[Dict[str, Any]] = None
    output_data: Optional[Dict[str, Any]] = None
    user_id: Optional[str] = None

    class Config:
        from_attributes = True
