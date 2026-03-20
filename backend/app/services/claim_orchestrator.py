"""
Claim Processing Orchestrator

Coordinates the complete 9-stage claim processing pipeline
"""
import logging
import uuid
from typing import Dict, Any
from datetime import datetime
from app.database import get_db
from app.schemas.claim_schemas import ClaimSubmissionRequest
from app.utils.constants import (
    ProcessingStage,
    AuditStatus,
    ClaimStatus
)
from app.utils.exceptions import NASAClaimsException

# Import all stage services
from app.services.stage1_validation import validation_service
from app.services.stage2_internal_verify import internal_verification_service
from app.services.stage3_registry_verify import registry_verification_service
from app.services.stage4_risk_identify import risk_identification_service
from app.services.stage5_risk_scoring import risk_scoring_service
from app.services.stage6_ai_fraud import ai_fraud_detection_service
from app.services.stage7_decision_engine import decision_engine_service
from app.services.stage9_audit import audit_service

logger = logging.getLogger(__name__)


class ClaimProcessingResult:
    """Complete result from claim processing pipeline"""

    def __init__(self):
        self.claim_id: str = None
        self.claim_number: str = None
        self.status: ClaimStatus = ClaimStatus.PENDING
        self.final_decision: str = None
        self.decision_reason: str = None
        self.combined_score: float = 0.0
        self.risk_level: str = None
        self.processing_time: float = 0.0
        self.stages_completed: list = []
        self.errors: list = []


class ClaimOrchestrator:
    """Orchestrates the complete claim processing pipeline"""

    def __init__(self):
        self.db = get_db()

    async def process_claim(
        self,
        claim_data: ClaimSubmissionRequest,
        user_id: str = None
    ) -> ClaimProcessingResult:
        """
        Process a claim through all 9 stages

        Args:
            claim_data: Claim submission data
            user_id: ID of user who submitted the claim (optional)

        Returns:
            ClaimProcessingResult with final decision and details
        """
        start_time = datetime.utcnow()
        result = ClaimProcessingResult()

        try:
            logger.info(f"Starting claim processing for deceased: {claim_data.deceased_national_id}")

            # STAGE 1: Input Validation
            validation_result = await self._stage_1_validation(claim_data)
            result.stages_completed.append(validation_result)

            if not validation_result["success"]:
                result.status = ClaimStatus.REJECTED
                result.decision_reason = "Validation failed: " + "; ".join(validation_result.get("errors", []))
                result.processing_time = (datetime.utcnow() - start_time).total_seconds()
                return result

            # Verify deceased exists in contributors table before creating claim
            contributor_check = self.db.table("contributors").select("national_id").eq(
                "national_id", claim_data.deceased_national_id
            ).execute()
            if not contributor_check.data:
                result.status = ClaimStatus.REJECTED
                result.decision_reason = (
                    f"Deceased national ID '{claim_data.deceased_national_id}' "
                    "was not found in the contributors database. "
                    "Please verify the ID and try again."
                )
                result.processing_time = (datetime.utcnow() - start_time).total_seconds()
                return result

            # Create claim record in database
            claim_id, claim_number = await self._create_claim_record(claim_data)
            result.claim_id = claim_id
            result.claim_number = claim_number

            # STAGE 2: Internal Verification
            internal_result = await self._stage_2_internal_verification(
                claim_id, claim_data, user_id
            )
            result.stages_completed.append(internal_result)

            # STAGE 3: Registry Verification
            registry_result = await self._stage_3_registry_verification(
                claim_id, claim_data, internal_result.get("contributor_data"), user_id
            )
            result.stages_completed.append(registry_result)

            # STAGE 4: Risk Identification
            risk_indicators = await self._stage_4_risk_identification(
                claim_id, internal_result, registry_result,
                claim_data.submission_date if hasattr(claim_data, 'submission_date') else datetime.utcnow(),
                user_id,
                claim_data
            )
            result.stages_completed.append({
                "stage": "stage_4_risk_identification",
                "success": True,
                "risk_indicator_count": len(risk_indicators.get("indicators", []))
            })

            # STAGE 5: Rule-Based Risk Scoring
            scoring_result = await self._stage_5_risk_scoring(
                claim_id, risk_indicators, user_id
            )
            result.stages_completed.append(scoring_result)

            # STAGE 6: AI Fraud Detection
            ai_result = await self._stage_6_ai_fraud_detection(
                claim_id, claim_data, internal_result, registry_result, risk_indicators, user_id
            )
            result.stages_completed.append(ai_result)

            # STAGE 7: Decision Engine
            decision_result = await self._stage_7_decision_engine(
                claim_id, scoring_result, ai_result, user_id,
                indicators=risk_indicators.get("indicators", [])
            )
            result.stages_completed.append(decision_result)

            # STAGE 8: Update Claim Status
            await self._stage_8_update_claim_status(
                claim_id, decision_result, user_id
            )

            # Set final result
            result.status = decision_result["decision"]
            result.final_decision = decision_result["decision"].value
            result.decision_reason = decision_result["reason"]
            result.combined_score = decision_result["combined_score"]
            result.risk_level = decision_result["risk_level"].value

            # Calculate processing time
            result.processing_time = (datetime.utcnow() - start_time).total_seconds()

            logger.info(
                f"Claim processing completed: {claim_number} - "
                f"Decision: {result.final_decision} - Time: {result.processing_time:.2f}s"
            )

            return result

        except Exception as e:
            logger.error(f"Claim processing failed: {str(e)}")
            result.errors.append(str(e))
            result.status = ClaimStatus.FLAGGED
            result.decision_reason = f"Processing error: {str(e)}"
            result.processing_time = (datetime.utcnow() - start_time).total_seconds()
            return result

    async def _stage_1_validation(
        self,
        claim_data: ClaimSubmissionRequest
    ) -> Dict[str, Any]:
        """Stage 1: Validate input data"""
        try:
            is_valid, errors = validation_service.validate_claim(claim_data)

            return {
                "stage": "stage_1_validation",
                "success": is_valid,
                "errors": errors
            }
        except Exception as e:
            logger.error(f"Stage 1 failed: {str(e)}")
            return {
                "stage": "stage_1_validation",
                "success": False,
                "errors": [str(e)]
            }

    async def _create_claim_record(
        self,
        claim_data: ClaimSubmissionRequest
    ) -> tuple:
        """Create initial claim record in database"""
        claim_id = str(uuid.uuid4())
        claim_number = f"CLM-{datetime.utcnow().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8].upper()}"

        claim_record = {
            "id": claim_id,
            "claim_number": claim_number,
            "deceased_national_id": claim_data.deceased_national_id,
            "claimant_national_id": claim_data.claimant_national_id,
            "claimant_name": claim_data.claimant_name,
            "claimant_relationship": claim_data.claimant_relationship,
            "submission_date": datetime.utcnow().isoformat(),
            "submission_channel": claim_data.submission_channel or "web",
            "device_info": claim_data.device_info or {},
            "location_data": claim_data.location_data or {},
            "status": ClaimStatus.PENDING.value
        }

        response = self.db.table("claims").insert(claim_record).execute()

        if not response.data:
            raise NASAClaimsException("Failed to create claim record")

        logger.info(f"Claim record created: {claim_number}")
        return claim_id, claim_number

    async def _stage_2_internal_verification(
        self,
        claim_id: str,
        claim_data: ClaimSubmissionRequest,
        user_id: str = None
    ) -> Dict[str, Any]:
        """Stage 2: Internal verification"""
        try:
            verification_result = await internal_verification_service.verify_claim(
                claim_data.deceased_national_id,
                claim_data.claimant_national_id,
                current_claim_id=claim_id
            )

            # Log to audit
            await audit_service.log_stage(
                claim_id=claim_id,
                stage=ProcessingStage.STAGE_2_INTERNAL_VERIFY,
                action="Internal verification completed",
                status=AuditStatus.SUCCESS,
                output_data={
                    "contributor_exists": verification_result.contributor_exists,
                    "is_eligible": verification_result.is_eligible,
                    "issues_count": len(verification_result.issues)
                },
                user_id=user_id
            )

            return {
                "stage": "stage_2_internal_verification",
                "success": True,
                "verification_result": verification_result,
                "contributor_data": verification_result.contributor_data
            }
        except Exception as e:
            logger.error(f"Stage 2 failed: {str(e)}")
            await audit_service.log_stage(
                claim_id=claim_id,
                stage=ProcessingStage.STAGE_2_INTERNAL_VERIFY,
                action="Internal verification failed",
                status=AuditStatus.FAILURE,
                error_message=str(e),
                user_id=user_id
            )
            raise

    async def _stage_3_registry_verification(
        self,
        claim_id: str,
        claim_data: ClaimSubmissionRequest,
        contributor_data: Dict,
        user_id: str = None
    ) -> Dict[str, Any]:
        """Stage 3: Registry verification"""
        try:
            expected_name = contributor_data.get("full_name") if contributor_data else ""

            registry_result = await registry_verification_service.verify_with_registry(
                claim_data.deceased_national_id,
                expected_name,
                claimant_national_id=claim_data.claimant_national_id,
                claimant_relationship=claim_data.claimant_relationship,
            )

            # Log to audit
            await audit_service.log_stage(
                claim_id=claim_id,
                stage=ProcessingStage.STAGE_3_REGISTRY_VERIFY,
                action="Registry verification completed",
                status=AuditStatus.SUCCESS,
                output_data={
                    "verified": registry_result.verified,
                    "is_alive": registry_result.is_alive_in_registry,
                    "identity_matches": registry_result.identity_matches
                },
                user_id=user_id
            )

            return {
                "stage": "stage_3_registry_verification",
                "success": True,
                "registry_result": registry_result
            }
        except Exception as e:
            logger.error(f"Stage 3 failed: {str(e)}")
            await audit_service.log_stage(
                claim_id=claim_id,
                stage=ProcessingStage.STAGE_3_REGISTRY_VERIFY,
                action="Registry verification failed",
                status=AuditStatus.FAILURE,
                error_message=str(e),
                user_id=user_id
            )
            raise

    async def _stage_4_risk_identification(
        self,
        claim_id: str,
        internal_result: Dict,
        registry_result: Dict,
        submission_date: datetime,
        user_id: str = None,
        claim_data: ClaimSubmissionRequest = None
    ) -> Dict[str, Any]:
        """Stage 4: Risk identification"""
        try:
            # Convert claim_data to dict for the risk service
            claim_data_dict = claim_data.dict() if claim_data else None

            risk_indicators = risk_identification_service.identify_risks(
                claim_id,
                internal_result["verification_result"],
                registry_result["registry_result"],
                submission_date,
                claim_data=claim_data_dict
            )

            # Store risk indicators in database
            for indicator in risk_indicators:
                indicator_data = {
                    "claim_id": claim_id,
                    "indicator_type": indicator.indicator_type.value,
                    "severity": indicator.severity.value,
                    "description": indicator.description
                }
                self.db.table("risk_indicators").insert(indicator_data).execute()

            # Log to audit
            await audit_service.log_stage(
                claim_id=claim_id,
                stage=ProcessingStage.STAGE_4_RISK_IDENTIFY,
                action="Risk identification completed",
                status=AuditStatus.SUCCESS,
                output_data={"indicator_count": len(risk_indicators)},
                user_id=user_id
            )

            return {
                "stage": "stage_4_risk_identification",
                "success": True,
                "indicators": risk_indicators
            }
        except Exception as e:
            logger.error(f"Stage 4 failed: {str(e)}")
            raise

    async def _stage_5_risk_scoring(
        self,
        claim_id: str,
        risk_indicators: Dict,
        user_id: str = None
    ) -> Dict[str, Any]:
        """Stage 5: Rule-based risk scoring"""
        try:
            scoring_result = risk_scoring_service.calculate_risk_score(
                risk_indicators["indicators"]
            )

            # Log to audit
            await audit_service.log_stage(
                claim_id=claim_id,
                stage=ProcessingStage.STAGE_5_RISK_SCORING,
                action="Risk scoring completed",
                status=AuditStatus.SUCCESS,
                output_data={
                    "score": scoring_result.rule_based_score,
                    "risk_level": scoring_result.risk_level.value
                },
                user_id=user_id
            )

            return {
                "stage": "stage_5_risk_scoring",
                "success": True,
                "rule_based_score": scoring_result.rule_based_score,
                "risk_level": scoring_result.risk_level
            }
        except Exception as e:
            logger.error(f"Stage 5 failed: {str(e)}")
            raise

    async def _stage_6_ai_fraud_detection(
        self,
        claim_id: str,
        claim_data: ClaimSubmissionRequest,
        internal_result: Dict,
        registry_result: Dict,
        risk_indicators: Dict,
        user_id: str = None
    ) -> Dict[str, Any]:
        """Stage 6: AI fraud detection"""
        try:
            ai_result = await ai_fraud_detection_service.detect_fraud(
                claim_data.dict(),
                internal_result["verification_result"],
                registry_result["registry_result"],
                risk_indicators["indicators"]
            )

            # Log to audit
            await audit_service.log_stage(
                claim_id=claim_id,
                stage=ProcessingStage.STAGE_6_AI_FRAUD,
                action="AI fraud detection completed",
                status=AuditStatus.SUCCESS,
                output_data={
                    "ai_score": ai_result.ai_fraud_score,
                    "fraud_probability": ai_result.fraud_probability
                },
                user_id=user_id
            )

            return {
                "stage": "stage_6_ai_fraud_detection",
                "success": True,
                "ai_fraud_score": ai_result.ai_fraud_score
            }
        except Exception as e:
            logger.error(f"Stage 6 failed: {str(e)}")
            raise

    async def _stage_7_decision_engine(
        self,
        claim_id: str,
        scoring_result: Dict,
        ai_result: Dict,
        user_id: str = None,
        indicators: list = None,
    ) -> Dict[str, Any]:
        """Stage 7: Decision engine"""
        try:
            decision_result = decision_engine_service.make_decision(
                scoring_result["rule_based_score"],
                ai_result["ai_fraud_score"],
                risk_indicators=indicators or [],
            )

            # Store risk score in database
            risk_score_data = {
                "claim_id": claim_id,
                "rule_based_score": scoring_result["rule_based_score"],
                "ai_fraud_score": ai_result["ai_fraud_score"],
                "combined_score": decision_result.combined_score,
                "risk_level": decision_result.risk_level.value
            }
            self.db.table("risk_scores").insert(risk_score_data).execute()

            # Log to audit
            await audit_service.log_stage(
                claim_id=claim_id,
                stage=ProcessingStage.STAGE_7_DECISION_ENGINE,
                action="Decision made",
                status=AuditStatus.SUCCESS,
                output_data={
                    "decision": decision_result.final_decision.value,
                    "combined_score": decision_result.combined_score
                },
                user_id=user_id
            )

            return {
                "stage": "stage_7_decision_engine",
                "success": True,
                "decision": decision_result.final_decision,
                "reason": decision_result.decision_reason,
                "combined_score": decision_result.combined_score,
                "risk_level": decision_result.risk_level
            }
        except Exception as e:
            logger.error(f"Stage 7 failed: {str(e)}")
            raise

    async def _stage_8_update_claim_status(
        self,
        claim_id: str,
        decision_result: Dict,
        user_id: str = None
    ) -> None:
        """Stage 8: Update claim status in database"""
        try:
            update_data = {
                "status": decision_result["decision"].value,
                "final_decision": decision_result["decision"].value,
                "decision_reason": decision_result["reason"]
            }

            self.db.table("claims").update(update_data).eq("id", claim_id).execute()

            # Log to audit
            await audit_service.log_stage(
                claim_id=claim_id,
                stage=ProcessingStage.STAGE_8_DECISION_OUTCOME,
                action="Claim status updated",
                status=AuditStatus.SUCCESS,
                output_data=update_data,
                user_id=user_id
            )

            logger.info(f"Claim {claim_id} status updated to {decision_result['decision'].value}")
        except Exception as e:
            logger.error(f"Stage 8 failed: {str(e)}")
            raise


# Global claim orchestrator instance
claim_orchestrator = ClaimOrchestrator()
