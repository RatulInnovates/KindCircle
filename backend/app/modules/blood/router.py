from datetime import UTC, datetime, timedelta
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, StringConstraints
from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import current_user, optional_user, require_roles
from app.models import Profile, Role, User, iso, utcnow
from app.modules.blood.models import BloodRequest, BloodResponse, StatusHistory
from app.modules.users.router import DISTRICTS
from app.schemas import Page, user_summary

router = APIRouter(tags=["blood"])

BloodGroup = Literal["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
# Who can give to whom: the groups a donor may have for each patient group.
CAN_RECEIVE_FROM = {
    "A+": ["A+", "A-", "O+", "O-"],
    "A-": ["A-", "O-"],
    "B+": ["B+", "B-", "O+", "O-"],
    "B-": ["B-", "O-"],
    "AB+": ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"],
    "AB-": ["A-", "B-", "AB-", "O-"],
    "O+": ["O+", "O-"],
    "O-": ["O-"],
}
MIN_DAYS_BETWEEN_DONATIONS = 90


def donor_shape(user: User) -> dict:
    p = user.profile
    return {
        "id": user.id,
        "full_name": user.full_name,
        "avatar_url": None,
        "blood_group": p.blood_group,
        "district": p.district,
        "last_donation_date": p.last_donation_date and p.last_donation_date.isoformat(),
        "impact_score": p.impact_score,
    }


@router.get("/donors")
def search_donors(
    blood_group: BloodGroup,
    district: str | None = None,
    compatible: bool = True,
    page: Page = Depends(),
    _: User = Depends(require_roles("requester", "admin")),
    db: Session = Depends(get_db),
):
    """Only donors who are available, agreed to be listed and last gave 90+ days ago (FR-BLD-5)."""
    groups = CAN_RECEIVE_FROM[blood_group] if compatible else [blood_group]
    cutoff = (utcnow() - timedelta(days=MIN_DAYS_BETWEEN_DONATIONS)).date()
    query = (
        select(User)
        .join(Profile, Profile.user_id == User.id)
        .where(
            User.is_active.is_(True),
            User.roles.any(Role.name == "donor"),
            Profile.is_donor_available.is_(True),
            Profile.location_consent.is_(True),  # shortcut: this flag doubles as "may be listed"
            Profile.blood_group.in_(groups),
            or_(Profile.last_donation_date.is_(None), Profile.last_donation_date <= cutoff),
        )
        .order_by(Profile.impact_score.desc(), User.id)
    )
    if district:
        query = query.where(Profile.district == district)
    return page.of(db, query, donor_shape)


# ---------------------------------------------------------------- blood requests
Urgency = Literal["normal", "urgent", "critical"]
Status = Literal["open", "matched", "in_progress", "completed", "cancelled"]
Short = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Initials = Annotated[str, StringConstraints(strip_whitespace=True, max_length=10)]
# Allowed moves (FR-BLD-3). Anything else is a 409.
NEXT = {
    "open": {"matched", "cancelled"},
    "matched": {"in_progress", "cancelled"},
    "in_progress": {"completed", "cancelled"},
}


class RequestCreate(BaseModel):
    patient_initials: Initials | None = None
    blood_group: BloodGroup
    units_needed: int = Field(ge=1, le=10)
    urgency: Urgency
    hospital_name: Annotated[Short, StringConstraints(max_length=150)]
    address_text: Annotated[Short, StringConstraints(max_length=255)]
    district: str
    needed_by: datetime
    contact_phone: str = Field(pattern=r"^(\+?88)?01[3-9][0-9]{8}$")


class StatusChange(BaseModel):
    to_status: Status
    note: str | None = Field(None, max_length=255)


def request_shape(db: Session, item: BloodRequest, viewer: User | None) -> dict:
    can_see_phone = viewer is not None and (
        viewer.id == item.requester_id or "admin" in viewer.role_names
    )
    count = select(func.count()).where(BloodResponse.request_id == item.id)
    mine = None
    if viewer:
        mine = db.scalar(
            select(BloodResponse.status).where(
                BloodResponse.request_id == item.id, BloodResponse.donor_id == viewer.id
            )
        )
    return {
        "id": item.id,
        "requester": user_summary(item.requester),
        "patient_initials": item.patient_initials,
        "blood_group": item.blood_group,
        "units_needed": item.units_needed,
        "urgency": item.urgency,
        "hospital_name": item.hospital_name,
        "address_text": item.address_text,
        "district": item.district,
        "approx_lat": item.approx_lat,
        "approx_lng": item.approx_lng,
        "contact_phone": item.contact_phone if can_see_phone else None,
        "needed_by": iso(item.needed_by),
        "status": item.status,
        "response_count": db.scalar(count),
        "my_response_status": mine,
        "created_at": iso(item.created_at),
        "updated_at": iso(item.updated_at),
    }


def log_status(db: Session, item: BloodRequest, old: str | None, new: str, by: User, note=None):
    db.add(
        StatusHistory(
            request_id=item.id, from_status=old, to_status=new, changed_by=by.id, note=note
        )
    )


@router.post("/blood-requests", status_code=201)
def create_request(
    body: RequestCreate,
    user: User = Depends(require_roles("requester", "admin")),
    db: Session = Depends(get_db),
):
    if body.district not in DISTRICTS:
        raise HTTPException(422, "Choose a district from the list.")
    needed_by = body.needed_by
    if needed_by.tzinfo:
        needed_by = needed_by.astimezone(UTC).replace(tzinfo=None)
    if needed_by <= utcnow():
        raise HTTPException(422, "The time needed must be in the future.")
    # shortcut: no address lookup yet, so no map position (KC-39 adds geocoding)
    fields = body.model_dump(exclude={"needed_by"})
    item = BloodRequest(requester_id=user.id, needed_by=needed_by, **fields)
    db.add(item)
    db.flush()
    log_status(db, item, None, "open", user)
    db.commit()
    return request_shape(db, item, user)


@router.get("/blood-requests")
def list_requests(
    blood_group: BloodGroup | None = None,
    district: str | None = None,
    urgency: Urgency | None = None,
    status: Status = "open",
    mine: bool = False,
    page: Page = Depends(),
    viewer: User | None = Depends(optional_user),
    db: Session = Depends(get_db),
):
    query = select(BloodRequest).where(BloodRequest.status == status)
    if mine:
        if viewer is None:
            raise HTTPException(401, "Please log in.")
        query = query.where(BloodRequest.requester_id == viewer.id)
    for column, value in (
        (BloodRequest.blood_group, blood_group),
        (BloodRequest.district, district),
        (BloodRequest.urgency, urgency),
    ):
        if value:
            query = query.where(column == value)
    urgency_rank = {"critical": 0, "urgent": 1}
    rank = case(urgency_rank, value=BloodRequest.urgency, else_=2)
    query = query.order_by(rank, BloodRequest.needed_by, BloodRequest.id)
    # The public list never shows a phone number, even to the requester (FR-BLD-7).
    return page.of(db, query, lambda item: request_shape(db, item, None))


def find_request(db: Session, request_id: int) -> BloodRequest:
    item = db.get(BloodRequest, request_id)
    if item is None:
        raise HTTPException(404, "This request doesn't exist.")
    return item


@router.get("/blood-requests/{request_id}")
def get_request(
    request_id: int, viewer: User | None = Depends(optional_user), db: Session = Depends(get_db)
):
    return request_shape(db, find_request(db, request_id), viewer)


@router.post("/blood-requests/{request_id}/status")
def change_status(
    request_id: int,
    body: StatusChange,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    item = find_request(db, request_id)
    if item.requester_id != user.id and "admin" not in user.role_names:
        raise HTTPException(403, "Only the requester can change this request.")
    if body.to_status not in NEXT.get(item.status, set()):
        raise HTTPException(409, f"A {item.status} request can't become {body.to_status}.")
    old, item.status = item.status, body.to_status
    log_status(db, item, old, body.to_status, user, body.note)
    db.commit()
    return request_shape(db, item, user)


@router.get("/blood-requests/{request_id}/history")
def request_history(request_id: int, db: Session = Depends(get_db)):
    find_request(db, request_id)
    rows = db.scalars(
        select(StatusHistory)
        .where(StatusHistory.request_id == request_id)
        .order_by(StatusHistory.id)
    ).all()
    return [
        {
            "id": row.id,
            "from_status": row.from_status,
            "to_status": row.to_status,
            "changed_by": user_summary(row.author),
            "note": row.note,
            "created_at": iso(row.created_at),
        }
        for row in rows
    ]
