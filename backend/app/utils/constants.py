"""
Application constants and enums
"""
from enum import Enum


class ClaimStatus(str, Enum):
    """Claim processing status"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    FLAGGED = "flagged"


class UserRole(str, Enum):
    """User roles for RBAC"""
    ADMIN = "admin"
    INVESTIGATOR = "investigator"
    OPERATOR = "operator"


class RiskSeverity(str, Enum):
    """Risk indicator severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class RiskLevel(str, Enum):
    """Overall risk assessment levels"""
    SAFE = "safe"
    SUSPICIOUS = "suspicious"
    LIKELY_FRAUD = "likely_fraud"


class AuditStatus(str, Enum):
    """Audit log status"""
    SUCCESS = "success"
    FAILURE = "failure"
    WARNING = "warning"


class RiskIndicatorType(str, Enum):
    """Types of risk indicators detected during processing"""
    ALIVE_IN_REGISTRY = "alive_in_registry"
    MAJOR_IDENTITY_MISMATCH = "major_identity_mismatch"
    MINOR_IDENTITY_MISMATCH = "minor_identity_mismatch"
    DUPLICATE_CLAIM = "duplicate_claim"
    TIMING_ANOMALY = "timing_anomaly"
    CLAIMANT_HISTORY_FLAG = "claimant_history_flag"
    CONTRIBUTION_INSUFFICIENT = "contribution_insufficient"
    NOT_ELIGIBLE = "not_eligible"
    REGISTRY_NOT_FOUND = "registry_not_found"
    RELATIONSHIP_SUSPICIOUS = "relationship_suspicious"
    GEOGRAPHIC_ANOMALY = "geographic_anomaly"
    MULTIPLE_DEVICE_CLAIMS = "multiple_device_claims"
    RAPID_SUCCESSION_CLAIMS = "rapid_succession_claims"
    CROSS_REFERENCE_MISMATCH = "cross_reference_mismatch"


class ProcessingStage(str, Enum):
    """Processing pipeline stages"""
    STAGE_1_VALIDATION = "stage_1_validation"
    STAGE_2_INTERNAL_VERIFY = "stage_2_internal_verify"
    STAGE_3_REGISTRY_VERIFY = "stage_3_registry_verify"
    STAGE_4_RISK_IDENTIFY = "stage_4_risk_identify"
    STAGE_5_RISK_SCORING = "stage_5_risk_scoring"
    STAGE_6_AI_FRAUD = "stage_6_ai_fraud"
    STAGE_7_DECISION_ENGINE = "stage_7_decision_engine"
    STAGE_8_DECISION_OUTCOME = "stage_8_decision_outcome"
    STAGE_9_AUDIT = "stage_9_audit"


# Risk Scoring Weights
RISK_SCORES = {
    RiskIndicatorType.ALIVE_IN_REGISTRY: 40,
    RiskIndicatorType.MAJOR_IDENTITY_MISMATCH: 35,
    RiskIndicatorType.DUPLICATE_CLAIM: 30,
    RiskIndicatorType.TIMING_ANOMALY: 20,
    RiskIndicatorType.MINOR_IDENTITY_MISMATCH: 10,
    RiskIndicatorType.CLAIMANT_HISTORY_FLAG: 15,
    RiskIndicatorType.CONTRIBUTION_INSUFFICIENT: 25,
    RiskIndicatorType.NOT_ELIGIBLE: 50,
    RiskIndicatorType.REGISTRY_NOT_FOUND: 30,
    RiskIndicatorType.RELATIONSHIP_SUSPICIOUS: 20,
    RiskIndicatorType.GEOGRAPHIC_ANOMALY: 15,
    RiskIndicatorType.MULTIPLE_DEVICE_CLAIMS: 25,
    RiskIndicatorType.RAPID_SUCCESSION_CLAIMS: 30,
    RiskIndicatorType.CROSS_REFERENCE_MISMATCH: 20,
}

# Risk Level Thresholds (based on combined score)
RISK_THRESHOLDS = {
    "safe": (0, 25),
    "suspicious": (26, 50),
    "likely_fraud": (51, 100),
}

# Decision Thresholds
DECISION_THRESHOLDS = {
    "approve": 25,      # Below this = auto approve
    "flag": 50,         # Between approve and reject = flag for investigation
    "reject": 51,       # Above this = auto reject
}

# AI Model Weight in Combined Score (0.0 to 1.0)
AI_MODEL_WEIGHT = 0.4
RULE_BASED_WEIGHT = 0.6
