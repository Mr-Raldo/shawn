"""
Unit tests for Stage 5: Rule-Based Risk Scoring Service.

Pure computation — no DB or network required.
"""
import pytest
from app.services.stage5_risk_scoring import RiskScoringService, risk_scoring_service, RiskScoringResult
from app.models.risk import RiskIndicatorCreate
from app.utils.constants import (
    RiskIndicatorType, RiskSeverity, RiskLevel,
    RISK_SCORES, RISK_THRESHOLDS
)


def make_indicator(indicator_type: RiskIndicatorType, severity=RiskSeverity.HIGH):
    return RiskIndicatorCreate(
        claim_id="test-claim-uuid",
        indicator_type=indicator_type,
        severity=severity,
        description=f"Test indicator: {indicator_type.value}",
    )


# ── Empty / no indicators ─────────────────────────────────────────────────────

class TestNoRiskIndicators:

    def test_empty_list_gives_zero_score(self):
        result = risk_scoring_service.calculate_risk_score([])
        assert result.rule_based_score == 0.0

    def test_empty_list_gives_safe_level(self):
        result = risk_scoring_service.calculate_risk_score([])
        assert result.risk_level == RiskLevel.SAFE

    def test_empty_list_gives_empty_breakdown(self):
        result = risk_scoring_service.calculate_risk_score([])
        assert result.score_breakdown == {}


# ── Individual indicator scores ───────────────────────────────────────────────

class TestSingleIndicatorScores:

    @pytest.mark.parametrize("indicator_type,expected_score", [
        (RiskIndicatorType.ALIVE_IN_REGISTRY, 40),
        (RiskIndicatorType.MAJOR_IDENTITY_MISMATCH, 35),
        (RiskIndicatorType.NOT_ELIGIBLE, 50),
        (RiskIndicatorType.DUPLICATE_CLAIM, 30),
        (RiskIndicatorType.CONTRIBUTION_INSUFFICIENT, 25),
        (RiskIndicatorType.TIMING_ANOMALY, 20),
        (RiskIndicatorType.CLAIMANT_HISTORY_FLAG, 15),
        (RiskIndicatorType.MINOR_IDENTITY_MISMATCH, 10),
        (RiskIndicatorType.RELATIONSHIP_SUSPICIOUS, 20),
        (RiskIndicatorType.GEOGRAPHIC_ANOMALY, 15),
        (RiskIndicatorType.MULTIPLE_DEVICE_CLAIMS, 25),
        (RiskIndicatorType.RAPID_SUCCESSION_CLAIMS, 30),
        (RiskIndicatorType.CROSS_REFERENCE_MISMATCH, 20),
        (RiskIndicatorType.REGISTRY_NOT_FOUND, 30),
    ])
    def test_single_indicator_score(self, indicator_type, expected_score):
        indicators = [make_indicator(indicator_type)]
        result = risk_scoring_service.calculate_risk_score(indicators)
        assert result.rule_based_score == float(expected_score)


# ── Score accumulation ────────────────────────────────────────────────────────

class TestScoreAccumulation:

    def test_two_indicators_add_up(self):
        indicators = [
            make_indicator(RiskIndicatorType.ALIVE_IN_REGISTRY),       # 40
            make_indicator(RiskIndicatorType.DUPLICATE_CLAIM),          # 30
        ]
        result = risk_scoring_service.calculate_risk_score(indicators)
        assert result.rule_based_score == 70.0

    def test_three_indicators_add_up(self):
        indicators = [
            make_indicator(RiskIndicatorType.ALIVE_IN_REGISTRY),       # 40
            make_indicator(RiskIndicatorType.MAJOR_IDENTITY_MISMATCH), # 35
            make_indicator(RiskIndicatorType.DUPLICATE_CLAIM),          # 30
        ]
        result = risk_scoring_service.calculate_risk_score(indicators)
        # 40 + 35 + 30 = 105, capped at 100
        assert result.rule_based_score == 100.0

    def test_score_is_capped_at_100(self):
        """Adding many indicators must never exceed 100."""
        indicators = [make_indicator(t) for t in RiskIndicatorType]
        result = risk_scoring_service.calculate_risk_score(indicators)
        assert result.rule_based_score <= 100.0

    def test_duplicate_indicator_types_accumulate(self):
        """Same indicator type added multiple times should accumulate."""
        indicators = [
            make_indicator(RiskIndicatorType.TIMING_ANOMALY),  # 20
            make_indicator(RiskIndicatorType.TIMING_ANOMALY),  # 20
        ]
        result = risk_scoring_service.calculate_risk_score(indicators)
        assert result.rule_based_score == 40.0


# ── Score breakdown ───────────────────────────────────────────────────────────

class TestScoreBreakdown:

    def test_breakdown_contains_indicator_types(self):
        indicators = [
            make_indicator(RiskIndicatorType.ALIVE_IN_REGISTRY),
            make_indicator(RiskIndicatorType.DUPLICATE_CLAIM),
        ]
        result = risk_scoring_service.calculate_risk_score(indicators)
        assert RiskIndicatorType.ALIVE_IN_REGISTRY.value in result.score_breakdown
        assert RiskIndicatorType.DUPLICATE_CLAIM.value in result.score_breakdown

    def test_breakdown_tracks_count(self):
        indicators = [
            make_indicator(RiskIndicatorType.TIMING_ANOMALY),
            make_indicator(RiskIndicatorType.TIMING_ANOMALY),
        ]
        result = risk_scoring_service.calculate_risk_score(indicators)
        entry = result.score_breakdown[RiskIndicatorType.TIMING_ANOMALY.value]
        assert entry["count"] == 2
        assert entry["score"] == 40

    def test_breakdown_score_per_indicator(self):
        indicators = [make_indicator(RiskIndicatorType.ALIVE_IN_REGISTRY)]
        result = risk_scoring_service.calculate_risk_score(indicators)
        entry = result.score_breakdown[RiskIndicatorType.ALIVE_IN_REGISTRY.value]
        assert entry["count"] == 1
        assert entry["score"] == 40


# ── Risk level thresholds ─────────────────────────────────────────────────────

class TestRiskLevelDetermination:

    def test_score_zero_is_safe(self):
        result = risk_scoring_service.calculate_risk_score([])
        assert result.risk_level == RiskLevel.SAFE

    def test_score_25_is_safe(self):
        svc = RiskScoringService()
        level = svc._determine_risk_level(25.0)
        assert level == RiskLevel.SAFE

    def test_score_26_is_suspicious(self):
        svc = RiskScoringService()
        level = svc._determine_risk_level(26.0)
        assert level == RiskLevel.SUSPICIOUS

    def test_score_50_is_suspicious(self):
        svc = RiskScoringService()
        level = svc._determine_risk_level(50.0)
        assert level == RiskLevel.SUSPICIOUS

    def test_score_51_is_likely_fraud(self):
        svc = RiskScoringService()
        level = svc._determine_risk_level(51.0)
        assert level == RiskLevel.LIKELY_FRAUD

    def test_score_100_is_likely_fraud(self):
        svc = RiskScoringService()
        level = svc._determine_risk_level(100.0)
        assert level == RiskLevel.LIKELY_FRAUD

    def test_alive_in_registry_triggers_likely_fraud(self):
        """ALIVE_IN_REGISTRY alone (40 pts) should be SUSPICIOUS."""
        indicators = [make_indicator(RiskIndicatorType.ALIVE_IN_REGISTRY)]
        result = risk_scoring_service.calculate_risk_score(indicators)
        assert result.risk_level == RiskLevel.SUSPICIOUS

    def test_alive_plus_duplicate_triggers_likely_fraud(self):
        """ALIVE_IN_REGISTRY (40) + DUPLICATE_CLAIM (30) = 70 -> LIKELY_FRAUD."""
        indicators = [
            make_indicator(RiskIndicatorType.ALIVE_IN_REGISTRY),
            make_indicator(RiskIndicatorType.DUPLICATE_CLAIM),
        ]
        result = risk_scoring_service.calculate_risk_score(indicators)
        assert result.risk_level == RiskLevel.LIKELY_FRAUD

    def test_minor_mismatch_stays_safe(self):
        """MINOR_IDENTITY_MISMATCH alone (10 pts) stays SAFE."""
        indicators = [make_indicator(RiskIndicatorType.MINOR_IDENTITY_MISMATCH)]
        result = risk_scoring_service.calculate_risk_score(indicators)
        assert result.risk_level == RiskLevel.SAFE


# ── Result object ─────────────────────────────────────────────────────────────

class TestRiskScoringResult:

    def test_result_is_scoring_result_instance(self):
        result = risk_scoring_service.calculate_risk_score([])
        assert isinstance(result, RiskScoringResult)

    def test_singleton_available(self):
        assert risk_scoring_service is not None
        assert isinstance(risk_scoring_service, RiskScoringService)

    def test_score_is_float(self):
        result = risk_scoring_service.calculate_risk_score(
            [make_indicator(RiskIndicatorType.TIMING_ANOMALY)]
        )
        assert isinstance(result.rule_based_score, float)
