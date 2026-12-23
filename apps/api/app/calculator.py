from decimal import Decimal, ROUND_HALF_UP
from typing import Any

CENT = Decimal("0.01")
FOUR = Decimal("0.0001")
FT_TO = {"ft": Decimal("1"), "in": Decimal(1) / Decimal(12), "mm": Decimal("1") / Decimal("304.8"), "cm": Decimal("1") / Decimal("30.48"), "m": Decimal("100") / Decimal("30.48")}

def money(v: Decimal) -> Decimal:
    return v.quantize(CENT, rounding=ROUND_HALF_UP)

def qty_for(item: dict[str, Any]) -> Decimal:
    mode = item.get("calculation_mode", "fixed")
    count = Decimal(str(item.get("count", 1)))
    if mode == "area":
        if item.get("length") is None or item.get("width") is None:
            raise ValueError("Area items require length and width")
        factor = FT_TO[item.get("dimension_unit", "ft")]
        return (Decimal(str(item["length"])) * factor * Decimal(str(item["width"])) * factor * count).quantize(FOUR, rounding=ROUND_HALF_UP)
    if mode == "length":
        if item.get("length") is None:
            raise ValueError("Length items require length")
        return (Decimal(str(item["length"])) * FT_TO[item.get("dimension_unit", "ft")] * count).quantize(FOUR, rounding=ROUND_HALF_UP)
    if mode == "count":
        return count.quantize(FOUR, rounding=ROUND_HALF_UP)
    return Decimal(str(item.get("quantity") or count)).quantize(FOUR, rounding=ROUND_HALF_UP)

def calculate(items: list[dict[str, Any]], quote_discount_pct: Decimal, tax_mode: str) -> dict[str, Any]:
    lines = []
    subtotal = Decimal("0")
    for item in items:
        qty = qty_for(item)
        rate = Decimal(str(item.get("unit_rate", 0)))
        discount_pct = Decimal(str(item.get("discount_pct", 0)))
        if not Decimal("0") <= discount_pct <= Decimal("100"):
            raise ValueError("Line discount must be between 0 and 100")
        gross = qty * rate
        line_discount = gross * discount_pct / Decimal("100")
        taxable = money(gross - line_discount)
        excluded = bool(item.get("hidden")) or bool(item.get("optional"))
        if not excluded:
            subtotal += taxable
        lines.append({"quantity": str(qty), "gross": str(money(gross)), "discount": str(money(line_discount)), "taxable": str(taxable), "excluded": excluded})
    subtotal = money(subtotal)
    if not Decimal("0") <= quote_discount_pct <= Decimal("100"):
        raise ValueError("Quote discount must be between 0 and 100")
    quote_discount = money(subtotal * quote_discount_pct / Decimal("100"))
    taxable_total = money(subtotal - quote_discount)
    tax_total = Decimal("0")
    cgst = sgst = igst = Decimal("0")
    if tax_mode != "non_gst":
        # MVP demo only: replace with CA-approved item-level tax categories before production.
        tax_total = money(taxable_total * Decimal("0.18"))
        if tax_mode == "cgst_sgst":
            cgst = money(tax_total / 2)
            sgst = tax_total - cgst
        else:
            igst = tax_total
    grand = money(taxable_total + tax_total)
    return {"lines": lines, "subtotal": str(subtotal), "quote_discount": str(quote_discount), "taxable_total": str(taxable_total), "cgst": str(cgst), "sgst": str(sgst), "igst": str(igst), "tax_total": str(tax_total), "grand_total": str(grand), "currency": "INR", "tax_note": "MVP demo calculation: 18% default. Configure CA-approved item-level tax categories before production."}
