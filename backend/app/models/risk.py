"""
Risk indicator and score data models
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from app.utils.constants import RiskSeverity, RiskLevel, RiskIndicatorType


class RiskIndicatorBase(BaseModel):
    """Base risk indicator model"""
    indicator_type: RiskIndicatorType
    severity: RiskSeverity
    description: str = Field(..., min_length=1, max_length=500)


class RiskIndicatorCreate(RiskIndicatorBase):
    """Model for creating a risk indicator"""
    claim_id: str


class RiskIndicatorInDB(RiskIndicatorBase):
    """Risk indicator as stored in database"""
    id: str
    claim_id: str
    detected_at: datetime

    class Config:
        from_attributes = True


class RiskIndicatorResponse(RiskIndicatorBase):
    """Risk indicator for API responses"""
    id: str
    detected_at: datetime

    class Config:
        from_attributes = True


class RiskScoreBase(BaseModel):
    """Base risk score model"""
    rule_based_score: float = Field(..., ge=0, le=100)
    ai_fraud_score: float = Field(..., ge=0, le=100)
    combined_score: float = Field(..., ge=0, le=100)
    risk_level: RiskLevel


class RiskScoreCreate(RiskScoreBase):
    """Model for creating a risk score"""
    claim_id: str


class RiskScoreInDB(RiskScoreBase):
    """Risk score as stored in database"""
    id: str
    claim_id: str
    created_at: datetime

    class Config:
        from_attributes = True


class RiskScoreResponse(RiskScoreBase):
    """Risk score for API responses"""
    id: str
    claim_id: str
    created_at: datetime

    class Config:
        from_attributes = True


class RiskAssessment(BaseModel):
    """Complete risk assessment result"""
    rule_based_score: float
    ai_fraud_score: float
    combined_score: float
    risk_level: RiskLevel
    indicators: list[RiskIndicatorResponse]
    recommendation: str
