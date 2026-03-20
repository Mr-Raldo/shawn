"""
Stage 7: Decision Engine Service

Makes final decision based on combined risk scores
"""
import logging
from typing import Tuple
from typing import List, Optional
from app.utils.constants import (
    ClaimStatus,
    RiskLevel,
    DECISION_THRESHOLDS,
    AI_MODEL_WEIGHT,
    RULE_BASED_WEIGHT,
    RISK_SCORES,
)

logger = logging.getLogger(__name__)


class DecisionResult:
    """Result from decision engine"""

    def __init__(self):
        self.final_decision: ClaimStatus = ClaimStatus.PENDING
        self.decision_reason: str = ""
        self.combined_score: float = 0.0
        self.risk_level: RiskLevel = RiskLevel.SAFE
        self.recommendation: str = ""


class DecisionEngineService:
    """Service for making final claim decisions"""

    def make_decision(
        self,
        rule_based_score: float,
        ai_fraud_score: float,
        risk_indicators: Optional[List] = None,
    ) -> DecisionResult:
        """
        Make final decision on claim based on combined scores

        Args:
            rule_based_score: Score from rule-based analysis (0-100)
            ai_fraud_score: Score from AI fraud detection (0-100)

        Returns:
            DecisionResult with final decision and reasoning
        """
        result = DecisionResult()

        try:
            # Calculate weighted combined score
            combined_score = (
                (rule_based_score * RULE_BASED_WEIGHT) +
                (ai_fraud_score * AI_MODEL_WEIGHT)
            )

            result.combined_score = combined_score

            # Determine risk level
            result.risk_level = self._determine_risk_level(combined_score)

            # Make decision based on thresholds
            decision, reason, recommendation = self._apply_decision_logic(
                combined_score,
                rule_based_score,
                ai_fraud_score,
                result.risk_level,
                risk_indicators or [],
            )

            result.final_decision = decision
            result.decision_reason = reason
            result.recommendation = recommendation

            logger.info(
                f"Decision made: {decision.value} - Combined score: {combined_score:.2f} "
                f"(Rule: {rule_based_score:.2f}, AI: {ai_fraud_score:.2f})"
            )

            return result

        except Exception as e:
            logger.error(f"Decision engine failed: {str(e)}")
            # Return safe defaults
            result.final_decision = ClaimStatus.FLAGGED
            result.decision_reason = "Error in automated decision - manual review required"
            return result

    def _determine_risk_level(self, combined_score: float) -> RiskLevel:
        """Determine risk level from combined score"""
        if combined_score <= DECISION_THRESHOLDS["approve"]:
            return RiskLevel.SAFE
        elif combined_score <= DECISION_THRESHOLDS["flag"]:
            return RiskLevel.SUSPICIOUS
        else:
            return RiskLevel.LIKELY_FRAUD

    def _apply_decision_logic(
        self,
        combined_score: float,
        rule_based_score: float,
        ai_fraud_score: float,
        risk_level: RiskLevel,
        risk_indicators: List,
    ) -> Tuple[ClaimStatus, str, str]:
        """
        Apply decision logic based on scores and thresholds.

        Returns:
            Tuple of (decision, reason, recommendation)
        """
        indicator_detail = self._format_indicator_detail(risk_indicators)

        # APPROVE: Low risk score
        if combined_score <= DECISION_THRESHOLDS["approve"]:
            return (
                ClaimStatus.APPROVED,
                f"Low fraud risk (combined score: {combined_score:.2f}/100). "
                f"All verification checks passed with no significant risk indicators. "
                f"Rule-based score: {rule_based_score:.2f}/100. "
                f"AI fraud score: {ai_fraud_score:.2f}/100.",
                "Proceed with benefit payout processing.",
            )

        # REJECT: High risk score
        elif combined_score >= DECISION_THRESHOLDS["reject"]:
            return (
                ClaimStatus.REJECTED,
                f"High fraud risk (combined score: {combined_score:.2f}/100). "
                f"Rule-based score: {rule_based_score:.2f}/100 (60% weight). "
                f"AI fraud score: {ai_fraud_score:.2f}/100 (40% weight). "
                f"{indicator_detail}"
                f"Claim rejected to prevent fraudulent payout.",
                "Do not process payout. Notify fraud investigation team.",
            )

        # FLAG: Medium risk — requires manual investigation
        else:
            return (
                ClaimStatus.FLAGGED,
                f"Moderate fraud risk (combined score: {combined_score:.2f}/100). "
                f"Rule-based score: {rule_based_score:.2f}/100 (60% weight). "
                f"AI fraud score: {ai_fraud_score:.2f}/100 (40% weight). "
                f"{indicator_detail}"
                f"Manual investigation required before approval.",
                "Assign to investigator for detailed review. Verify all documentation manually.",
            )

    def _format_indicator_detail(self, indicators: List) -> str:
        """Build a human-readable summary of the triggered risk indicators."""
        if not indicators:
            return ""

        # Sort by score descending so the most impactful appear first
        sorted_indicators = sorted(
            indicators,
            key=lambda i: RISK_SCORES.get(getattr(i, "indicator_type", None), 0),
            reverse=True,
        )

        lines = []
        for ind in sorted_indicators:
            ind_type = getattr(ind, "indicator_type", None)
            description = getattr(ind, "description", "")
            severity = getattr(ind, "severity", "")
            score_contrib = RISK_SCORES.get(ind_type, 0)
            label = ind_type.value.replace("_", " ").title() if ind_type else "Unknown"
            lines.append(
                f"{label} [{severity} severity, +{score_contrib} pts]: {description}"
            )

        return "Failed checks — " + " | ".join(lines) + ". "


# Global decision engine service instance
decision_engine_service = DecisionEngineService()
