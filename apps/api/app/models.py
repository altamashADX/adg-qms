import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Text, DateTime, Boolean, ForeignKey, Numeric, Integer, JSON, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .db import Base

def uid(): return str(uuid.uuid4())
def now(): return datetime.now(timezone.utc)

class Organization(Base):
    __tablename__ = "organizations"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    name: Mapped[str] = mapped_column(String(200), default="AD Graphics & Company")
    currency: Mapped[str] = mapped_column(String(3), default="INR")
    state_code: Mapped[str] = mapped_column(String(2), default="19")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

class Client(Base):
    __tablename__ = "clients"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    organization_id: Mapped[str] = mapped_column(ForeignKey("organizations.id"), index=True)
    company_name: Mapped[str] = mapped_column(String(240))
    contact_name: Mapped[str | None] = mapped_column(String(160), nullable=True)
    email: Mapped[str | None] = mapped_column(String(240), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(30), nullable=True)
    gstin: Mapped[str | None] = mapped_column(String(15), nullable=True)
    billing_address: Mapped[str | None] = mapped_column(Text, nullable=True)
    site_address: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

class CatalogueItem(Base):
    __tablename__ = "catalogue_items"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    organization_id: Mapped[str] = mapped_column(ForeignKey("organizations.id"), index=True)
    sku: Mapped[str] = mapped_column(String(64))
    name: Mapped[str] = mapped_column(String(240))
    category: Mapped[str] = mapped_column(String(80))
    unit: Mapped[str] = mapped_column(String(24), default="sqft")
    calculation_mode: Mapped[str] = mapped_column(String(24), default="area")
    base_rate: Mapped[float] = mapped_column(Numeric(14,4), default=0)
    gst_rate: Mapped[float] = mapped_column(Numeric(5,2), default=18)
    hsn_sac: Mapped[str | None] = mapped_column(String(12), nullable=True)
    description: Mapped[str] = mapped_column(Text, default="")
    is_demo: Mapped[bool] = mapped_column(Boolean, default=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    version: Mapped[int] = mapped_column(Integer, default=1)
    __table_args__ = (UniqueConstraint("organization_id", "sku", name="uq_catalogue_org_sku"),)

class Quotation(Base):
    __tablename__ = "quotations"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    organization_id: Mapped[str] = mapped_column(ForeignKey("organizations.id"), index=True)
    client_id: Mapped[str | None] = mapped_column(ForeignKey("clients.id"), nullable=True)
    quote_number: Mapped[str] = mapped_column(String(40), unique=True)
    title: Mapped[str] = mapped_column(String(240), default="Quotation")
    status: Mapped[str] = mapped_column(String(24), default="draft")
    tax_mode: Mapped[str] = mapped_column(String(20), default="cgst_sgst")
    discount_pct: Mapped[float] = mapped_column(Numeric(5,2), default=0)
    revision_number: Mapped[int] = mapped_column(Integer, default=0)
    locked: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, onupdate=now)
    items: Mapped[list["QuoteItem"]] = relationship(back_populates="quotation", cascade="all, delete-orphan")
    revisions: Mapped[list["Revision"]] = relationship(back_populates="quotation", cascade="all, delete-orphan")

class QuoteItem(Base):
    __tablename__ = "quotation_items"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    quotation_id: Mapped[str] = mapped_column(ForeignKey("quotations.id"), index=True)
    catalogue_item_id: Mapped[str | None] = mapped_column(ForeignKey("catalogue_items.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(240))
    description: Mapped[str] = mapped_column(Text, default="")
    unit: Mapped[str] = mapped_column(String(24), default="sqft")
    calculation_mode: Mapped[str] = mapped_column(String(24), default="fixed")
    length: Mapped[float | None] = mapped_column(Numeric(14,4), nullable=True)
    width: Mapped[float | None] = mapped_column(Numeric(14,4), nullable=True)
    dimension_unit: Mapped[str] = mapped_column(String(8), default="ft")
    count: Mapped[float] = mapped_column(Numeric(14,4), default=1)
    quantity: Mapped[float] = mapped_column(Numeric(14,4), default=1)
    unit_rate: Mapped[float] = mapped_column(Numeric(14,4), default=0)
    gst_rate: Mapped[float] = mapped_column(Numeric(5,2), default=18)
    discount_pct: Mapped[float] = mapped_column(Numeric(5,2), default=0)
    hidden: Mapped[bool] = mapped_column(Boolean, default=False)
    optional: Mapped[bool] = mapped_column(Boolean, default=False)
    position: Mapped[int] = mapped_column(Integer, default=0)
    provenance: Mapped[str] = mapped_column(String(32), default="USER_CONFIRMED")
    quotation: Mapped[Quotation] = relationship(back_populates="items")

class Revision(Base):
    __tablename__ = "quotation_revisions"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    quotation_id: Mapped[str] = mapped_column(ForeignKey("quotations.id"), index=True)
    revision_number: Mapped[int] = mapped_column(Integer)
    snapshot: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    quotation: Mapped[Quotation] = relationship(back_populates="revisions")
    __table_args__ = (UniqueConstraint("quotation_id", "revision_number", name="uq_quote_revision"),)
