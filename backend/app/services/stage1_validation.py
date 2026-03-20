"""
Stage 1: Input Validation Service

Validates format and completeness of claim submissions
"""
import logging
import re
from typing import Dict, List, Tuple
from datetime import datetime
from app.schemas.claim_schemas import ClaimSubmissionRequest
from app.utils.exceptions import ValidationException

logger = logging.getLogger(__name__)


class ValidationService:
    """Service for validating claim input data"""

    def __init__(self):
        # National ID format pattern (adjust based on your country's format)
        # This example accepts alphanumeric 5-20 characters
        self.national_id_pattern = re.compile(r'^[A-Z0-9]{5,20}$', re.IGNORECASE)

    def validate_claim(self, claim_data: ClaimSubmissionRequest) -> Tuple[bool, List[str]]:
        """
        Validate a claim submission

        Args:
            claim_data: Claim submission request data

        Returns:
            Tuple of (is_valid, list_of_errors)

        Raises:
            ValidationException: If validation fails critically
        """
        errors = []

        try:
            # Validate national IDs format
            if not self._validate_national_id(claim_data.deceased_national_id):
                errors.append("Invalid deceased national ID format")

            if not self._validate_national_id(claim_data.claimant_national_id):
                errors.append("Invalid claimant national ID format")

            # Validate that deceased and claimant are not the same person
            if claim_data.deceased_national_id == claim_data.claimant_national_id:
                errors.append("Claimant and deceased cannot be the same person")

            # Validate claimant name
            if not claim_data.claimant_name or len(claim_data.claimant_name.strip()) < 2:
                errors.append("Invalid claimant name")

            # Validate relationship
            if not self._validate_relationship(claim_data.claimant_relationship):
                errors.append("Invalid or unsupported relationship type")

            # Validate submission channel
            if claim_data.submission_channel:
                if not self._validate_submission_channel(claim_data.submission_channel):
                    errors.append("Invalid submission channel")

            # Validate device info structure (if provided)
            if claim_data.device_info:
                if not isinstance(claim_data.device_info, dict):
                    errors.append("Device info must be a valid JSON object")

            # Validate location data structure (if provided)
            if claim_data.location_data:
                if not isinstance(claim_data.location_data, dict):
                    errors.append("Location data must be a valid JSON object")

            is_valid = len(errors) == 0

            if is_valid:
                logger.info(f"Validation passed for claim - Deceased: {claim_data.deceased_national_id}")
            else:
                logger.warning(f"Validation failed for claim - Errors: {errors}")

            return is_valid, errors

        except Exception as e:
            logger.error(f"Validation service error: {str(e)}")
            raise ValidationException(
                message="Validation failed",
                details={"error": str(e)}
            )

    def _validate_national_id(self, national_id: str) -> bool:
        """Validate national ID format"""
        if not national_id:
            return False
        return bool(self.national_id_pattern.match(national_id))

    def _validate_relationship(self, relationship: str) -> bool:
        """
        Validate relationship type

        Only specific relationships are eligible for deceased benefits
        """
        # Only spouses and children are eligible claimants
        valid_relationships = ["spouse", "child"]
        return relationship.lower() in valid_relationships

    def _validate_submission_channel(self, channel: str) -> bool:
        """Validate submission channel"""
        valid_channels = ["web", "mobile", "office", "partner_agency"]
        return channel.lower() in valid_channels


# Global validation service instance
validation_service = ValidationService()
