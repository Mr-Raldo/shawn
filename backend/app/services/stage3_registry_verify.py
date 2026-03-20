"""
Stage 3: External Registry Verification Service

Verifies deceased status with National Civil Registry and checks
that the claimant is an eligible beneficiary (spouse or child).
"""
import logging
from typing import Dict, List, Optional
from app.external.registry_client import verify_with_registry, RegistryVerificationResponse
from app.external.mongodb_client import get_civil_registry_collection
from app.utils.exceptions import RegistryServiceException

logger = logging.getLogger(__name__)


class RegistryVerificationResult:
    """Result from registry verification"""

    def __init__(self):
        self.verified = False
        self.is_alive_in_registry = False
        self.registry_response: RegistryVerificationResponse = None
        self.identity_matches = True
        self.claimant_eligible: Optional[bool] = None   # None = not checked
        self.eligibility_reason: str = ""
        self.issues: List[str] = []


class RegistryVerificationService:
    """Service for verifying person status with civil registry"""

    async def verify_with_registry(
        self,
        deceased_national_id: str,
        expected_full_name: str,
        claimant_national_id: str = None,
        claimant_relationship: str = None,
    ) -> RegistryVerificationResult:
        """
        Verify deceased person's status with civil registry, and optionally
        confirm the claimant is a registered spouse or child of the deceased.
        """
        result = RegistryVerificationResult()

        try:
            # Call civil registry API (deceased lookup)
            registry_response = await verify_with_registry(deceased_national_id)
            result.registry_response = registry_response

            if not registry_response.verified:
                result.issues.append("Person not found in civil registry")
                logger.warning(f"Person not found in registry: {deceased_national_id}")
                return result

            result.verified = True

            if registry_response.is_alive:
                result.is_alive_in_registry = True
                result.issues.append("CRITICAL: Person is registered as ALIVE in civil registry")
                logger.critical(
                    f"FRAUD ALERT: Person marked as alive in registry: {deceased_national_id}"
                )

            if registry_response.person_details:
                identity_check = self._verify_identity(
                    expected_full_name,
                    registry_response.person_details.full_name
                )
                if not identity_check["matches"]:
                    result.identity_matches = False
                    result.issues.append(f"Identity mismatch: {identity_check['message']}")
                    logger.warning(
                        f"Identity mismatch for {deceased_national_id}: {identity_check['message']}"
                    )

            # Claimant eligibility check (spouse or child)
            if claimant_national_id and claimant_relationship:
                eligible, reason = await self._verify_claimant_eligibility(
                    deceased_national_id,
                    claimant_national_id,
                    claimant_relationship.lower(),
                )
                result.claimant_eligible = eligible
                result.eligibility_reason = reason
                if not eligible:
                    result.issues.append(f"Claimant eligibility failed: {reason}")
                    logger.warning(
                        f"Eligibility check failed for claimant {claimant_national_id} "
                        f"on deceased {deceased_national_id}: {reason}"
                    )

            logger.info(
                f"Registry verification completed for {deceased_national_id} "
                f"- Alive: {result.is_alive_in_registry} "
                f"- Eligible: {result.claimant_eligible}"
            )
            return result

        except RegistryServiceException as e:
            logger.error(f"Registry verification failed: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in registry verification: {str(e)}")
            raise RegistryServiceException(
                message="Registry verification failed unexpectedly",
                details={"national_id": deceased_national_id, "error": str(e)}
            )

    async def _verify_claimant_eligibility(
        self,
        deceased_national_id: str,
        claimant_national_id: str,
        relationship: str,
    ):
        """
        Look up the deceased's civil registry record and confirm the claimant
        appears as the registered spouse or child.

        Returns: (eligible: bool, reason: str)
        """
        try:
            collection = get_civil_registry_collection()
            doc = await collection.find_one({"national_id": deceased_national_id})

            if not doc:
                return False, "Deceased not found in civil registry"

            if relationship == "spouse":
                spouse = doc.get("spouse")
                if not spouse or not isinstance(spouse, dict):
                    return False, "Deceased has no registered spouse in civil registry"
                if spouse.get("national_id") == claimant_national_id:
                    return True, "Claimant confirmed as registered spouse"
                return (
                    False,
                    "Claimant national ID does not match the registered spouse record"
                )

            elif relationship == "child":
                children = doc.get("children") or []
                child_ids = [c.get("national_id") for c in children if isinstance(c, dict)]
                if claimant_national_id in child_ids:
                    return True, "Claimant confirmed as registered child"
                if not children:
                    return False, "Deceased has no registered children in civil registry"
                return (
                    False,
                    "Claimant national ID does not match any registered child of the deceased"
                )

            return False, f"Relationship '{relationship}' is not an eligible claim type"

        except Exception as e:
            logger.error(f"Eligibility check error: {e}")
            # Don't hard-fail the whole pipeline on a check error — flag it
            return None, f"Eligibility check could not be completed: {e}"

    def _verify_identity(self, expected_name: str, registry_name: str) -> Dict:
        expected_normalized = self._normalize_name(expected_name)
        registry_normalized = self._normalize_name(registry_name)

        if expected_normalized == registry_normalized:
            return {"matches": True, "message": "Names match exactly"}

        if (expected_normalized in registry_normalized or
                registry_normalized in expected_normalized):
            return {"matches": True, "message": "Names match partially (likely same person)"}

        expected_words = set(expected_normalized.split())
        registry_words = set(registry_normalized.split())
        common_words = expected_words.intersection(registry_words)

        if len(common_words) >= 2:
            return {"matches": True, "message": "Names sufficiently similar"}

        return {
            "matches": False,
            "message": f"Name mismatch - NASA: '{expected_name}', Registry: '{registry_name}'"
        }

    def _normalize_name(self, name: str) -> str:
        return name.lower().strip()


# Global registry verification service instance
registry_verification_service = RegistryVerificationService()
