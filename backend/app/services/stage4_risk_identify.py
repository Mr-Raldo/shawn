"""
Stage 4: Risk Identification Service

Identifies fraud risk indicators based on verification results,
claim metadata, claimant history, and cross-reference analysis.

Risk Checks (13 total):
  1. Person alive in civil registry
  2. Major identity mismatch (NASA vs registry names)
  3. Minor identity mismatch
  4. Duplicate claims for same deceased
  5. Timing anomalies (too soon, too late, future death)
  6. Insufficient contributions
  7. Not eligible for benefits
  8. Claimant history flag (serial claimant pattern)
  9. Registry not found (potential fake identity)
  10. Suspicious relationship to deceased
  11. Geographic anomaly (unusual submission location)
  12. Multiple device claims (same device, different claims)
  13. Rapid succession claims (burst filing pattern)
  14. Cross-reference data mismatch (internal vs registry conflicts)
"""
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from app.database import get_db
from app.services.stage2_internal_verify import InternalVerificationResult
from app.services.stage3_registry_verify import RegistryVerificationResult
from app.utils import parse_datetime
from app.utils.constants import RiskIndicatorType, RiskSeverity
from app.models.risk import RiskIndicatorCreate

logger = logging.getLogger(__name__)

# Recognized valid relationships for NASA deceased benefit claims
VALID_RELATIONSHIPS = {
    "spouse", "wife", "husband",
    "child", "son", "daughter",
    "parent", "mother", "father",
}

# Relationships that are valid but considered distant/suspicious
DISTANT_RELATIONSHIPS = {
    "sibling", "brother", "sister",
    "cousin", "nephew", "niece",
    "uncle", "aunt", "grandchild",
    "grandson", "granddaughter",
    "friend", "colleague", "coworker",
    "neighbor", "caretaker", "guardian",
    "other",
}

# Maximum number of distinct deceased persons a single claimant
# can claim for before being flagged
CLAIMANT_MAX_DISTINCT_DECEASED = 2

# Time window for rapid succession detection (days)
RAPID_SUCCESSION_WINDOW_DAYS = 30

# Maximum claims in rapid succession window before flagging
RAPID_SUCCESSION_MAX_CLAIMS = 2


class RiskIdentificationService:
    """Service for identifying fraud risk indicators"""

    def __init__(self):
        self.db = get_db()

    def identify_risks(
        self,
        claim_id: str,
        internal_result: InternalVerificationResult,
        registry_result: RegistryVerificationResult,
        submission_date: datetime,
        claim_data: Optional[Dict[str, Any]] = None
    ) -> List[RiskIndicatorCreate]:
        """
        Identify all fraud risk indicators based on verification results
        and claim metadata.

        Args:
            claim_id: UUID of the claim
            internal_result: Result from Stage 2 internal verification
            registry_result: Result from Stage 3 registry verification
            submission_date: When the claim was submitted
            claim_data: Full claim submission data (for metadata checks)

        Returns:
            List of identified risk indicators
        """
        risk_indicators = []

        try:
            # ── Existing checks (1-7) ──────────────────────────────

            # Risk 1: Person is alive in civil registry
            self._check_alive_in_registry(
                claim_id, registry_result, risk_indicators
            )

            # Risk 2 & 3: Identity mismatch (major or minor)
            self._check_identity_mismatch(
                claim_id, registry_result, internal_result, risk_indicators
            )

            # Risk 4: Duplicate claims
            self._check_duplicate_claims(
                claim_id, internal_result, risk_indicators
            )

            # Risk 5: Timing anomalies
            if internal_result.contributor_exists and internal_result.contributor_data:
                timing_risks = self._check_timing_anomalies(
                    claim_id, submission_date, internal_result.contributor_data
                )
                risk_indicators.extend(timing_risks)

            # Risk 6: Insufficient contributions
            self._check_insufficient_contributions(
                claim_id, internal_result, risk_indicators
            )

            # Risk 7: Not eligible (internal — contributor's own benefit eligibility)
            self._check_not_eligible(
                claim_id, internal_result, risk_indicators
            )

            # Risk 7b: Claimant not registered as spouse/child in civil registry
            self._check_claimant_not_registered(
                claim_id, registry_result, risk_indicators
            )

            # ── New checks (8-14) ──────────────────────────────────

            if claim_data:
                claimant_national_id = claim_data.get("claimant_national_id")
                deceased_national_id = claim_data.get("deceased_national_id")

                # Risk 8: Claimant history flag (serial claimant)
                if claimant_national_id:
                    self._check_claimant_history(
                        claim_id, claimant_national_id, deceased_national_id,
                        risk_indicators
                    )

                # Risk 9: Registry not found
                self._check_registry_not_found(
                    claim_id, registry_result, risk_indicators
                )

                # Risk 10: Suspicious relationship
                relationship = claim_data.get("claimant_relationship")
                if relationship:
                    self._check_suspicious_relationship(
                        claim_id, relationship, risk_indicators
                    )

                # Risk 11: Geographic anomaly
                location_data = claim_data.get("location_data")
                contributor_data = internal_result.contributor_data
                if location_data and contributor_data:
                    self._check_geographic_anomaly(
                        claim_id, location_data, contributor_data, risk_indicators
                    )

                # Risk 12: Multiple device claims
                device_info = claim_data.get("device_info")
                if device_info and claimant_national_id:
                    self._check_multiple_device_claims(
                        claim_id, device_info, claimant_national_id, risk_indicators
                    )

                # Risk 13: Rapid succession claims
                if claimant_national_id:
                    self._check_rapid_succession(
                        claim_id, claimant_national_id, submission_date,
                        risk_indicators
                    )

                # Risk 14: Cross-reference data mismatch
                if internal_result.contributor_data and registry_result.registry_response:
                    self._check_cross_reference_mismatch(
                        claim_id, internal_result.contributor_data,
                        registry_result, risk_indicators
                    )

            logger.info(
                f"Risk identification completed for claim {claim_id} - "
                f"Found {len(risk_indicators)} indicators"
            )
            return risk_indicators

        except Exception as e:
            logger.error(f"Risk identification failed: {str(e)}")
            # Return what we have so far rather than failing entirely
            return risk_indicators

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Existing Risk Checks (1-7)
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def _check_alive_in_registry(
        self,
        claim_id: str,
        registry_result: RegistryVerificationResult,
        indicators: List[RiskIndicatorCreate]
    ) -> None:
        """Risk 1: Person is flagged as alive in civil registry"""
        if registry_result.is_alive_in_registry:
            indicators.append(
                RiskIndicatorCreate(
                    claim_id=claim_id,
                    indicator_type=RiskIndicatorType.ALIVE_IN_REGISTRY,
                    severity=RiskSeverity.HIGH,
                    description="Civil registry indicates person is still alive"
                )
            )

    def _check_identity_mismatch(
        self,
        claim_id: str,
        registry_result: RegistryVerificationResult,
        internal_result: InternalVerificationResult,
        indicators: List[RiskIndicatorCreate]
    ) -> None:
        """Risk 2 & 3: Identity mismatch between NASA records and registry"""
        if not registry_result.identity_matches and registry_result.verified:
            # Determine severity by comparing names
            nasa_name = ""
            registry_name = ""

            if internal_result.contributor_data:
                nasa_name = internal_result.contributor_data.get("full_name", "").lower().strip()
            if (registry_result.registry_response and
                    registry_result.registry_response.person_details):
                registry_name = registry_result.registry_response.person_details.full_name.lower().strip()

            # Check if at least one word overlaps (minor) vs zero overlap (major)
            nasa_words = set(nasa_name.split()) if nasa_name else set()
            registry_words = set(registry_name.split()) if registry_name else set()
            common = nasa_words & registry_words

            if len(common) >= 1:
                # Some overlap — minor mismatch
                indicators.append(
                    RiskIndicatorCreate(
                        claim_id=claim_id,
                        indicator_type=RiskIndicatorType.MINOR_IDENTITY_MISMATCH,
                        severity=RiskSeverity.MEDIUM,
                        description=(
                            f"Partial name mismatch - NASA: '{nasa_name}', "
                            f"Registry: '{registry_name}' (shared: {common})"
                        )
                    )
                )
            else:
                # Zero overlap — major mismatch
                indicators.append(
                    RiskIndicatorCreate(
                        claim_id=claim_id,
                        indicator_type=RiskIndicatorType.MAJOR_IDENTITY_MISMATCH,
                        severity=RiskSeverity.HIGH,
                        description=(
                            f"Name in NASA records does not match civil registry - "
                            f"NASA: '{nasa_name}', Registry: '{registry_name}'"
                        )
                    )
                )

    def _check_duplicate_claims(
        self,
        claim_id: str,
        internal_result: InternalVerificationResult,
        indicators: List[RiskIndicatorCreate]
    ) -> None:
        """Risk 4: Duplicate claims for same deceased person"""
        if internal_result.duplicate_claims:
            for duplicate in internal_result.duplicate_claims:
                indicators.append(
                    RiskIndicatorCreate(
                        claim_id=claim_id,
                        indicator_type=RiskIndicatorType.DUPLICATE_CLAIM,
                        severity=RiskSeverity.HIGH,
                        description=(
                            f"Existing claim found: {duplicate.get('claim_number')} "
                            f"with status {duplicate.get('status')}"
                        )
                    )
                )

    def _check_timing_anomalies(
        self,
        claim_id: str,
        submission_date: datetime,
        contributor_data: dict
    ) -> List[RiskIndicatorCreate]:
        """
        Risk 5: Check for suspicious timing patterns

        Detects:
          - Claim submitted before death (future death date)
          - Claim submitted same day as death (< 1 day)
          - Claim submitted very long after death (> 5 years)
        """
        timing_risks = []

        try:
            date_of_death = contributor_data.get("date_of_death")
            if not date_of_death:
                return timing_risks

            # Parse date if it's a string
            if isinstance(date_of_death, str):
                date_of_death = parse_datetime(date_of_death)

            # If date_of_death is just a date, convert to datetime
            if hasattr(date_of_death, 'year') and not hasattr(date_of_death, 'hour'):
                from datetime import date
                if isinstance(date_of_death, date):
                    date_of_death = datetime.combine(
                        date_of_death, datetime.min.time()
                    )

            if not (hasattr(submission_date, 'year') and hasattr(date_of_death, 'year')):
                return timing_risks

            time_diff = submission_date - date_of_death

            # Anomaly: Future date of death (most suspicious)
            if time_diff < timedelta(days=0):
                timing_risks.append(
                    RiskIndicatorCreate(
                        claim_id=claim_id,
                        indicator_type=RiskIndicatorType.TIMING_ANOMALY,
                        severity=RiskSeverity.HIGH,
                        description="Date of death is in the future"
                    )
                )

            # Anomaly: Claim submitted too soon after death (< 1 day)
            elif time_diff < timedelta(days=1):
                timing_risks.append(
                    RiskIndicatorCreate(
                        claim_id=claim_id,
                        indicator_type=RiskIndicatorType.TIMING_ANOMALY,
                        severity=RiskSeverity.MEDIUM,
                        description=(
                            f"Claim submitted unusually soon after death "
                            f"({time_diff.days} days)"
                        )
                    )
                )

            # Anomaly: Claim submitted very long after death (> 5 years)
            elif time_diff > timedelta(days=365 * 5):
                timing_risks.append(
                    RiskIndicatorCreate(
                        claim_id=claim_id,
                        indicator_type=RiskIndicatorType.TIMING_ANOMALY,
                        severity=RiskSeverity.LOW,
                        description=(
                            f"Claim submitted long after death "
                            f"({time_diff.days // 365} years)"
                        )
                    )
                )

        except Exception as e:
            logger.error(f"Error checking timing anomalies: {str(e)}")

        return timing_risks

    def _check_insufficient_contributions(
        self,
        claim_id: str,
        internal_result: InternalVerificationResult,
        indicators: List[RiskIndicatorCreate]
    ) -> None:
        """Risk 6: Contributor has insufficient contribution history"""
        if (internal_result.contributor_exists and
                not internal_result.has_sufficient_contributions):
            indicators.append(
                RiskIndicatorCreate(
                    claim_id=claim_id,
                    indicator_type=RiskIndicatorType.CONTRIBUTION_INSUFFICIENT,
                    severity=RiskSeverity.MEDIUM,
                    description="Contributor has insufficient contribution history"
                )
            )

    def _check_not_eligible(
        self,
        claim_id: str,
        internal_result: InternalVerificationResult,
        indicators: List[RiskIndicatorCreate]
    ) -> None:
        """Risk 7: Contributor is not eligible for deceased benefits"""
        if (internal_result.contributor_exists and
                not internal_result.is_eligible):
            indicators.append(
                RiskIndicatorCreate(
                    claim_id=claim_id,
                    indicator_type=RiskIndicatorType.NOT_ELIGIBLE,
                    severity=RiskSeverity.HIGH,
                    description="Contributor is not eligible for deceased benefits"
                )
            )

    def _check_claimant_not_registered(
        self,
        claim_id: str,
        registry_result: RegistryVerificationResult,
        indicators: List[RiskIndicatorCreate]
    ) -> None:
        """Risk 7b: Claimant is not registered as eligible beneficiary in civil registry"""
        if registry_result.claimant_eligible is False:
            indicators.append(
                RiskIndicatorCreate(
                    claim_id=claim_id,
                    indicator_type=RiskIndicatorType.NOT_ELIGIBLE,
                    severity=RiskSeverity.HIGH,
                    description=(
                        registry_result.eligibility_reason
                        or "Claimant is not registered as a spouse or child of the deceased in the civil registry"
                    )
                )
            )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # New Risk Checks (8-14)
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def _check_claimant_history(
        self,
        claim_id: str,
        claimant_national_id: str,
        deceased_national_id: str,
        indicators: List[RiskIndicatorCreate]
    ) -> None:
        """
        Risk 8: Claimant history flag — serial claimant pattern.

        Flags when a single claimant has filed claims for multiple
        different deceased persons, which is a common fraud pattern.
        """
        try:
            response = (
                self.db.table("claims")
                .select("deceased_national_id")
                .eq("claimant_national_id", claimant_national_id)
                .execute()
            )

            if not response.data:
                return

            # Count distinct deceased persons this claimant has claimed for
            distinct_deceased = set()
            for claim in response.data:
                did = claim.get("deceased_national_id")
                if did:
                    distinct_deceased.add(did)

            # Exclude the current deceased (we want prior history)
            distinct_deceased.discard(deceased_national_id)

            if len(distinct_deceased) >= CLAIMANT_MAX_DISTINCT_DECEASED:
                indicators.append(
                    RiskIndicatorCreate(
                        claim_id=claim_id,
                        indicator_type=RiskIndicatorType.CLAIMANT_HISTORY_FLAG,
                        severity=RiskSeverity.HIGH if len(distinct_deceased) >= 3 else RiskSeverity.MEDIUM,
                        description=(
                            f"Claimant has filed claims for {len(distinct_deceased)} "
                            f"other deceased persons — possible serial claimant"
                        )
                    )
                )

        except Exception as e:
            logger.error(f"Error checking claimant history: {str(e)}")

    def _check_registry_not_found(
        self,
        claim_id: str,
        registry_result: RegistryVerificationResult,
        indicators: List[RiskIndicatorCreate]
    ) -> None:
        """
        Risk 9: Person not found in civil registry at all.

        If the deceased's national ID doesn't exist in the civil registry,
        it could indicate a fabricated identity.
        """
        if not registry_result.verified and not registry_result.is_alive_in_registry:
            indicators.append(
                RiskIndicatorCreate(
                    claim_id=claim_id,
                    indicator_type=RiskIndicatorType.REGISTRY_NOT_FOUND,
                    severity=RiskSeverity.HIGH,
                    description=(
                        "Deceased person's national ID was not found in the "
                        "civil registry — possible fabricated identity"
                    )
                )
            )

    def _check_suspicious_relationship(
        self,
        claim_id: str,
        relationship: str,
        indicators: List[RiskIndicatorCreate]
    ) -> None:
        """
        Risk 10: Suspicious or unrecognized claimant relationship.

        NASA deceased benefits are primarily for immediate family.
        Distant or unrecognized relationships are flagged.
        """
        normalized = relationship.lower().strip()

        if normalized in VALID_RELATIONSHIPS:
            return  # Immediate family — no flag

        if normalized in DISTANT_RELATIONSHIPS:
            indicators.append(
                RiskIndicatorCreate(
                    claim_id=claim_id,
                    indicator_type=RiskIndicatorType.RELATIONSHIP_SUSPICIOUS,
                    severity=RiskSeverity.MEDIUM,
                    description=(
                        f"Claimant relationship '{relationship}' is distant — "
                        f"benefits are typically for immediate family"
                    )
                )
            )
        else:
            # Completely unrecognized relationship
            indicators.append(
                RiskIndicatorCreate(
                    claim_id=claim_id,
                    indicator_type=RiskIndicatorType.RELATIONSHIP_SUSPICIOUS,
                    severity=RiskSeverity.HIGH,
                    description=(
                        f"Claimant relationship '{relationship}' is not a "
                        f"recognized beneficiary category"
                    )
                )
            )

    def _check_geographic_anomaly(
        self,
        claim_id: str,
        location_data: Dict[str, Any],
        contributor_data: Dict[str, Any],
        indicators: List[RiskIndicatorCreate]
    ) -> None:
        """
        Risk 11: Geographic anomaly detection.

        Flags when the claim submission location doesn't match
        the deceased's registered country/region, or when the
        submission originates from a known high-risk jurisdiction.
        """
        try:
            submission_country = (
                location_data.get("country", "").lower().strip()
            )
            contributor_country = (
                contributor_data.get("country", "").lower().strip()
            )

            if not submission_country:
                return

            # Check country mismatch
            if contributor_country and submission_country != contributor_country:
                indicators.append(
                    RiskIndicatorCreate(
                        claim_id=claim_id,
                        indicator_type=RiskIndicatorType.GEOGRAPHIC_ANOMALY,
                        severity=RiskSeverity.MEDIUM,
                        description=(
                            f"Claim submitted from '{submission_country}' but "
                            f"deceased was registered in '{contributor_country}'"
                        )
                    )
                )

            # Check if VPN/proxy flag is present in location data
            if location_data.get("is_vpn") or location_data.get("is_proxy"):
                indicators.append(
                    RiskIndicatorCreate(
                        claim_id=claim_id,
                        indicator_type=RiskIndicatorType.GEOGRAPHIC_ANOMALY,
                        severity=RiskSeverity.MEDIUM,
                        description="Claim submitted through a VPN or proxy service"
                    )
                )

        except Exception as e:
            logger.error(f"Error checking geographic anomaly: {str(e)}")

    def _check_multiple_device_claims(
        self,
        claim_id: str,
        device_info: Dict[str, Any],
        claimant_national_id: str,
        indicators: List[RiskIndicatorCreate]
    ) -> None:
        """
        Risk 12: Multiple device claims — same device fingerprint
        used across different claimants.

        Detects when a single device is being used to submit claims
        by multiple different claimant identities, which suggests
        a single actor impersonating multiple people.
        """
        try:
            device_fingerprint = device_info.get("fingerprint") or device_info.get("device_id")
            if not device_fingerprint:
                return

            # Query claims with the same device fingerprint
            response = (
                self.db.table("claims")
                .select("claimant_national_id, device_info")
                .execute()
            )

            if not response.data:
                return

            # Find claims from other claimants with the same device
            other_claimants_same_device = set()
            for claim in response.data:
                claim_device = claim.get("device_info") or {}
                claim_fp = claim_device.get("fingerprint") or claim_device.get("device_id")
                claim_claimant = claim.get("claimant_national_id")

                if (claim_fp == device_fingerprint and
                        claim_claimant and
                        claim_claimant != claimant_national_id):
                    other_claimants_same_device.add(claim_claimant)

            if other_claimants_same_device:
                indicators.append(
                    RiskIndicatorCreate(
                        claim_id=claim_id,
                        indicator_type=RiskIndicatorType.MULTIPLE_DEVICE_CLAIMS,
                        severity=RiskSeverity.HIGH,
                        description=(
                            f"Same device used by {len(other_claimants_same_device)} "
                            f"other claimant(s) — possible single actor with "
                            f"multiple identities"
                        )
                    )
                )

        except Exception as e:
            logger.error(f"Error checking multiple device claims: {str(e)}")

    def _check_rapid_succession(
        self,
        claim_id: str,
        claimant_national_id: str,
        submission_date: datetime,
        indicators: List[RiskIndicatorCreate]
    ) -> None:
        """
        Risk 13: Rapid succession claims — same claimant filing
        multiple claims in a short time window.

        Detects burst filing patterns where someone submits many
        claims within a configurable window (default 30 days).
        """
        try:
            window_start = submission_date - timedelta(days=RAPID_SUCCESSION_WINDOW_DAYS)

            response = (
                self.db.table("claims")
                .select("id, submission_date")
                .eq("claimant_national_id", claimant_national_id)
                .gte("submission_date", window_start.isoformat())
                .execute()
            )

            if not response.data:
                return

            # Exclude the current claim from the count
            recent_claims = [
                c for c in response.data if c.get("id") != claim_id
            ]

            if len(recent_claims) >= RAPID_SUCCESSION_MAX_CLAIMS:
                indicators.append(
                    RiskIndicatorCreate(
                        claim_id=claim_id,
                        indicator_type=RiskIndicatorType.RAPID_SUCCESSION_CLAIMS,
                        severity=RiskSeverity.HIGH,
                        description=(
                            f"Claimant submitted {len(recent_claims)} other claim(s) "
                            f"in the last {RAPID_SUCCESSION_WINDOW_DAYS} days — "
                            f"burst filing pattern detected"
                        )
                    )
                )

        except Exception as e:
            logger.error(f"Error checking rapid succession: {str(e)}")

    def _check_cross_reference_mismatch(
        self,
        claim_id: str,
        contributor_data: Dict[str, Any],
        registry_result: RegistryVerificationResult,
        indicators: List[RiskIndicatorCreate]
    ) -> None:
        """
        Risk 14: Cross-reference data mismatch between NASA internal
        records and civil registry records.

        Compares date of birth, gender, and nationality between the
        two sources. Discrepancies suggest data tampering or identity
        fraud.
        """
        try:
            if not registry_result.registry_response:
                return

            person_details = getattr(
                registry_result.registry_response, 'person_details', None
            )
            if not person_details:
                return

            mismatches = []

            # Compare date of birth
            internal_dob = contributor_data.get("date_of_birth", "")
            registry_dob = getattr(person_details, 'date_of_birth', "")

            if internal_dob and registry_dob:
                # Normalize both to string for comparison
                internal_dob_str = str(internal_dob).split("T")[0]
                registry_dob_str = str(registry_dob).split("T")[0]

                if internal_dob_str != registry_dob_str:
                    mismatches.append(
                        f"Date of birth — NASA: {internal_dob_str}, "
                        f"Registry: {registry_dob_str}"
                    )

            # Compare gender
            internal_gender = contributor_data.get("gender", "").lower().strip()
            registry_gender = getattr(person_details, 'gender', "")
            if registry_gender:
                registry_gender = str(registry_gender).lower().strip()

            if internal_gender and registry_gender and internal_gender != registry_gender:
                mismatches.append(
                    f"Gender — NASA: {internal_gender}, "
                    f"Registry: {registry_gender}"
                )

            # Compare nationality
            internal_nationality = contributor_data.get("nationality", "").lower().strip()
            registry_nationality = getattr(person_details, 'nationality', "")
            if registry_nationality:
                registry_nationality = str(registry_nationality).lower().strip()

            if (internal_nationality and registry_nationality and
                    internal_nationality != registry_nationality):
                mismatches.append(
                    f"Nationality — NASA: {internal_nationality}, "
                    f"Registry: {registry_nationality}"
                )

            if mismatches:
                severity = (
                    RiskSeverity.HIGH if len(mismatches) >= 2
                    else RiskSeverity.MEDIUM
                )
                indicators.append(
                    RiskIndicatorCreate(
                        claim_id=claim_id,
                        indicator_type=RiskIndicatorType.CROSS_REFERENCE_MISMATCH,
                        severity=severity,
                        description=(
                            f"Data conflicts between NASA and civil registry: "
                            f"{'; '.join(mismatches)}"
                        )
                    )
                )

        except Exception as e:
            logger.error(f"Error checking cross-reference mismatch: {str(e)}")


# Global risk identification service instance
risk_identification_service = RiskIdentificationService()
