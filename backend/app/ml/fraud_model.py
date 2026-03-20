"""
Fraud Detection ML Model

Loads and uses trained scikit-learn model for fraud prediction
"""
import logging
import os
import joblib
from typing import Dict, Any
import numpy as np
from app.config import settings
from app.ml.features import feature_engineer
from app.utils.exceptions import MLModelException

logger = logging.getLogger(__name__)


class FraudDetectionModel:
    """ML model for fraud detection"""

    def __init__(self):
        self.model = None
        self.model_loaded = False
        self.model_path = settings.ML_MODEL_PATH
        self.model_version = settings.ML_MODEL_VERSION

        # Try to load model on initialization
        self._load_model()

    def _load_model(self):
        """Load the trained model from disk"""
        try:
            if os.path.exists(self.model_path):
                self.model = joblib.load(self.model_path)
                self.model_loaded = True
                logger.info(f"Fraud detection model loaded: {self.model_path} (v{self.model_version})")
            else:
                logger.warning(f"Model file not found: {self.model_path} - Model not loaded")
                self.model_loaded = False
        except Exception as e:
            logger.error(f"Failed to load ML model: {str(e)}")
            self.model_loaded = False

    async def predict(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Predict fraud probability for a claim

        Args:
            features: Dictionary of claim features

        Returns:
            Dictionary containing fraud probability and confidence

        Raises:
            MLModelException: If prediction fails
        """
        if not self.model_loaded or self.model is None:
            raise MLModelException(
                message="ML model not loaded",
                details={"model_path": self.model_path}
            )

        try:
            # Encode features
            encoded_features = feature_engineer.encode_features(features)

            # Convert to numpy array and reshape for single prediction
            X = np.array(encoded_features).reshape(1, -1)

            # Get prediction probability
            if hasattr(self.model, 'predict_proba'):
                # Binary classification: probability of fraud (class 1)
                proba = self.model.predict_proba(X)[0]
                fraud_probability = float(proba[1] * 100)  # Convert to 0-100 scale
                confidence = float(max(proba))
            else:
                # Fallback if model doesn't support predict_proba
                prediction = self.model.predict(X)[0]
                fraud_probability = float(prediction * 100)
                confidence = 0.7

            # Determine if anomaly
            anomaly_detected = fraud_probability > 50.0

            result = {
                "fraud_probability": fraud_probability,
                "confidence": confidence,
                "anomaly_detected": anomaly_detected,
                "model_version": self.model_version
            }

            logger.debug(f"ML prediction: {fraud_probability:.2f}% fraud probability")

            return result

        except Exception as e:
            logger.error(f"ML prediction failed: {str(e)}")
            raise MLModelException(
                message="Prediction failed",
                details={"error": str(e)}
            )

    def is_loaded(self) -> bool:
        """Check if model is loaded and ready"""
        return self.model_loaded and self.model is not None

    def reload_model(self):
        """Reload the model from disk"""
        logger.info("Reloading fraud detection model")
        self._load_model()


# Global fraud detection model instance
fraud_model = FraudDetectionModel()
