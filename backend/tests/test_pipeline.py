"""
Processing Pipeline Tests

Tests for the 9-stage claim processing pipeline
"""
import pytest
from app.services.stage1_validation import validation_service
from app.schemas.claim_schemas import ClaimSubmissionRequest
from app.utils.constants import RiskIndicatorType, RiskSeverity


class TestStage1Validation:
    """Test input validation service"""

    def test_valid_claim_data(self):
        """Test validation with valid claim data"""
        claim_data = ClaimSubmissionRequest(
            deceased_national_id="1234567890",
            claimant_national_id="0987654321",
            claimant_name="John Doe",
            claimant_relationship="spouse",
            submission_channel="web"
        )

        is_valid, errors = validation_service.validate_claim(claim_data)
        assert is_valid is True
        assert len(errors) == 0

    def test_invalid_national_id(self):
        """Test validation with invalid national ID format"""
        claim_data = ClaimSubmissionRequest(
            deceased_national_id="123",  # Too short
            claimant_national_id="0987654321",
            claimant_name="John Doe",
            claimant_relationship="spouse"
        )

        is_valid, errors = validation_service.validate_claim(claim_data)
        assert is_valid is False
        assert len(errors) > 0
        assert any("national ID" in error for error in errors)

    def test_same_deceased_and_claimant(self):
        """Test validation when deceased and claimant are same person"""
        claim_data = ClaimSubmissionRequest(
            deceased_national_id="1234567890",
            claimant_national_id="1234567890",  # Same as deceased
            claimant_name="John Doe",
            claimant_relationship="spouse"
        )

        is_valid, errors = validation_service.validate_claim(claim_data)
        assert is_valid is False
        assert any("same person" in error for error in errors)

    def test_invalid_relationship(self):
        """Test validation with invalid relationship type"""
        claim_data = ClaimSubmissionRequest(
            deceased_national_id="1234567890",
            claimant_national_id="0987654321",
            claimant_name="John Doe",
            claimant_relationship="friend"  # Not a valid relationship
        )

        is_valid, errors = validation_service.validate_claim(claim_data)
        assert is_valid is False
        assert any("relationship" in error for error in errors)


class TestRiskScoring:
    """Test risk scoring service"""

    def test_risk_score_calculation(self):
        """Test rule-based risk score calculation"""
        from app.services.stage5_risk_scoring import risk_scoring_service
        from app.models.risk import RiskIndicatorCreate

        # Create test risk indicators
        risk_indicators = [
            RiskIndicatorCreate(
                claim_id="test-claim-123",
                indicator_type=RiskIndicatorType.ALIVE_IN_REGISTRY,
                severity=RiskSeverity.HIGH,
                description="Test: Person is alive"
            ),
            RiskIndicatorCreate(
                claim_id="test-claim-123",
                indicator_type=RiskIndicatorType.DUPLICATE_CLAIM,
                severity=RiskSeverity.HIGH,
                description="Test: Duplicate claim found"
            )
        ]

        result = risk_scoring_service.calculate_risk_score(risk_indicators)

        # Should have high score (40 + 30 = 70)
        assert result.rule_based_score == 70.0
        assert result.risk_level.value == "likely_fraud"


class TestFeatureEngineering:
    """Test ML feature engineering"""

    def test_feature_extraction(self):
        """Test feature extraction from claim data"""
        from app.ml.features import feature_engineer

        test_data = {
            "submission_channel": "web",
            "claimant_relationship": "spouse",
            "has_device_info": True,
            "has_location_data": True,
            "contributor_exists": True,
            "is_eligible": True,
            "has_sufficient_contributions": True,
            "verified_in_registry": True,
            "is_alive_in_registry": False,
            "identity_matches": True,
            "duplicate_claim_count": 0,
            "risk_indicator_count": 0,
            "total_contributions": 10000.0,
            "hour_of_submission": 14,
            "day_of_week": 2
        }

        features = feature_engineer.extract_features(test_data)

        assert features["submission_channel"] == "web"
        assert features["contributor_exists"] == 1
        assert features["is_alive_in_registry"] == 0
        assert features["total_contributions"] == 10000.0

    def test_feature_encoding(self):
        """Test feature encoding for ML model"""
        from app.ml.features import feature_engineer

        test_features = {
            "submission_channel": "web",
            "claimant_relationship": "spouse",
            "has_device_info": 1,
            "has_location_data": 1,
            "contributor_exists": 1,
            "is_eligible": 1,
            "has_sufficient_contributions": 1,
            "verified_in_registry": 1,
            "is_alive_in_registry": 0,
            "identity_matches": 1,
            "has_high_severity_risk": 0,
            "duplicate_claim_count": 0,
            "risk_indicator_count": 0,
            "total_contributions": 10000.0,
            "hour_of_submission": 14,
            "day_of_week": 2
        }

        encoded = feature_engineer.encode_features(test_features)

        # Should return a list of encoded values
        assert isinstance(encoded, list)
        assert len(encoded) > 0
        # All values should be numeric
        assert all(isinstance(v, (int, float)) for v in encoded)


# To run tests:
# pytest tests/test_pipeline.py -v
