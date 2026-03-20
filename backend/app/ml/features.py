"""
Feature Engineering for Fraud Detection Model
"""
import pandas as pd
from typing import Dict, Any, List
from datetime import datetime


class FeatureEngineer:
    """Feature engineering for fraud detection"""

    def __init__(self):
        self.feature_names = [
            # Categorical features (will be encoded)
            "submission_channel",
            "claimant_relationship",

            # Binary features
            "has_device_info",
            "has_location_data",
            "contributor_exists",
            "is_eligible",
            "has_sufficient_contributions",
            "verified_in_registry",
            "is_alive_in_registry",
            "identity_matches",
            "has_high_severity_risk",

            # Numerical features
            "duplicate_claim_count",
            "risk_indicator_count",
            "total_contributions",
            "hour_of_submission",
            "day_of_week",
        ]

    def extract_features(self, claim_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract features from claim data

        Args:
            claim_data: Dictionary containing all claim-related data

        Returns:
            Dictionary of features
        """
        features = {}

        # Submission metadata
        features["submission_channel"] = claim_data.get("submission_channel", "web")
        features["claimant_relationship"] = claim_data.get("claimant_relationship", "unknown")
        features["has_device_info"] = int(bool(claim_data.get("device_info")))
        features["has_location_data"] = int(bool(claim_data.get("location_data")))

        # Internal verification features
        features["contributor_exists"] = int(claim_data.get("contributor_exists", False))
        features["is_eligible"] = int(claim_data.get("is_eligible", False))
        features["has_sufficient_contributions"] = int(claim_data.get("has_sufficient_contributions", False))
        features["duplicate_claim_count"] = claim_data.get("duplicate_claim_count", 0)
        features["total_contributions"] = claim_data.get("total_contributions", 0.0)

        # Registry verification features
        features["verified_in_registry"] = int(claim_data.get("verified_in_registry", False))
        features["is_alive_in_registry"] = int(claim_data.get("is_alive_in_registry", False))
        features["identity_matches"] = int(claim_data.get("identity_matches", True))

        # Risk features
        features["risk_indicator_count"] = claim_data.get("risk_indicator_count", 0)
        features["has_high_severity_risk"] = int(claim_data.get("has_high_severity_risk", False))

        # Temporal features
        features["hour_of_submission"] = claim_data.get("hour_of_submission", datetime.utcnow().hour)
        features["day_of_week"] = claim_data.get("day_of_week", datetime.utcnow().weekday())

        return features

    def encode_features(self, features: Dict[str, Any]) -> List[float]:
        """
        Encode features for model input

        Args:
            features: Dictionary of extracted features

        Returns:
            List of encoded feature values
        """
        encoded = []

        # Encode submission channel (one-hot style)
        channel_map = {"web": 0, "mobile": 1, "office": 2, "partner_agency": 3}
        encoded.append(channel_map.get(features.get("submission_channel", "web"), 0))

        # Encode relationship
        relationship_map = {
            "spouse": 0, "child": 1, "parent": 2, "sibling": 3,
            "legal_guardian": 4, "executor": 5, "dependent": 6
        }
        encoded.append(relationship_map.get(features.get("claimant_relationship", "unknown"), -1))

        # Binary features
        binary_features = [
            "has_device_info", "has_location_data", "contributor_exists",
            "is_eligible", "has_sufficient_contributions", "verified_in_registry",
            "is_alive_in_registry", "identity_matches", "has_high_severity_risk"
        ]
        for feature in binary_features:
            encoded.append(int(features.get(feature, 0)))

        # Numerical features (normalized)
        encoded.append(min(features.get("duplicate_claim_count", 0) / 5.0, 1.0))  # Normalize by 5
        encoded.append(min(features.get("risk_indicator_count", 0) / 10.0, 1.0))  # Normalize by 10
        encoded.append(min(features.get("total_contributions", 0) / 50000.0, 1.0))  # Normalize by 50k
        encoded.append(features.get("hour_of_submission", 12) / 24.0)  # Normalize to 0-1
        encoded.append(features.get("day_of_week", 0) / 7.0)  # Normalize to 0-1

        return encoded

    def create_dataframe(self, features_list: List[Dict[str, Any]]) -> pd.DataFrame:
        """
        Create a pandas DataFrame from list of features

        Args:
            features_list: List of feature dictionaries

        Returns:
            pandas DataFrame
        """
        df = pd.DataFrame(features_list)
        return df


# Global feature engineer instance
feature_engineer = FeatureEngineer()
