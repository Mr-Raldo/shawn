"""
Common API response schemas
"""
from pydantic import BaseModel
from typing import Optional, Any, List
from datetime import datetime


class SuccessResponse(BaseModel):
    """Generic success response"""
    success: bool = True
    message: str
    data: Optional[Any] = None


class ErrorResponse(BaseModel):
    """Generic error response"""
    success: bool = False
    message: str
    error_code: Optional[str] = None
    details: Optional[Any] = None


class PaginationMetadata(BaseModel):
    """Pagination metadata"""
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_previous: bool


class PaginatedResponse(BaseModel):
    """Generic paginated response"""
    data: List[Any]
    metadata: PaginationMetadata


class ProcessingStageResult(BaseModel):
    """Result from a single processing stage"""
    stage: str
    status: str
    message: str
    data: Optional[Any] = None
    timestamp: datetime


class PipelineExecutionResult(BaseModel):
    """Complete pipeline execution result"""
    claim_id: str
    claim_number: str
    final_status: str
    final_decision: str
    decision_reason: str
    stages_completed: List[ProcessingStageResult]
    total_execution_time: float  # seconds
    completed_at: datetime
