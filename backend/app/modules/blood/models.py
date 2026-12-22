"""Blood tables. Columns match db/migrations/versions/0004_blood_requests.py."""

from datetime import datetime

from sqlalchemy import ForeignKey, Numeric, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models import ID, Base, User, utcnow


class BloodRequest(Base):
    __tablename__ = "blood_requests"
    id: Mapped[int] = mapped_column(ID, primary_key=True)
    requester_id: Mapped[int] = mapped_column(ID, ForeignKey("users.id"))
    patient_initials: Mapped[str | None] = mapped_column(String(10))
    blood_group: Mapped[str] = mapped_column(String(3))
    units_needed: Mapped[int] = mapped_column(SmallInteger)
    urgency: Mapped[str] = mapped_column(String(10))
    hospital_name: Mapped[str] = mapped_column(String(150))
    address_text: Mapped[str] = mapped_column(String(255))
    district: Mapped[str] = mapped_column(String(50))
    approx_lat: Mapped[float | None] = mapped_column(Numeric(8, 5, asdecimal=False))
    approx_lng: Mapped[float | None] = mapped_column(Numeric(8, 5, asdecimal=False))
    contact_phone: Mapped[str] = mapped_column(String(20))
    needed_by: Mapped[datetime]
    status: Mapped[str] = mapped_column(String(12), default="open")
    created_at: Mapped[datetime] = mapped_column(default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(default=utcnow, onupdate=utcnow)
    requester: Mapped[User] = relationship(lazy="selectin")


class BloodResponse(Base):
    __tablename__ = "blood_responses"
    id: Mapped[int] = mapped_column(ID, primary_key=True)
    request_id: Mapped[int] = mapped_column(ID, ForeignKey("blood_requests.id"))
    donor_id: Mapped[int] = mapped_column(ID, ForeignKey("users.id"))
    message: Mapped[str | None] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(10), default="pending")
    created_at: Mapped[datetime] = mapped_column(default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(default=utcnow, onupdate=utcnow)


class StatusHistory(Base):
    __tablename__ = "request_status_history"
    id: Mapped[int] = mapped_column(ID, primary_key=True)
    request_id: Mapped[int] = mapped_column(ID, ForeignKey("blood_requests.id"))
    from_status: Mapped[str | None] = mapped_column(String(12))
    to_status: Mapped[str] = mapped_column(String(12))
    changed_by: Mapped[int] = mapped_column(ID, ForeignKey("users.id"))
    note: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(default=utcnow)
    author: Mapped[User] = relationship(lazy="selectin")
