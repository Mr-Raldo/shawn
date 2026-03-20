"""
Admin API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import Optional
from datetime import datetime, timedelta
from app.auth.dependencies import require_admin, require_investigator
from app.database import get_db
from app.utils.constants import ClaimStatus
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/reports/summary")
async def get_summary_report(
    days: int = Query(30, ge=1, le=365, description="Number of days to include"),
    current_user: dict = Depends(require_investigator),
    db = Depends(get_db)
):
    """
    Get summary report of claim processing statistics

    Returns aggregated statistics including:
    - Total claims processed
    - Claims by status
    - Fraud detection statistics
    - Average processing metrics
    """
    try:
        # Calculate date range
        start_date = (datetime.utcnow() - timedelta(days=days)).isoformat()

        # Fetch claims within date range
        claims_response = db.table("claims").select("*").gte("created_at", start_date).execute()
        claims = claims_response.data

        # Calculate statistics
        total_claims = len(claims)
        status_counts = {
            "approved": 0,
            "rejected": 0,
            "flagged": 0,
            "pending": 0
        }

        for claim in claims:
            status_counts[claim["status"]] = status_counts.get(claim["status"], 0) + 1

        # Fetch risk scores
        risk_scores_response = db.table("risk_scores").select("*").execute()
        risk_scores = risk_scores_response.data

        # Calculate average scores
        if risk_scores:
            avg_rule_score = sum(float(s["rule_based_score"]) for s in risk_scores) / len(risk_scores)
            avg_ai_score = sum(float(s["ai_fraud_score"]) for s in risk_scores) / len(risk_scores)
            avg_combined_score = sum(float(s["combined_score"]) for s in risk_scores) / len(risk_scores)
        else:
            avg_rule_score = avg_ai_score = avg_combined_score = 0.0

        # Risk level distribution
        risk_level_counts = {}
        for score in risk_scores:
            level = score["risk_level"]
            risk_level_counts[level] = risk_level_counts.get(level, 0) + 1

        return {
            "period": {
                "days": days,
                "start_date": start_date,
                "end_date": datetime.utcnow().isoformat()
            },
            "total_claims": total_claims,
            "status_distribution": status_counts,
            "fraud_detection": {
                "total_evaluated": len(risk_scores),
                "average_rule_based_score": round(avg_rule_score, 2),
                "average_ai_score": round(avg_ai_score, 2),
                "average_combined_score": round(avg_combined_score, 2),
                "risk_level_distribution": risk_level_counts
            },
            "approval_rate": round((status_counts["approved"] / total_claims * 100) if total_claims > 0 else 0, 2),
            "rejection_rate": round((status_counts["rejected"] / total_claims * 100) if total_claims > 0 else 0, 2),
            "investigation_rate": round((status_counts["flagged"] / total_claims * 100) if total_claims > 0 else 0, 2)
        }

    except Exception as e:
        logger.error(f"Failed to generate summary report: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate report: {str(e)}"
        )


@router.get("/reports/fraud-trends")
async def get_fraud_trends(
    days: int = Query(30, ge=1, le=365),
    current_user: dict = Depends(require_investigator),
    db = Depends(get_db)
):
    """
    Get fraud detection trends over time

    Shows how fraud indicators and scores have evolved over the specified period.
    """
    try:
        start_date = (datetime.utcnow() - timedelta(days=days)).isoformat()

        # Fetch risk indicators
        indicators_response = db.table("risk_indicators").select("*").gte("detected_at", start_date).execute()
        indicators = indicators_response.data

        # Count by indicator type
        indicator_counts = {}
        severity_counts = {"low": 0, "medium": 0, "high": 0}

        for indicator in indicators:
            ind_type = indicator["indicator_type"]
            severity = indicator["severity"]

            indicator_counts[ind_type] = indicator_counts.get(ind_type, 0) + 1
            severity_counts[severity] = severity_counts.get(severity, 0) + 1

        # Sort by count
        top_indicators = sorted(
            indicator_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )[:10]

        return {
            "period_days": days,
            "total_risk_indicators": len(indicators),
            "severity_distribution": severity_counts,
            "top_fraud_indicators": [
                {"type": ind_type, "count": count}
                for ind_type, count in top_indicators
            ],
            "fraud_severity_percentage": {
                "high": round((severity_counts["high"] / len(indicators) * 100) if indicators else 0, 2),
                "medium": round((severity_counts["medium"] / len(indicators) * 100) if indicators else 0, 2),
                "low": round((severity_counts["low"] / len(indicators) * 100) if indicators else 0, 2)
            }
        }

    except Exception as e:
        logger.error(f"Failed to generate fraud trends: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate fraud trends: {str(e)}"
        )


@router.get("/audit-logs")
async def get_audit_logs(
    claim_id: Optional[str] = Query(None, description="Filter by claim ID"),
    stage: Optional[str] = Query(None, description="Filter by processing stage"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    current_user: dict = Depends(require_investigator),
    db = Depends(get_db)
):
    """
    Get audit logs with optional filtering

    Returns detailed audit trail for compliance and investigation purposes.
    """
    try:
        # Build query
        query = db.table("audit_logs").select("*")

        # Apply filters
        if claim_id:
            query = query.eq("claim_id", claim_id)

        if stage:
            query = query.eq("stage", stage)

        # Apply pagination
        offset = (page - 1) * page_size
        query = query.range(offset, offset + page_size - 1).order("timestamp", desc=True)

        response = query.execute()

        return {
            "page": page,
            "page_size": page_size,
            "total": len(response.data),
            "logs": response.data
        }

    except Exception as e:
        logger.error(f"Failed to fetch audit logs: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch audit logs: {str(e)}"
        )


@router.get("/system/health")
async def system_health(
    current_user: dict = Depends(require_admin)
):
    """
    Get system health and status information

    Returns ML model status, database connectivity, and other system metrics.
    """
    try:
        # Check ML model status
        from app.ml.fraud_model import fraud_model

        ml_status = {
            "loaded": fraud_model.is_loaded(),
            "version": fraud_model.model_version if fraud_model.is_loaded() else None
        }

        # Check database connectivity
        db = get_db()
        try:
            db.table("users").select("id").limit(1).execute()
            db_status = "connected"
        except:
            db_status = "disconnected"

        # Check MongoDB civil registry connectivity
        from app.external.mongodb_client import mongodb_client
        mongo_healthy = await mongodb_client.health_check()
        registry_status = {
            "type": "mongodb_atlas",
            "connected": mongo_healthy,
        }

        return {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "components": {
                "database": db_status,
                "ml_model": ml_status,
                "civil_registry": registry_status
            }
        }

    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return {
            "status": "unhealthy",
            "timestamp": datetime.utcnow().isoformat(),
            "error": str(e)
        }


@router.post("/ml/reload-model")
async def reload_ml_model(
    current_user: dict = Depends(require_admin)
):
    """
    Reload the ML fraud detection model

    Useful after retraining the model or updating model files.
    Admin only.
    """
    try:
        from app.ml.fraud_model import fraud_model

        fraud_model.reload_model()

        return {
            "message": "ML model reloaded successfully",
            "status": "loaded" if fraud_model.is_loaded() else "failed",
            "version": fraud_model.model_version
        }

    except Exception as e:
        logger.error(f"Failed to reload ML model: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reload model: {str(e)}"
        )
