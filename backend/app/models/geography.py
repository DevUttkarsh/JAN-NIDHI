import uuid

from sqlalchemy import Float, ForeignKey, Index, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class Country(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "countries"

    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    iso_code: Mapped[str] = mapped_column(String(8), unique=True, nullable=False)

    states: Mapped[list["State"]] = relationship(back_populates="country", cascade="all, delete-orphan")


class State(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Represents all 28 States and 8 Union Territories of India."""

    __tablename__ = "states"
    __table_args__ = (Index("ix_states_type_status", "entity_type", "integration_status"),)

    country_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("countries.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(150), unique=True, nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(150), unique=True, nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(16), unique=True, nullable=False)
    lgd_code: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    entity_type: Mapped[str] = mapped_column(String(32), nullable=False)  # "state" | "union_territory"
    capital: Mapped[str | None] = mapped_column(String(120), nullable=True)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    integration_status: Mapped[str] = mapped_column(
        String(50), default="not_integrated", nullable=False, index=True
    )

    country: Mapped["Country"] = relationship(back_populates="states")
    districts: Mapped[list["District"]] = relationship(back_populates="state", cascade="all, delete-orphan")


class District(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "districts"
    __table_args__ = (Index("ix_districts_state_name", "state_id", "name"),)

    state_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("states.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    lgd_code: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    integration_status: Mapped[str] = mapped_column(String(50), default="not_integrated", nullable=False)

    state: Mapped["State"] = relationship(back_populates="districts")
    blocks: Mapped[list["Block"]] = relationship(back_populates="district", cascade="all, delete-orphan")


class Block(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Represents a CD Block, Taluk, Tehsil, or City Urban Zone."""

    __tablename__ = "blocks"

    district_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("districts.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    block_type: Mapped[str] = mapped_column(String(40), default="block", nullable=False)  # block | city | tehsil
    lgd_code: Mapped[str | None] = mapped_column(String(32), nullable=True)

    district: Mapped["District"] = relationship(back_populates="blocks")
    local_bodies: Mapped[list["LocalBody"]] = relationship(back_populates="block", cascade="all, delete-orphan")


class LocalBody(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Represents Municipal Corporations, Municipalities, and Panchayati Raj institutions."""

    __tablename__ = "local_bodies"

    block_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("blocks.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    body_type: Mapped[str] = mapped_column(
        String(64), nullable=False, index=True
    )  # municipal_corporation | municipality | gram_panchayat | zilla_parishad
    lgd_code: Mapped[str | None] = mapped_column(String(32), nullable=True)

    block: Mapped["Block"] = relationship(back_populates="local_bodies")


class GeographicalLocation(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Stores verified geographical coordinates without inventing missing locations."""

    __tablename__ = "geographical_locations"

    state_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("states.id", ondelete="SET NULL"), nullable=True, index=True
    )
    district_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("districts.id", ondelete="SET NULL"), nullable=True, index=True
    )
    block_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("blocks.id", ondelete="SET NULL"), nullable=True
    )
    local_body_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("local_bodies.id", ondelete="SET NULL"), nullable=True
    )
    address_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    coordinate_source: Mapped[str | None] = mapped_column(String(255), nullable=True)
