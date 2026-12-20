"""Shapes shared by more than one module. Names follow docs/api-contract.yaml."""

from fastapi import Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import User, iso


class Page:
    def __init__(self, page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=50)):
        self.page, self.page_size = page, page_size

    def of(self, db: Session, statement, shape) -> dict:
        total = db.scalar(select(func.count()).select_from(statement.order_by(None).subquery()))
        offset = (self.page - 1) * self.page_size
        rows = db.scalars(statement.offset(offset).limit(self.page_size)).unique().all()
        return {
            "items": [shape(row) for row in rows],
            "page": self.page,
            "page_size": self.page_size,
            "total": total,
        }


def media_url(storage_key: str) -> str:
    return f"/api/v1/media/files/{storage_key}"


def user_summary(user: User) -> dict:
    return {"id": user.id, "full_name": user.full_name, "avatar_url": None}


def me(user: User) -> dict:
    p = user.profile
    fields = (
        "bio district blood_group is_donor_available show_phone location_consent "
        "approx_lat approx_lng impact_score"
    ).split()
    profile = {name: getattr(p, name) for name in fields}
    profile["avatar_url"] = None
    profile["last_donation_date"] = p.last_donation_date and p.last_donation_date.isoformat()
    profile["location_expires_at"] = iso(p.location_expires_at)
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "phone": user.phone,
        "roles": user.role_names,
        "profile": profile,
        "created_at": iso(user.created_at),
    }
