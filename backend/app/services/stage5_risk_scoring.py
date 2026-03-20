"""
Stage 5: Rule-Based Risk Scoring Service

Calculates risk score based on identified indicators
"""
import logging
from typing import List
from app.models.risk import RiskIndicatorCreate
from app.utils.constants import RISK_SCORES, RISK_THRESHOLDS, RiskLevel

logger = logging.getLogger(__name__)


class RiskScoringResult:
    """Result from rule-based risk scoring"""

    def __init__(self):
        self.rule_based_score: float = 0.0
        self.risk_level: RiskLevel = RiskLevel.SAFE
        self.score_breakdown: dict = {}


class RiskScoringService:
    """Service for calculating rule-based risk scores"""

    def calculate_risk_score(
        self,
        risk_indicators: List[RiskIndicatorCreate]
    ) -> RiskScoringResult:
        """
        Calculate rule-based risk score from identified indicators

        Args:
            risk_indicators: List of identified risk indicators

        Returns:
            RiskScoringResult with score and risk level
        """
        result = RiskScoringResult()

        try:
            total_score = 0.0
            score_breakdown = {}

            # Calculate score for each indicator
            for indicator in risk_indicators:
                indicator_score = RISK_SCORES.get(indicator.indicator_type, 0)
                total_score += indicator_score

                # Track breakdown by indicator type
                indicator_type = indicator.indicator_type.value
                if indicator_type not in score_breakdown:
                    score_breakdown[indicator_type] = {
                        "count": 0,
                        "score": 0
                    }

                score_breakdown[indicator_type]["count"] += 1
                score_breakdown[indicator_type]["score"] += indicator_score

            # Cap score at 100
            total_score = min(total_score, 100.0)

            result.rule_based_score = total_score
            result.score_breakdown = score_breakdown

            # Determine risk level based on thresholds
            result.risk_level = self._determine_risk_level(total_score)

            logger.info(f"Rule-based risk score calculated: {total_score:.2f} - Level: {result.risk_level.value}")
            logger.debug(f"Score breakdown: {score_breakdown}")

            return result

        except Exception as e:
            logger.error(f"Risk scoring failed: {str(e)}")
            # Return safe defaults
            result.rule_based_score = 0.0
            result.risk_level = RiskLevel.SAFE
            return result

    def _determine_risk_level(self, score: float) -> RiskLevel:
        """
        Determine risk level based on score

        Args:
            score: Calculated risk score

        Returns:
            RiskLevel enum value
        """
        for level, (min_score, max_score) in RISK_THRESHOLDS.items():
            if min_score <= score <= max_score:
                return RiskLevel(level)

        # Default to safe if no match
        return RiskLevel.SAFE


# Global risk scoring service instance
risk_scoring_service = RiskScoringService()
