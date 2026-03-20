"""
Claims API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import Optional
from datetime import datetime
from app.utils import parse_datetime
from app.schemas.claim_schemas import (
    ClaimSubmissionRequest,
    ClaimSubmissionResponse,
    ClaimStatusResponse,
    ClaimListResponse,
    ClaimInvestigationRequest,
    ClaimInvestigationResponse
)
from app.schemas.response_schemas import SuccessResponse
from app.services.claim_orchestrator import claim_orchestrator
from app.auth.dependencies import get_current_active_user, require_investigator, require_operator
from app.database import get_db
from app.utils.constants import ClaimStatus
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/", response_model=ClaimSubmissionResponse, status_code=status.HTTP_201_CREATED)
async def submit_claim(
    claim_data: ClaimSubmissionRequest,
    current_user: dict = Depends(require_operator),
    db = Depends(get_db)
):
    """
    Submit a new deceased-benefit claim

    This endpoint initiates the complete 9-stage processing pipeline:
    1. Input validation
    2. Internal verification (NASA DB)
    3. External verification (Civil Registry)
    4. Risk identification
    5. Rule-based risk scoring
    6. AI fraud detection
    7. Decision engine
    8. Status update
    9. Audit logging

    The claim will be automatically approved, rejected, or flagged for investigation.
    """
    try:
        logger.info(f"Claim submission initiated by user: {current_user['username']}")

        # Process claim through pipeline
        result = await claim_orchestrator.process_claim(
            claim_data,
            user_id=current_user["id"]
        )

        # If claim_id is None, the claim was rejected at validation or failed
        # before a database record could be created
        if result.claim_id is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=result.decision_reason or "Claim validation failed"
            )

        return ClaimSubmissionResponse(
            claim_id=result.claim_id,
            claim_number=result.claim_number,
            status=result.status,
            message=f"Claim processed successfully. Decision: {result.final_decision}",
            submitted_at=datetime.utcnow()
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Claim submission failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process claim: {str(e)}"
        )


@router.get("/{claim_id}", response_model=ClaimStatusResponse)
async def get_claim_status(
    claim_id: str,
    current_user: dict = Depends(require_operator),
    db = Depends(get_db)
):
    """
    Get status and details of a specific claim

    Returns the current status, decision, and reason for the claim.
    """
    try:
        # Fetch claim from database
        response = db.table("claims").select("*").eq("id", claim_id).execute()

        if not response.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Claim not found: {claim_id}"
            )

        claim = response.data[0]

        return ClaimStatusResponse(
            claim_id=claim["id"],
            claim_number=claim["claim_number"],
            deceased_national_id=claim["deceased_national_id"],
            claimant_name=claim["claimant_name"],
            status=ClaimStatus(claim["status"]),
            submission_date=parse_datetime(claim["submission_date"]),
            final_decision=claim.get("final_decision"),
            decision_reason=claim.get("decision_reason")
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to fetch claim: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch claim: {str(e)}"
        )


@router.get("/", response_model=ClaimListResponse)
async def list_claims(
    status_filter: Optional[str] = Query(None, description="Filter by status"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    current_user: dict = Depends(require_operator),
    db = Depends(get_db)
):
    """
    List all claims with optional filtering and pagination

    Supports filtering by status and pagination.
    """
    try:
        # Build query
        query = db.table("claims").select("*")

        # Apply status filter if provided
        if status_filter:
            query = query.eq("status", status_filter)

        # Apply pagination
        offset = (page - 1) * page_size
        query = query.range(offset, offset + page_size - 1).order("created_at", desc=True)

        response = query.execute()

        # Get total count
        count_query = db.table("claims").select("id", count="exact")
        if status_filter:
            count_query = count_query.eq("status", status_filter)
        count_response = count_query.execute()
        total = count_response.count if hasattr(count_response, 'count') else len(response.data)

        # Convert to response schema
        claims = [
            ClaimStatusResponse(
                claim_id=claim["id"],
                claim_number=claim["claim_number"],
                deceased_national_id=claim["deceased_national_id"],
                claimant_name=claim["claimant_name"],
                status=ClaimStatus(claim["status"]),
                submission_date=parse_datetime(claim["submission_date"]),
                final_decision=claim.get("final_decision"),
                decision_reason=claim.get("decision_reason")
            )
            for claim in response.data
        ]

        return ClaimListResponse(
            total=total,
            page=page,
            page_size=page_size,
            claims=claims
        )

    except Exception as e:
        logger.error(f"Failed to list claims: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list claims: {str(e)}"
        )


@router.put("/{claim_id}/investigate", response_model=ClaimInvestigationResponse)
async def investigate_claim(
    claim_id: str,
    investigation_data: ClaimInvestigationRequest,
    current_user: dict = Depends(require_investigator),
    db = Depends(get_db)
):
    """
    Perform manual investigation on a flagged claim

    Allows investigators to review flagged claims and make manual decisions.
    Only accessible to users with investigator or admin roles.
    """
    try:
        # Fetch existing claim
        response = db.table("claims").select("*").eq("id", claim_id).execute()

        if not response.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Claim not found: {claim_id}"
            )

        claim = response.data[0]
        previous_status = claim["status"]

        # Update claim with investigation result
        update_data = {
            "status": investigation_data.new_status.value,
            "final_decision": investigation_data.new_status.value,
            "decision_reason": f"Manual investigation by {current_user['full_name']}: {investigation_data.investigator_decision}"
        }

        db.table("claims").update(update_data).eq("id", claim_id).execute()

        # Log investigation in audit trail
        from app.services.stage9_audit import audit_service
        from app.utils.constants import ProcessingStage, AuditStatus

        await audit_service.log_stage(
            claim_id=claim_id,
            stage=ProcessingStage.STAGE_8_DECISION_OUTCOME,
            action="Manual investigation completed",
            status=AuditStatus.SUCCESS,
            input_data={
                "investigator": current_user["username"],
                "notes": investigation_data.notes
            },
            output_data=update_data,
            user_id=current_user["id"]
        )

        logger.info(
            f"Claim {claim['claim_number']} investigated by {current_user['username']} - "
            f"Status: {previous_status} -> {investigation_data.new_status.value}"
        )

        return ClaimInvestigationResponse(
            claim_id=claim_id,
            claim_number=claim["claim_number"],
            previous_status=ClaimStatus(previous_status),
            new_status=investigation_data.new_status,
            investigated_by=current_user["full_name"],
            investigated_at=datetime.utcnow(),
            decision=investigation_data.investigator_decision
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Investigation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Investigation failed: {str(e)}"
        )


@router.get("/{claim_id}/risk-details")
async def get_claim_risk_details(
    claim_id: str,
    current_user: dict = Depends(require_operator),
    db = Depends(get_db)
):
    """
    Get detailed risk assessment for a claim

    Returns risk indicators, scores, and AI fraud detection results.
    """
    from app.utils.constants import RISK_SCORES, RiskIndicatorType

    try:
        # Fetch risk indicators
        indicators_response = db.table("risk_indicators").select("*").eq("claim_id", claim_id).execute()

        # Fetch risk scores
        scores_response = db.table("risk_scores").select("*").eq("claim_id", claim_id).execute()

        # Fetch audit logs
        logs_response = db.table("audit_logs").select("*").eq("claim_id", claim_id).order("timestamp").execute()

        # Enrich each indicator with its weight (not stored in DB, derived from constants)
        enriched_indicators = []
        for ind in (indicators_response.data or []):
            try:
                ind_type = RiskIndicatorType(ind.get("indicator_type", ""))
                ind["weight"] = RISK_SCORES.get(ind_type, 0)
            except (ValueError, KeyError):
                ind["weight"] = 0
            enriched_indicators.append(ind)

        return {
            "claim_id": claim_id,
            "risk_indicators": enriched_indicators,
            "risk_scores": scores_response.data[0] if scores_response.data else None,
            "processing_logs": logs_response.data
        }

    except Exception as e:
        logger.error(f"Failed to fetch risk details: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch risk details: {str(e)}"
        )
