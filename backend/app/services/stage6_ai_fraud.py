"""
Stage 6: AI Fraud Detection Service

Uses ML model to detect fraud patterns
"""
import logging
from typing import Dict, Any
from datetime import datetime
from app.utils.exceptions import MLModelException

logger = logging.getLogger(__name__)


class AIFraudResult:
    """Result from AI fraud detection"""

    def __init__(self):
        self.ai_fraud_score: float = 0.0
        self.fraud_probability: float = 0.0
        self.model_confidence: float = 0.0
        self.anomaly_detected: bool = False
        self.features_used: Dict[str, Any] = {}


class AIFraudDetectionService:
    """Service for ML-based fraud detection"""

    def __init__(self):
        self.model_loaded = False
        self.model = None
        # Try to load model on initialization
        self._try_load_model()

    def _try_load_model(self):
        """Attempt to load the ML model"""
        try:
            # Import ML model module
            from app.ml.fraud_model import fraud_model

            if fraud_model.is_loaded():
                self.model = fraud_model
                self.model_loaded = True
                logger.info("AI fraud detection model loaded successfully")
            else:
                logger.warning("ML model not loaded - using fallback scoring")
                self.model_loaded = False
        except ImportError:
            logger.warning("ML module not available - using fallback scoring")
            self.model_loaded = False
        except Exception as e:
            logger.error(f"Failed to load ML model: {str(e)}")
            self.model_loaded = False

    async def detect_fraud(
        self,
        claim_data: Dict[str, Any],
        internal_verification: Any,
        registry_verification: Any,
        risk_indicators: list
    ) -> AIFraudResult:
        """
        Detect fraud using AI/ML model

        Args:
            claim_data: Claim submission data
            internal_verification: Internal verification result
            registry_verification: Registry verification result
            risk_indicators: List of identified risk indicators

        Returns:
            AIFraudResult with fraud probability and score
        """
        result = AIFraudResult()

        try:
            # Extract features for ML model
            features = self._extract_features(
                claim_data,
                internal_verification,
                registry_verification,
                risk_indicators
            )
            result.features_used = features

            if self.model_loaded and self.model:
                # Use actual ML model
                prediction = await self.model.predict(features)
                result.fraud_probability = prediction["fraud_probability"]
                result.ai_fraud_score = prediction["fraud_probability"]  # 0-100 scale
                result.model_confidence = prediction.get("confidence", 0.0)
                result.anomaly_detected = prediction.get("anomaly_detected", False)

                logger.info(f"AI fraud detection: {result.fraud_probability:.2f}% probability")
            else:
                # Fallback: Simple rule-based estimation
                result = self._fallback_fraud_detection(features, risk_indicators)
                logger.info("Using fallback fraud detection (model not loaded)")

            return result

        except Exception as e:
            logger.error(f"AI fraud detection failed: {str(e)}")
            # Return low-risk defaults on error
            result.ai_fraud_score = 0.0
            result.fraud_probability = 0.0
            return result

    def _extract_features(
        self,
        claim_data: Dict[str, Any],
        internal_verification: Any,
        registry_verification: Any,
        risk_indicators: list
    ) -> Dict[str, Any]:
        """
        Extract features for ML model

        This creates a feature vector from the claim and verification data
        """
        features = {
            # Claim metadata
            "submission_channel": claim_data.get("submission_channel", "web"),
            "has_device_info": bool(claim_data.get("device_info")),
            "has_location_data": bool(claim_data.get("location_data")),

            # Internal verification features
            "contributor_exists": internal_verification.contributor_exists if internal_verification else False,
            "is_eligible": internal_verification.is_eligible if internal_verification else False,
            "has_sufficient_contributions": internal_verification.has_sufficient_contributions if internal_verification else False,
            "duplicate_claim_count": len(internal_verification.duplicate_claims) if internal_verification else 0,

            # Registry verification features
            "verified_in_registry": registry_verification.verified if registry_verification else False,
            "is_alive_in_registry": registry_verification.is_alive_in_registry if registry_verification else False,
            "identity_matches": registry_verification.identity_matches if registry_verification else True,

            # Risk indicators
            "risk_indicator_count": len(risk_indicators),
            "has_high_severity_risk": any(
                indicator.severity.value == "high" for indicator in risk_indicators
            ),

            # Temporal features
            "hour_of_submission": datetime.utcnow().hour,
            "day_of_week": datetime.utcnow().weekday(),
        }

        # Add contribution amount if available
        if internal_verification and internal_verification.contributor_data:
            features["total_contributions"] = float(
                internal_verification.contributor_data.get("total_contributions", 0)
            )

        return features

    def _fallback_fraud_detection(
        self,
        features: Dict[str, Any],
        risk_indicators: list
    ) -> AIFraudResult:
        """
        Fallback fraud detection when ML model is not available

        Uses simple heuristics to estimate fraud probability
        """
        result = AIFraudResult()

        score = 0.0

        # High-risk indicators
        if features.get("is_alive_in_registry"):
            score += 40

        if not features.get("identity_matches"):
            score += 30

        if features.get("duplicate_claim_count", 0) > 0:
            score += 25

        if not features.get("contributor_exists"):
            score += 35

        # Medium-risk indicators
        if not features.get("verified_in_registry"):
            score += 15

        if not features.get("is_eligible"):
            score += 20

        if features.get("risk_indicator_count", 0) > 3:
            score += 15

        # Cap at 100
        score = min(score, 100.0)

        result.ai_fraud_score = score
        result.fraud_probability = score
        result.model_confidence = 0.6  # Lower confidence for fallback
        result.anomaly_detected = score > 50

        return result


# Global AI fraud detection service instance
ai_fraud_detection_service = AIFraudDetectionService()
