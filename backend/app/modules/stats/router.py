from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Role, User, UserRole
from app.modules.social.models import Post

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("")
def community_stats(db: Session = Depends(get_db)):
    """Public totals for the landing page. Counts only, nothing about any person."""
    count = lambda statement: db.scalar(statement) or 0  # noqa: E731
    donors = (
        select(func.count(func.distinct(UserRole.user_id)))
        .join(Role, Role.id == UserRole.role_id)
        .where(Role.name == "donor")
    )
    return {
        "members": count(select(func.count()).select_from(User).where(User.is_active.is_(True))),
        "posts": count(select(func.count()).select_from(Post).where(Post.status == "active")),
        "donors": count(donors),
    }
