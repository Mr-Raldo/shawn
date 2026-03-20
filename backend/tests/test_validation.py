"""
Unit tests for Stage 1: Input Validation Service.

The validation service is a pure-logic component — no DB, no network.
"""
import pytest
from app.services.stage1_validation import ValidationService, validation_service
from app.schemas.claim_schemas import ClaimSubmissionRequest


def make_claim(**overrides):
    """Build a valid ClaimSubmissionRequest, with optional field overrides."""
    defaults = {
        "deceased_national_id": "ID12345678",
        "claimant_national_id": "ID87654321",
        "claimant_name": "Jane Doe",
        "claimant_relationship": "spouse",
        "submission_channel": "web",
    }
    defaults.update(overrides)
    return ClaimSubmissionRequest(**defaults)


# ── Happy path ────────────────────────────────────────────────────────────────

class TestValidClaimData:

    def test_fully_valid_claim_passes(self):
        claim = make_claim()
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is True
        assert errors == []

    def test_valid_claim_with_no_optional_fields(self):
        claim = ClaimSubmissionRequest(
            deceased_national_id="ID12345678",
            claimant_national_id="ID87654321",
            claimant_name="John Smith",
            claimant_relationship="child",
        )
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is True

    def test_valid_all_supported_channels(self):
        for channel in ["web", "mobile", "office", "partner_agency"]:
            claim = make_claim(submission_channel=channel)
            is_valid, errors = validation_service.validate_claim(claim)
            assert is_valid is True, f"Channel '{channel}' should be valid. Errors: {errors}"

    def test_valid_all_supported_relationships(self):
        for relationship in [
            "spouse", "child", "parent", "sibling",
            "legal_guardian", "executor", "dependent", "beneficiary"
        ]:
            claim = make_claim(claimant_relationship=relationship)
            is_valid, errors = validation_service.validate_claim(claim)
            assert is_valid is True, f"Relationship '{relationship}' should be valid. Errors: {errors}"

    def test_valid_with_device_info(self):
        claim = make_claim(device_info={"device_id": "abc", "os": "Android"})
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is True

    def test_valid_with_location_data(self):
        claim = make_claim(location_data={"country": "ZM", "city": "Lusaka"})
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is True

    def test_valid_alphanumeric_national_ids(self):
        claim = make_claim(
            deceased_national_id="NSSF00001",
            claimant_national_id="NSSF99999",
        )
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is True


# ── National ID validation ────────────────────────────────────────────────────

class TestNationalIDValidation:

    def test_deceased_id_too_short_fails(self):
        claim = make_claim(deceased_national_id="123")
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is False
        assert any("national ID" in e.lower() or "national id" in e.lower()
                   or "deceased" in e.lower() for e in errors)

    def test_claimant_id_too_short_fails(self):
        claim = make_claim(claimant_national_id="AB")
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is False

    def test_national_id_with_special_characters_fails(self):
        claim = make_claim(deceased_national_id="ID-1234#")
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is False

    def test_national_id_with_spaces_fails(self):
        claim = make_claim(deceased_national_id="ID 12345")
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is False

    def test_national_id_too_long_fails(self):
        long_id = "A" * 21  # max is 20
        claim = make_claim(deceased_national_id=long_id)
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is False

    def test_national_id_minimum_length(self):
        claim = make_claim(
            deceased_national_id="ABCDE",  # exactly 5 chars
            claimant_national_id="FGHIJ",
        )
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is True

    def test_national_id_maximum_length(self):
        claim = make_claim(
            deceased_national_id="A" * 20,  # exactly 20 chars
            claimant_national_id="B" * 20,
        )
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is True

    def test_both_national_ids_invalid(self):
        claim = make_claim(deceased_national_id="X1", claimant_national_id="Y2")
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is False
        # Both should be flagged
        assert len(errors) >= 2


# ── Same person check ─────────────────────────────────────────────────────────

class TestSamePersonCheck:

    def test_same_deceased_and_claimant_fails(self):
        claim = make_claim(
            deceased_national_id="ID12345678",
            claimant_national_id="ID12345678",
        )
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is False
        assert any("same person" in e.lower() for e in errors)

    def test_different_national_ids_pass(self):
        claim = make_claim(
            deceased_national_id="ID11111111",
            claimant_national_id="ID22222222",
        )
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is True


# ── Claimant name validation ──────────────────────────────────────────────────

class TestClaimantNameValidation:

    def test_single_character_name_fails(self):
        claim = make_claim(claimant_name="J")
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is False
        assert any("name" in e.lower() for e in errors)

    def test_empty_name_fails(self):
        # Pydantic min_length=1 will catch this before the service
        with pytest.raises(Exception):
            make_claim(claimant_name="")

    def test_whitespace_only_name_fails(self):
        claim = make_claim(claimant_name="  ")
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is False

    def test_two_char_name_passes(self):
        claim = make_claim(claimant_name="Jo")
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is True

    def test_long_valid_name_passes(self):
        claim = make_claim(claimant_name="Mary-Jane Elizabeth Doe-Smith")
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is True


# ── Relationship validation ───────────────────────────────────────────────────

class TestRelationshipValidation:

    def test_friend_relationship_fails(self):
        claim = make_claim(claimant_relationship="friend")
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is False
        assert any("relationship" in e.lower() for e in errors)

    def test_colleague_relationship_fails(self):
        claim = make_claim(claimant_relationship="colleague")
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is False

    def test_empty_relationship_fails(self):
        with pytest.raises(Exception):
            make_claim(claimant_relationship="")

    def test_case_insensitive_relationship(self):
        """Relationships should be case-insensitive."""
        for rel in ["SPOUSE", "Spouse", "spouse", "CHILD", "Child"]:
            claim = make_claim(claimant_relationship=rel)
            is_valid, errors = validation_service.validate_claim(claim)
            assert is_valid is True, f"'{rel}' should be valid. Errors: {errors}"


# ── Submission channel validation ─────────────────────────────────────────────

class TestSubmissionChannelValidation:

    def test_invalid_channel_fails(self):
        claim = make_claim(submission_channel="fax")
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is False
        assert any("channel" in e.lower() for e in errors)

    def test_no_channel_defaults_to_web(self):
        # submission_channel defaults to "web" in the schema
        claim = ClaimSubmissionRequest(
            deceased_national_id="ID12345678",
            claimant_national_id="ID87654321",
            claimant_name="Jane Doe",
            claimant_relationship="spouse",
        )
        assert claim.submission_channel == "web"
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is True

    def test_case_insensitive_channel(self):
        for channel in ["WEB", "Web", "MOBILE", "Mobile"]:
            claim = make_claim(submission_channel=channel)
            is_valid, errors = validation_service.validate_claim(claim)
            assert is_valid is True, f"'{channel}' should be valid. Errors: {errors}"


# ── Multiple errors ───────────────────────────────────────────────────────────

class TestMultipleValidationErrors:

    def test_multiple_errors_collected(self):
        """All errors should be collected, not just the first."""
        claim = make_claim(
            deceased_national_id="X",      # invalid format
            claimant_national_id="X",      # invalid format (and same)
            claimant_name="J",             # too short
            claimant_relationship="friend",  # invalid
            submission_channel="fax",      # invalid
        )
        is_valid, errors = validation_service.validate_claim(claim)
        assert is_valid is False
        assert len(errors) >= 4  # multiple errors collected

    def test_errors_are_strings(self):
        claim = make_claim(deceased_national_id="X")
        _, errors = validation_service.validate_claim(claim)
        for error in errors:
            assert isinstance(error, str)


# ── ValidationService instantiation ──────────────────────────────────────────

class TestValidationServiceInstance:

    def test_module_level_singleton_available(self):
        assert validation_service is not None
        assert isinstance(validation_service, ValidationService)

    def test_national_id_pattern_compiled(self):
        svc = ValidationService()
        assert svc.national_id_pattern is not None

    def test_validate_national_id_helper(self):
        svc = ValidationService()
        assert svc._validate_national_id("ID12345678") is True
        assert svc._validate_national_id("AB") is False
        assert svc._validate_national_id("") is False
        assert svc._validate_national_id(None) is False

    def test_validate_relationship_helper(self):
        svc = ValidationService()
        assert svc._validate_relationship("spouse") is True
        assert svc._validate_relationship("friend") is False
        assert svc._validate_relationship("") is False

    def test_validate_channel_helper(self):
        svc = ValidationService()
        assert svc._validate_submission_channel("web") is True
        assert svc._validate_submission_channel("fax") is False
