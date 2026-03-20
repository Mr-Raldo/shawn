"""
ML Model Training Script

Trains a Random Forest classifier for fraud detection
"""
import logging
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
import joblib
from datetime import datetime
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FraudModelTrainer:
    """Train and evaluate fraud detection model"""

    def __init__(self):
        self.model = None
        self.feature_columns = [
            "submission_channel_encoded",
            "relationship_encoded",
            "has_device_info",
            "has_location_data",
            "contributor_exists",
            "is_eligible",
            "has_sufficient_contributions",
            "verified_in_registry",
            "is_alive_in_registry",
            "identity_matches",
            "has_high_severity_risk",
            "duplicate_claim_count_normalized",
            "risk_indicator_count_normalized",
            "total_contributions_normalized",
            "hour_of_submission_normalized",
            "day_of_week_normalized"
        ]

    def load_training_data(self, data_path: str) -> pd.DataFrame:
        """
        Load training data from CSV

        Args:
            data_path: Path to training data CSV file

        Returns:
            pandas DataFrame
        """
        try:
            df = pd.read_csv(data_path)
            logger.info(f"Loaded training data: {len(df)} samples")
            return df
        except Exception as e:
            logger.error(f"Failed to load training data: {str(e)}")
            raise

    def prepare_features(self, df: pd.DataFrame):
        """
        Prepare feature matrix and target variable

        Args:
            df: Training data DataFrame

        Returns:
            Tuple of (X, y) - features and labels
        """
        X = df[self.feature_columns].values
        y = df['is_fraud'].values

        logger.info(f"Features shape: {X.shape}")
        logger.info(f"Fraud cases: {sum(y)} / {len(y)} ({sum(y)/len(y)*100:.1f}%)")

        return X, y

    def train(self, X_train, y_train, **kwargs):
        """
        Train Random Forest classifier

        Args:
            X_train: Training features
            y_train: Training labels
            **kwargs: Additional parameters for RandomForestClassifier

        Returns:
            Trained model
        """
        # Default hyperparameters
        params = {
            'n_estimators': 100,
            'max_depth': 10,
            'min_samples_split': 5,
            'min_samples_leaf': 2,
            'random_state': 42,
            'class_weight': 'balanced',  # Handle imbalanced data
            'n_jobs': -1
        }

        # Override with provided kwargs
        params.update(kwargs)

        logger.info("Training Random Forest classifier...")
        logger.info(f"Parameters: {params}")

        self.model = RandomForestClassifier(**params)
        self.model.fit(X_train, y_train)

        logger.info("Model training completed")
        return self.model

    def evaluate(self, X_test, y_test):
        """
        Evaluate model performance

        Args:
            X_test: Test features
            y_test: Test labels

        Returns:
            Dictionary of evaluation metrics
        """
        y_pred = self.model.predict(X_test)
        y_proba = self.model.predict_proba(X_test)[:, 1]

        # Calculate metrics
        auc_score = roc_auc_score(y_test, y_proba)

        logger.info("\n=== Model Evaluation ===")
        logger.info(f"\nROC-AUC Score: {auc_score:.4f}")
        logger.info("\nClassification Report:")
        logger.info(classification_report(y_test, y_pred, target_names=['Legitimate', 'Fraud']))
        logger.info("\nConfusion Matrix:")
        logger.info(confusion_matrix(y_test, y_pred))

        # Feature importance
        if hasattr(self.model, 'feature_importances_'):
            logger.info("\nTop 10 Most Important Features:")
            importances = self.model.feature_importances_
            feature_importance = sorted(
                zip(self.feature_columns, importances),
                key=lambda x: x[1],
                reverse=True
            )
            for feature, importance in feature_importance[:10]:
                logger.info(f"  {feature}: {importance:.4f}")

        return {
            'auc_score': auc_score,
            'y_pred': y_pred,
            'y_proba': y_proba
        }

    def save_model(self, output_path: str):
        """
        Save trained model to disk

        Args:
            output_path: Path to save the model
        """
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(output_path), exist_ok=True)

            # Save model
            joblib.dump(self.model, output_path)
            logger.info(f"Model saved to: {output_path}")

        except Exception as e:
            logger.error(f"Failed to save model: {str(e)}")
            raise


def main():
    """Main training pipeline"""
    trainer = FraudModelTrainer()

    # Load data
    data_path = "ml_data/sample_training_data.csv"
    df = trainer.load_training_data(data_path)

    # Prepare features
    X, y = trainer.prepare_features(df)

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    logger.info(f"Training set: {len(X_train)} samples")
    logger.info(f"Test set: {len(X_test)} samples")

    # Train model
    model = trainer.train(X_train, y_train)

    # Evaluate
    metrics = trainer.evaluate(X_test, y_test)

    # Save model
    output_path = "ml_data/fraud_model.pkl"
    trainer.save_model(output_path)

    logger.info("\n=== Training Complete ===")
    logger.info(f"Model saved and ready for deployment")


if __name__ == "__main__":
    main()
