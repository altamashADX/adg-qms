from decimal import Decimal
from app.calculator import calculate, qty_for

def test_area_sqft():
    item = {"calculation_mode":"area", "length":"12", "width":"4", "dimension_unit":"ft", "count":"1"}
    assert qty_for(item) == Decimal("48.0000")

def test_inches_convert_to_sqft():
    item = {"calculation_mode":"area", "length":"120", "width":"48", "dimension_unit":"in", "count":"1"}
    assert qty_for(item) == Decimal("40.0000")

def test_hidden_line_excluded_and_tax_split():
    rows = [
        {"calculation_mode":"fixed","quantity":"10","unit_rate":"100","gst_rate":"18"},
        {"calculation_mode":"fixed","quantity":"2","unit_rate":"100","gst_rate":"18","hidden":True},
    ]
    result = calculate(rows, Decimal("0"), "cgst_sgst")
    assert result["subtotal"] == "1000.00"
    assert result["cgst"] == "90.00"
    assert result["sgst"] == "90.00"
    assert result["grand_total"] == "1180.00"

def test_line_discount():
    result = calculate([{"calculation_mode":"fixed","quantity":"2","unit_rate":"100","discount_pct":"10"}], Decimal("0"), "non_gst")
    assert result["subtotal"] == "180.00"
