"""
Civil Registry CRUD API Endpoints
Manages citizens in MongoDB Atlas civil_registry collection.
No authentication required (separate department system).
"""
from fastapi import APIRouter, HTTPException, Query, status
from datetime import datetime, date
from typing import Optional
import logging
import math

from app.schemas.registry_schemas import (
    CitizenCreateRequest,
    CitizenUpdateRequest,
    CitizenResponse,
    CitizenListResponse,
)
from app.external.mongodb_client import get_civil_registry_collection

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


def _parse_spouse(raw) -> Optional[dict]:
    if not raw or not isinstance(raw, dict):
        return None
    dob = raw.get("date_of_birth")
    return {
        "national_id": raw.get("national_id", ""),
        "full_name": raw.get("full_name", ""),
        "date_of_birth": _parse_date(dob),
        "suffix": raw.get("suffix"),
    }


def _parse_children(raw) -> list:
    if not raw or not isinstance(raw, list):
        return []
    result = []
    for c in raw:
        if isinstance(c, dict):
            result.append({
                "national_id": c.get("national_id", ""),
                "full_name": c.get("full_name", ""),
                "date_of_birth": _parse_date(c.get("date_of_birth")),
            })
    return result


def _doc_to_response(doc: dict) -> CitizenResponse:
    """Convert a MongoDB document to a CitizenResponse"""
    from app.schemas.registry_schemas import SpouseInfo, ChildInfo

    raw_spouse = _parse_spouse(doc.get("spouse"))
    raw_children = _parse_children(doc.get("children", []))

    spouse = SpouseInfo(**raw_spouse) if raw_spouse else None
    children = [ChildInfo(**c) for c in raw_children]

    return CitizenResponse(
        national_id=doc["national_id"],
        full_name=doc["full_name"],
        date_of_birth=_parse_date(doc["date_of_birth"]),
        gender=doc.get("gender"),
        place_of_birth=doc.get("place_of_birth"),
        address=doc.get("address"),
        phone_number=doc.get("phone_number"),
        is_deceased=doc.get("is_deceased", False),
        date_of_death=_parse_date(doc.get("date_of_death")),
        cause_of_death=doc.get("cause_of_death"),
        marital_status=doc.get("marital_status"),
        spouse=spouse,
        children=children,
        created_at=doc.get("created_at"),
        updated_at=doc.get("updated_at"),
    )


@router.get("/citizens", response_model=CitizenListResponse)
async def list_citizens(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    search: Optional[str] = Query(None, description="Search by name or national_id"),
    status_filter: Optional[str] = Query(
        None,
        description="Filter: 'alive', 'deceased', or omit for all",
    ),
):
    """List citizens with pagination, search, and alive/deceased filter"""
    try:
        collection = get_civil_registry_collection()

        query = {}

        # Search filter
        if search:
            query["$or"] = [
                {"full_name": {"$regex": search, "$options": "i"}},
                {"national_id": {"$regex": search, "$options": "i"}},
            ]

        # Alive / deceased filter
        if status_filter == "alive":
            query["is_deceased"] = {"$ne": True}
        elif status_filter == "deceased":
            query["is_deceased"] = True

        # Count total matching docs
        total = await collection.count_documents(query)

        # Fetch page
        skip = (page - 1) * page_size
        cursor = collection.find(query).sort("full_name", 1).skip(skip).limit(page_size)
        docs = await cursor.to_list(length=page_size)

        citizens = [_doc_to_response(doc) for doc in docs]

        return CitizenListResponse(
            total=total,
            page=page,
            page_size=page_size,
            citizens=citizens,
        )

    except Exception as e:
        logger.error(f"Failed to list citizens: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list citizens: {str(e)}",
        )


@router.get("/citizens/{national_id}", response_model=CitizenResponse)
async def get_citizen(national_id: str):
    """Get a single citizen by national ID"""
    try:
        collection = get_civil_registry_collection()
        doc = await collection.find_one({"national_id": national_id})

        if not doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Citizen with national ID '{national_id}' not found",
            )

        return _doc_to_response(doc)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get citizen: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get citizen: {str(e)}",
        )


@router.post("/citizens", response_model=CitizenResponse, status_code=status.HTTP_201_CREATED)
async def create_citizen(request: CitizenCreateRequest):
    """Add a new citizen to the civil registry"""
    try:
        collection = get_civil_registry_collection()

        # Check for duplicate national_id
        existing = await collection.find_one({"national_id": request.national_id})
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Citizen with national ID '{request.national_id}' already exists",
            )

        now = datetime.utcnow()

        spouse_doc = None
        if request.spouse:
            s = request.spouse
            spouse_doc = {
                "national_id": s.national_id,
                "full_name": s.full_name,
                "date_of_birth": datetime.combine(s.date_of_birth, datetime.min.time()) if s.date_of_birth else None,
                "suffix": s.suffix,
            }

        children_docs = []
        for c in (request.children or []):
            children_docs.append({
                "national_id": c.national_id,
                "full_name": c.full_name,
                "date_of_birth": datetime.combine(c.date_of_birth, datetime.min.time()) if c.date_of_birth else None,
            })

        doc = {
            "national_id": request.national_id,
            "full_name": request.full_name,
            "date_of_birth": datetime.combine(request.date_of_birth, datetime.min.time()),
            "gender": request.gender,
            "place_of_birth": request.place_of_birth,
            "address": request.address,
            "phone_number": request.phone_number,
            "is_deceased": False,
            "date_of_death": None,
            "cause_of_death": None,
            "marital_status": request.marital_status,
            "spouse": spouse_doc,
            "children": children_docs,
            "created_at": now,
            "updated_at": now,
        }

        result = await collection.insert_one(doc)
        if not result.inserted_id:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to insert citizen record",
            )

        logger.info(f"Citizen created: {request.national_id} ({request.full_name})")
        return _doc_to_response(doc)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to create citizen: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create citizen: {str(e)}",
        )


@router.put("/citizens/{national_id}", response_model=CitizenResponse)
async def update_citizen(national_id: str, request: CitizenUpdateRequest):
    """Update a citizen record (e.g. record death, update address)"""
    try:
        collection = get_civil_registry_collection()

        existing = await collection.find_one({"national_id": national_id})
        if not existing:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Citizen with national ID '{national_id}' not found",
            )

        # Build update dict from non-None fields
        update_data = {}
        for field, value in request.model_dump(exclude_unset=True).items():
            if field == "date_of_death" and value is not None:
                update_data[field] = datetime.combine(value, datetime.min.time())
            else:
                update_data[field] = value

        update_data["updated_at"] = datetime.utcnow()

        await collection.update_one(
            {"national_id": national_id},
            {"$set": update_data},
        )

        # Fetch updated doc
        updated = await collection.find_one({"national_id": national_id})
        logger.info(f"Citizen updated: {national_id}")
        return _doc_to_response(updated)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update citizen: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update citizen: {str(e)}",
        )


@router.delete("/citizens/{national_id}", status_code=status.HTTP_200_OK)
async def delete_citizen(national_id: str):
    """Delete a citizen from the civil registry"""
    try:
        collection = get_civil_registry_collection()

        result = await collection.delete_one({"national_id": national_id})

        if result.deleted_count == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Citizen with national ID '{national_id}' not found",
            )

        logger.info(f"Citizen deleted: {national_id}")
        return {"message": f"Citizen '{national_id}' deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete citizen: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete citizen: {str(e)}",
        )
