"""
Stage 2: Internal Verification Service

Verifies claim against NASA's internal database
"""
import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from app.database import get_db
from app.utils import parse_datetime
from app.utils.exceptions import ContributorNotFoundException, DuplicateClaimException, DatabaseException

logger = logging.getLogger(__name__)


class InternalVerificationResult:
    """Result from internal verification"""

    def __init__(self):
        self.contributor_exists = False
        self.contributor_data: Optional[Dict] = None
        self.is_eligible = False
        self.has_sufficient_contributions = False
        self.duplicate_claims: List[Dict] = []
        self.issues: List[str] = []


class InternalVerificationService:
    """Service for verifying claims against NASA's internal database"""

    def __init__(self):
        self.db = get_db()
        self.minimum_contribution_months = 36  # 3 years minimum
        self.minimum_contribution_amount = 5000.00  # Minimum total contribution

    async def verify_claim(
        self,
        deceased_national_id: str,
        claimant_national_id: str,
        current_claim_id: str = None
    ) -> InternalVerificationResult:
        """
        Perform internal verification of claim

        Args:
            deceased_national_id: National ID of deceased person
            claimant_national_id: National ID of claimant

        Returns:
            InternalVerificationResult with verification details

        Raises:
            DatabaseException: If database query fails
        """
        result = InternalVerificationResult()

        try:
            # Step 1: Verify contributor exists
            contributor = await self._get_contributor(deceased_national_id)

            if not contributor:
                result.issues.append("Deceased person not found in NASA contributor records")
                logger.warning(f"Contributor not found: {deceased_national_id}")
                return result

            result.contributor_exists = True
            result.contributor_data = contributor

            # Step 2: Check eligibility
            if not contributor.get("is_eligible"):
                result.issues.append("Contributor is not eligible for benefits")
                logger.warning(f"Contributor not eligible: {deceased_national_id}")
            else:
                result.is_eligible = True

            # Step 3: Verify contribution history
            contribution_check = self._verify_contributions(contributor)
            if not contribution_check["sufficient"]:
                result.issues.append(contribution_check["message"])
                logger.warning(f"Insufficient contributions: {deceased_national_id}")
            else:
                result.has_sufficient_contributions = True

            # Step 4: Check for duplicate claims
            duplicates = await self._check_duplicate_claims(deceased_national_id, claimant_national_id, current_claim_id)
            if duplicates:
                result.duplicate_claims = duplicates
                result.issues.append(f"Found {len(duplicates)} existing claim(s) for this deceased person")
                logger.warning(f"Duplicate claims detected: {deceased_national_id} - {len(duplicates)} claims")

            logger.info(f"Internal verification completed for {deceased_national_id} - Issues: {len(result.issues)}")
            return result

        except Exception as e:
            logger.error(f"Internal verification failed: {str(e)}")
            raise DatabaseException(
                message="Internal verification failed",
                details={"deceased_id": deceased_national_id, "error": str(e)}
            )

    async def _get_contributor(self, national_id: str) -> Optional[Dict]:
        """Fetch contributor record from database"""
        try:
            response = (
                self.db.table("contributors")
                .select("*")
                .eq("national_id", national_id)
                .execute()
            )

            if response.data:
                return response.data[0]
            return None

        except Exception as e:
            logger.error(f"Failed to fetch contributor: {str(e)}")
            raise DatabaseException(
                message="Failed to fetch contributor",
                details={"national_id": national_id, "error": str(e)}
            )

    def _verify_contributions(self, contributor: Dict) -> Dict:
        """
        Verify if contributor has sufficient contribution history

        Args:
            contributor: Contributor record

        Returns:
            Dictionary with verification result and message
        """
        total_contributions = float(contributor.get("total_contributions", 0))
        start_date = contributor.get("contribution_start_date")
        end_date = contributor.get("contribution_end_date") or contributor.get("date_of_death")

        # Check minimum contribution amount
        if total_contributions < self.minimum_contribution_amount:
            return {
                "sufficient": False,
                "message": f"Total contributions ({total_contributions}) below minimum required ({self.minimum_contribution_amount})"
            }

        # Check contribution duration (if dates available)
        if start_date and end_date:
            # Parse dates if they're strings
            if isinstance(start_date, str):
                start_date = parse_datetime(start_date)
            if isinstance(end_date, str):
                end_date = parse_datetime(end_date)

            # Calculate months of contribution
            if hasattr(start_date, 'year') and hasattr(end_date, 'year'):
                months = (end_date.year - start_date.year) * 12 + (end_date.month - start_date.month)

                if months < self.minimum_contribution_months:
                    return {
                        "sufficient": False,
                        "message": f"Contribution period ({months} months) below minimum required ({self.minimum_contribution_months} months)"
                    }

        return {
            "sufficient": True,
            "message": "Contribution requirements met"
        }

    async def _check_duplicate_claims(
        self,
        deceased_national_id: str,
        claimant_national_id: str,
        current_claim_id: str = None
    ) -> List[Dict]:
        """
        Check for existing claims for the same deceased person

        Args:
            deceased_national_id: Deceased person's national ID
            claimant_national_id: Claimant's national ID
            current_claim_id: ID of the current claim to exclude from check

        Returns:
            List of existing claims (if any)
        """
        try:
            # Check for any existing claims for this deceased person
            query = (
                self.db.table("claims")
                .select("*")
                .eq("deceased_national_id", deceased_national_id)
            )
            if current_claim_id:
                query = query.neq("id", current_claim_id)
            response = query.execute()

            duplicates = []
            if response.data:
                for claim in response.data:
                    # Consider it a duplicate if:
                    # 1. Same deceased AND same claimant
                    # 2. Same deceased AND claim is already approved
                    if (claim["claimant_national_id"] == claimant_national_id or
                        claim["status"] == "approved"):
                        duplicates.append(claim)

            return duplicates

        except Exception as e:
            logger.error(f"Failed to check duplicate claims: {str(e)}")
            # Don't fail the entire verification, just log and return empty
            return []


# Global internal verification service instance
internal_verification_service = InternalVerificationService()
