"""
Contributor Registration API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from datetime import datetime, date
from app.schemas.contributor_schemas import (
    ContributorRegistrationRequest,
    ContributorRegistrationResponse,
    ContributorDetailResponse,
)
from app.auth.dependencies import require_operator
from app.database import get_db
from app.external.registry_client import registry_client
from typing import Optional
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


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


@router.post(
    "/register",
    response_model=ContributorRegistrationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register_contributor(
    request: ContributorRegistrationRequest,
    current_user: dict = Depends(require_operator),
    db=Depends(get_db),
):
    """
    Register a new contributor from the Civil Registry.

    An operator submits a national_id. The system:
    1. Queries MongoDB civil registry to verify the person exists
    2. Checks they are not already registered in Supabase contributors
    3. Creates a social_security_records entry
    4. Creates a contributors entry linked to the SS record
    """
    national_id = request.national_id

    try:
        # Step 1: Query civil registry (MongoDB)
        person_doc = await registry_client.get_person(national_id)

        if not person_doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Person with national ID '{national_id}' not found in civil registry",
            )

        # Step 2: Check if already registered as contributor
        existing = (
            db.table("contributors")
            .select("id")
            .eq("national_id", national_id)
            .execute()
        )
        if existing.data:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Contributor with national ID '{national_id}' is already registered",
            )

        # Step 3: Parse registry data
        full_name = person_doc["full_name"]
        dob = _parse_date(person_doc["date_of_birth"])
        dod = _parse_date(person_doc.get("date_of_death"))
        is_deceased = person_doc.get("is_deceased", False)

        # Step 4: Create social_security_records entry
        registration_date = date.today()
        employment_status = "deceased" if is_deceased else "active"

        ss_record = {
            "national_id": national_id,
            "contributor_name": full_name,
            "date_of_birth": dob.isoformat(),
            "registration_date": registration_date.isoformat(),
            "contribution_start_date": registration_date.isoformat(),
            "current_employment_status": employment_status,
            "total_contribution_months": 0,
            "total_contributions": 0.00,
            "is_eligible_for_benefits": False,
            "eligibility_notes": "Newly registered. No contributions yet.",
        }

        ss_response = db.table("social_security_records").insert(ss_record).execute()
        if not ss_response.data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create social security record",
            )

        ss_record_id = ss_response.data[0]["id"]

        # Step 5: Create contributors entry
        contributor_data = {
            "national_id": national_id,
            "full_name": full_name,
            "date_of_birth": dob.isoformat(),
            "date_of_death": dod.isoformat() if dod else None,
            "gender": person_doc.get("gender"),
            "nationality": person_doc.get("nationality"),
            "country": person_doc.get("country"),
            "ss_record_id": ss_record_id,
            "total_contributions": 0.00,
            "contribution_start_date": registration_date.isoformat(),
            "is_eligible": False,
            "eligibility_reason": "Newly registered. No contributions yet.",
        }

        contrib_response = db.table("contributors").insert(contributor_data).execute()
        if not contrib_response.data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create contributor record",
            )

        contributor_id = contrib_response.data[0]["id"]

        logger.info(
            f"Contributor registered: {national_id} ({full_name}) by {current_user['username']}"
        )

        return ContributorRegistrationResponse(
            contributor_id=contributor_id,
            national_id=national_id,
            full_name=full_name,
            ss_record_id=ss_record_id,
            message=f"Contributor '{full_name}' registered successfully",
            registered_at=datetime.utcnow(),
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Contributor registration failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to register contributor: {str(e)}",
        )


@router.get("/{national_id}", response_model=ContributorDetailResponse)
async def get_contributor(
    national_id: str,
    current_user: dict = Depends(require_operator),
    db=Depends(get_db),
):
    """
    Get contributor details by national ID
    """
    try:
        response = (
            db.table("contributors")
            .select("*")
            .eq("national_id", national_id)
            .execute()
        )

        if not response.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Contributor not found: {national_id}",
            )

        return response.data[0]

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to fetch contributor: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch contributor: {str(e)}",
        )
