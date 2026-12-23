from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Literal
from decimal import Decimal

class ClientIn(BaseModel):
    company_name: str
    contact_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    gstin: Optional[str] = None
    billing_address: Optional[str] = None
    site_address: Optional[str] = None
class ClientOut(ClientIn):
    id: str
    model_config = ConfigDict(from_attributes=True)

class CatalogueIn(BaseModel):
    sku: str
    name: str
    category: str
    unit: str = "sqft"
    calculation_mode: Literal["area", "length", "count", "fixed"] = "fixed"
    base_rate: Decimal = Decimal("0")
    gst_rate: Decimal = Decimal("18")
    hsn_sac: Optional[str] = None
    description: str = ""
    is_demo: bool = True
class CatalogueOut(CatalogueIn):
    id: str
    model_config = ConfigDict(from_attributes=True)

class QuoteItemIn(BaseModel):
    catalogue_item_id: Optional[str] = None
    title: str
    description: str = ""
    unit: str = "nos"
    calculation_mode: Literal["area", "length", "count", "fixed"] = "fixed"
    length: Optional[Decimal] = None
    width: Optional[Decimal] = None
    dimension_unit: Literal["ft", "in", "mm", "cm", "m"] = "ft"
    count: Decimal = Decimal("1")
    quantity: Optional[Decimal] = None
    unit_rate: Decimal = Decimal("0")
    gst_rate: Decimal = Decimal("18")
    discount_pct: Decimal = Decimal("0")
    hidden: bool = False
    optional: bool = False
    position: int = 0
    provenance: str = "USER_CONFIRMED"
class QuoteCreate(BaseModel):
    client_id: Optional[str] = None
    title: str = "Quotation"
    tax_mode: Literal["cgst_sgst", "igst", "non_gst"] = "cgst_sgst"
    discount_pct: Decimal = Decimal("0")
    items: list[QuoteItemIn] = Field(default_factory=list)
class QuoteOut(BaseModel):
    id: str
    quote_number: str
    title: str
    status: str
    revision_number: int
    locked: bool
    model_config = ConfigDict(from_attributes=True)
class QuoteUpdate(BaseModel):
    title: Optional[str] = None
    client_id: Optional[str] = None
    tax_mode: Optional[Literal["cgst_sgst", "igst", "non_gst"]] = None
    discount_pct: Optional[Decimal] = None
    items: Optional[list[QuoteItemIn]] = None
