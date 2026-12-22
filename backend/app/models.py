"""Identity tables. Columns match db/migrations; change them there first."""

from datetime import UTC, date, datetime

from sqlalchemy import BigInteger, ForeignKey, Integer, Numeric, SmallInteger, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

ID = BigInteger().with_variant(Integer, "sqlite")  # SQLite only autoincrements INTEGER


def utcnow() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def iso(value: datetime | None) -> str | None:
    return value.isoformat(timespec="seconds") + "Z" if value else None


class Base(DeclarativeBase):
    pass


class Role(Base):
    __tablename__ = "roles"
    id: Mapped[int] = mapped_column(
        SmallInteger().with_variant(Integer, "sqlite"), primary_key=True
    )
    name: Mapped[str] = mapped_column(String(20), unique=True)


class UserRole(Base):
    __tablename__ = "user_roles"
    user_id: Mapped[int] = mapped_column(ID, ForeignKey("users.id"), primary_key=True)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), primary_key=True)


class Profile(Base):
    __tablename__ = "profiles"
    user_id: Mapped[int] = mapped_column(ID, ForeignKey("users.id"), primary_key=True)
    bio: Mapped[str | None] = mapped_column(String(500))
    avatar_media_id: Mapped[int | None] = mapped_column(ID)
    district: Mapped[str | None] = mapped_column(String(50))
    blood_group: Mapped[str | None] = mapped_column(String(3))
    is_donor_available: Mapped[bool] = mapped_column(default=False)
    last_donation_date: Mapped[date | None]
    show_phone: Mapped[bool] = mapped_column(default=False)
    location_consent: Mapped[bool] = mapped_column(default=False)
    approx_lat: Mapped[float | None] = mapped_column(Numeric(8, 5, asdecimal=False))
    approx_lng: Mapped[float | None] = mapped_column(Numeric(8, 5, asdecimal=False))
    location_expires_at: Mapped[datetime | None]
    impact_score: Mapped[int] = mapped_column(default=0)
    updated_at: Mapped[datetime] = mapped_column(default=utcnow, onupdate=utcnow)


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(ID, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str] = mapped_column(String(100))
    phone: Mapped[str | None] = mapped_column(String(20))
    is_active: Mapped[bool] = mapped_column(default=True)
    last_login_at: Mapped[datetime | None]
    created_at: Mapped[datetime] = mapped_column(default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(default=utcnow, onupdate=utcnow)
    roles: Mapped[list[Role]] = relationship(secondary="user_roles", lazy="selectin")
    profile: Mapped[Profile] = relationship(lazy="joined")

    @property
    def role_names(self) -> list[str]:
        return sorted(role.name for role in self.roles)


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"
    id: Mapped[int] = mapped_column(ID, primary_key=True)
    user_id: Mapped[int] = mapped_column(ID, ForeignKey("users.id"))
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    expires_at: Mapped[datetime]
    revoked_at: Mapped[datetime | None]
    created_at: Mapped[datetime] = mapped_column(default=utcnow)
