from datetime import timedelta
from typing import Literal

from fastapi import APIRouter, Depends
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import require_roles
from app.models import Profile, Role, User, utcnow
from app.schemas import Page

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
