"""
Civil Registry Service Client
Queries MongoDB Atlas civil registry database
"""
import logging
from typing import Optional
from datetime import date, datetime
from pydantic import BaseModel
from app.external.mongodb_client import get_civil_registry_collection
from app.utils.exceptions import RegistryServiceException

logger = logging.getLogger(__name__)


class RegistryPerson(BaseModel):
    """Person record from civil registry"""
    national_id: str
    full_name: str
    date_of_birth: date
    is_alive: bool
    date_of_death: Optional[date] = None
    gender: Optional[str] = None
    nationality: Optional[str] = None
    place_of_birth: Optional[str] = None


class RegistryVerificationResponse(BaseModel):
    """Response from registry verification"""
    national_id: str
    verified: bool
    is_alive: bool
    person_details: Optional[RegistryPerson] = None
    verification_date: datetime
    error_message: Optional[str] = None


def _parse_date(value) -> Optional[date]:
    """Convert MongoDB datetime or string to date"""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        return date.fromisoformat(value)
    return None


class CivilRegistryClient:
    """
    Civil Registry Service Client
    Queries MongoDB Atlas civil_registry collection
    """

    def __init__(self):
        self.collection = get_civil_registry_collection()

    async def verify_person(self, national_id: str) -> RegistryVerificationResponse:
        """
        Verify a person's status in the civil registry (MongoDB)
        """
        try:
            logger.info(f"Registry: Verifying person with ID {national_id}")

            doc = await self.collection.find_one({"national_id": national_id})

            if doc:
                is_alive = not doc.get("is_deceased", False)

                person = RegistryPerson(
                    national_id=doc["national_id"],
                    full_name=doc["full_name"],
                    date_of_birth=_parse_date(doc["date_of_birth"]),
                    is_alive=is_alive,
                    date_of_death=_parse_date(doc.get("date_of_death")),
                    gender=doc.get("gender"),
                    nationality=doc.get("nationality"),
                    place_of_birth=doc.get("place_of_birth"),
                )

                return RegistryVerificationResponse(
                    national_id=national_id,
                    verified=True,
                    is_alive=is_alive,
                    person_details=person,
                    verification_date=datetime.utcnow(),
                    error_message=None,
                )
            else:
                logger.warning(f"Registry: Person not found - {national_id}")
                return RegistryVerificationResponse(
                    national_id=national_id,
                    verified=False,
                    is_alive=False,
                    person_details=None,
                    verification_date=datetime.utcnow(),
                    error_message="Person not found in civil registry",
                )

        except Exception as e:
            logger.error(f"Registry error: {str(e)}")
            raise RegistryServiceException(
                message="Registry verification failed",
                details={"national_id": national_id, "error": str(e)},
            )

    async def get_person(self, national_id: str) -> Optional[dict]:
        """
        Fetch raw person document from MongoDB.
        Used by contributor registration to pull full civil registry data.
        """
        try:
            return await self.collection.find_one({"national_id": national_id})
        except Exception as e:
            logger.error(f"Failed to fetch person from registry: {e}")
            raise RegistryServiceException(
                message="Failed to query civil registry",
                details={"national_id": national_id, "error": str(e)},
            )


# Global registry client instance
registry_client = CivilRegistryClient()


async def verify_with_registry(national_id: str) -> RegistryVerificationResponse:
    """
    Convenience function to verify a person with the registry
    """
    return await registry_client.verify_person(national_id)
