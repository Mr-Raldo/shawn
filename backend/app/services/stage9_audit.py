"""
Stage 9: Audit Logging Service

Logs all processing stages for compliance and investigation
"""
import logging
from typing import Dict, Any, Optional
from datetime import datetime
from app.database import get_db
from app.utils.constants import ProcessingStage, AuditStatus
from app.utils.exceptions import DatabaseException

logger = logging.getLogger(__name__)


class AuditService:
    """Service for creating audit log entries"""

    def __init__(self):
        self.db = get_db()

    async def log_stage(
        self,
        claim_id: str,
        stage: ProcessingStage,
        action: str,
        status: AuditStatus,
        input_data: Optional[Dict[str, Any]] = None,
        output_data: Optional[Dict[str, Any]] = None,
        error_message: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> str:
        """
        Create an audit log entry for a processing stage

        Args:
            claim_id: UUID of the claim
            stage: Processing stage
            action: Description of action performed
            status: Success, failure, or warning
            input_data: Input data for the stage
            output_data: Output/result data from the stage
            error_message: Error message if status is failure
            user_id: User who triggered the action (optional)

        Returns:
            Audit log entry ID

        Raises:
            DatabaseException: If audit logging fails
        """
        try:
            audit_entry = {
                "claim_id": claim_id,
                "stage": stage.value,
                "action": action,
                "status": status.value,
                "input_data": input_data or {},
                "output_data": output_data or {},
                "error_message": error_message,
                "timestamp": datetime.utcnow().isoformat(),
                "user_id": user_id
            }

            response = self.db.table("audit_logs").insert(audit_entry).execute()

            if not response.data:
                raise DatabaseException(
                    message="Failed to create audit log",
                    details={"claim_id": claim_id, "stage": stage.value}
                )

            log_id = response.data[0]["id"]
            logger.info(f"Audit log created: {log_id} for claim {claim_id} - {stage.value}")

            return log_id

        except Exception as e:
            logger.error(f"Audit logging failed for claim {claim_id}: {str(e)}")
            # Don't raise exception - audit failure shouldn't break processing
            # But log it critically
            logger.critical(f"CRITICAL: Audit log failed for {claim_id} - {stage.value}: {str(e)}")
            return None

    async def get_claim_audit_trail(self, claim_id: str) -> list:
        """
        Retrieve complete audit trail for a claim

        Args:
            claim_id: UUID of the claim

        Returns:
            List of audit log entries ordered by timestamp
        """
        try:
            response = (
                self.db.table("audit_logs")
                .select("*")
                .eq("claim_id", claim_id)
                .order("timestamp", desc=False)
                .execute()
            )

            return response.data

        except Exception as e:
            logger.error(f"Failed to retrieve audit trail for claim {claim_id}: {str(e)}")
            raise DatabaseException(
                message="Failed to retrieve audit trail",
                details={"claim_id": claim_id, "error": str(e)}
            )


# Global audit service instance
audit_service = AuditService()
