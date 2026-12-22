import json
from datetime import date, timedelta
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import current_user
from app.models import Role, User, iso, utcnow
from app.schemas import me

router = APIRouter(prefix="/users", tags=["users"])

DISTRICTS_FILE = Path(__file__).parents[4] / "db" / "seeds" / "districts.json"
DISTRICTS = set(json.loads(DISTRICTS_FILE.read_text(encoding="utf-8")))
BloodGroup = Literal["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
SelfRole = Literal["requester", "donor"]
NOT_NULL = ("full_name", "is_donor_available", "show_phone", "location_consent")


class ProfileUpdate(BaseModel):
    full_name: str | None = Field(None, min_length=2, max_length=100)
    phone: str | None = Field(None, pattern=r"^(\+?88)?01[3-9][0-9]{8}$")
    bio: str | None = Field(None, max_length=500)
    district: str | None = None
    blood_group: BloodGroup | None = None
    is_donor_available: bool | None = None
    last_donation_date: date | None = None
    show_phone: bool | None = None
    location_consent: bool | None = None
    approx_lat: float | None = Field(None, ge=-90, le=90)
    approx_lng: float | None = Field(None, ge=-180, le=180)


@router.patch("/me/profile")
def update_my_profile(
    body: ProfileUpdate, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    changes = body.model_dump(exclude_unset=True)
    if any(name in changes and changes[name] is None for name in NOT_NULL):
        raise HTTPException(422, "Name and the switches can't be empty.")
    if changes.get("district") and changes["district"] not in DISTRICTS:
        raise HTTPException(422, "Choose a district from the list.")
    if "blood_group" in changes and not changes["blood_group"] and "donor" in user.role_names:
        raise HTTPException(422, "Donors need a blood group.")

    profile = user.profile
    for name in ("full_name", "phone"):
        if name in changes:
            setattr(user, name, changes.pop(name))
    lat, lng = changes.pop("approx_lat", None), changes.pop("approx_lng", None)
    for name, value in changes.items():
        setattr(profile, name, value)

    if not profile.location_consent:
        profile.approx_lat = profile.approx_lng = profile.location_expires_at = None
    elif lat is not None and lng is not None:
        # About 1 km, rounded before it is stored, and gone after 48 hours (FR-BLD-8).
        profile.approx_lat, profile.approx_lng = round(lat, 2), round(lng, 2)
        profile.location_expires_at = utcnow() + timedelta(hours=48)
    db.commit()
    return me(user)


@router.put("/me/roles/{role}")
def add_my_role(role: SelfRole, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if role == "donor" and not user.profile.blood_group:
        raise HTTPException(422, "Add your blood group before becoming a donor.")
    if role not in user.role_names:
        user.roles.append(db.scalar(select(Role).where(Role.name == role)))
        db.commit()
    return me(user)


@router.delete("/me/roles/{role}")
def remove_my_role(
    role: SelfRole, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    user.roles = [r for r in user.roles if r.name != role]
    db.commit()
    return me(user)


@router.get("/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise HTTPException(404, "This account isn't available.")
    p = user.profile
    return {
        "id": user.id,
        "full_name": user.full_name,
        "avatar_url": None,
        "bio": p.bio,
        "district": p.district,
        "blood_group": p.blood_group,
        "phone": user.phone if p.show_phone else None,
        "roles": user.role_names,
        "impact_score": p.impact_score,
        "created_at": iso(user.created_at),
    }
