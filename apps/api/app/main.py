from fastapi import FastAPI, Depends, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from decimal import Decimal
from io import BytesIO, StringIO
import csv
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from .config import settings
from .db import Base, engine, get_db
from .models import Organization, Client, CatalogueItem, Quotation, QuoteItem, Revision
from .schemas import ClientIn, ClientOut, CatalogueIn, CatalogueOut, QuoteCreate, QuoteUpdate
from .calculator import calculate, qty_for

app = FastAPI(title="ADG QMS API", version="0.1.0", description="Quotation management API for AD Graphics & Company")
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in settings.cors_origins.split(",")], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
if settings.app_env == "development":
    Base.metadata.create_all(bind=engine)

def ensure_org(db: Session) -> Organization:
    org = db.scalar(select(Organization).limit(1))
    if not org:
        org = Organization(name=settings.organization_name, state_code="19")
        db.add(org); db.commit(); db.refresh(org)
    return org

def quote_dict(q: Quotation):
    return {"id": q.id, "quote_number": q.quote_number, "title": q.title, "status": q.status, "revision_number": q.revision_number, "locked": q.locked, "client_id": q.client_id, "tax_mode": q.tax_mode, "discount_pct": str(q.discount_pct), "items": [{"id": i.id, "catalogue_item_id": i.catalogue_item_id, "title": i.title, "description": i.description, "unit": i.unit, "calculation_mode": i.calculation_mode, "length": str(i.length) if i.length is not None else None, "width": str(i.width) if i.width is not None else None, "dimension_unit": i.dimension_unit, "count": str(i.count), "quantity": str(i.quantity), "unit_rate": str(i.unit_rate), "gst_rate": str(i.gst_rate), "discount_pct": str(i.discount_pct), "hidden": i.hidden, "optional": i.optional, "position": i.position, "provenance": i.provenance} for i in q.items]}

def recalc(q: Quotation):
    items = [{"calculation_mode": i.calculation_mode, "length": i.length, "width": i.width, "dimension_unit": i.dimension_unit, "count": i.count, "quantity": i.quantity, "unit_rate": i.unit_rate, "discount_pct": i.discount_pct, "hidden": i.hidden, "optional": i.optional} for i in q.items]
    return calculate(items, Decimal(str(q.discount_pct)), q.tax_mode)

@app.get("/api/v1/health")
def health(): return {"status": "ok", "service": "adg-qms-api"}

@app.get("/api/v1/dashboard")
def dashboard(db: Session = Depends(get_db)):
    org = ensure_org(db)
    return {"organization": org.name, "clients": db.scalar(select(func.count(Client.id)).where(Client.organization_id == org.id)) or 0, "catalogue_items": db.scalar(select(func.count(CatalogueItem.id)).where(CatalogueItem.organization_id == org.id)) or 0, "quotations": db.scalar(select(func.count(Quotation.id)).where(Quotation.organization_id == org.id)) or 0, "drafts": db.scalar(select(func.count(Quotation.id)).where(Quotation.organization_id == org.id, Quotation.status == "draft")) or 0}

@app.get("/api/v1/clients", response_model=list[ClientOut])
def list_clients(db: Session = Depends(get_db)):
    org = ensure_org(db); return list(db.scalars(select(Client).where(Client.organization_id == org.id).order_by(Client.company_name)))

@app.post("/api/v1/clients", response_model=ClientOut, status_code=201)
def create_client(payload: ClientIn, db: Session = Depends(get_db)):
    org = ensure_org(db)
    if payload.gstin and len(payload.gstin.strip()) != 15: raise HTTPException(422, "GSTIN must contain 15 characters")
    obj = Client(organization_id=org.id, **payload.model_dump()); db.add(obj); db.commit(); db.refresh(obj); return obj

@app.get("/api/v1/catalogue", response_model=list[CatalogueOut])
def list_catalogue(db: Session = Depends(get_db)):
    org = ensure_org(db); return list(db.scalars(select(CatalogueItem).where(CatalogueItem.organization_id == org.id, CatalogueItem.is_active == True).order_by(CatalogueItem.category, CatalogueItem.name)))

@app.post("/api/v1/catalogue", response_model=CatalogueOut, status_code=201)
def create_catalogue(payload: CatalogueIn, db: Session = Depends(get_db)):
    org = ensure_org(db); obj = CatalogueItem(organization_id=org.id, **payload.model_dump()); db.add(obj); db.commit(); db.refresh(obj); return obj

@app.post("/api/v1/catalogue/seed-demo")
def seed_demo(db: Session = Depends(get_db)):
    org = ensure_org(db)
    if db.scalar(select(func.count(CatalogueItem.id)).where(CatalogueItem.organization_id == org.id)): return {"seeded": False, "message": "Catalogue already has records"}
    rows = [
      ("ACP-3MM-DEMO","3mm ACP cladding panel","ACP / Cladding","sqft","area",Decimal("0")),
      ("LED-3D-DEMO","3D acrylic LED letter signage","LED Signage","sqft","area",Decimal("0")),
      ("CNC-JALI-DEMO","CNC jali cutting","CNC / Laser","sqft","area",Decimal("0")),
      ("FAB-MS-DEMO","MS structural fabrication","Fabrication","kg","fixed",Decimal("0")),
      ("PRINT-FLEX-DEMO","Star flex printing","Printing","sqft","area",Decimal("0")),
      ("INSTALL-DEMO","Site installation labour","Installation","job","fixed",Decimal("0")),
      ("INTERIOR-DEMO","Interior execution work","Interiors","sqft","area",Decimal("0")),
    ]
    for sku,name,cat,unit,mode,rate in rows:
        db.add(CatalogueItem(organization_id=org.id, sku=sku, name=name, category=cat, unit=unit, calculation_mode=mode, base_rate=rate, gst_rate=18, description="Demo catalogue item — enter an approved AD Graphics rate before use.", is_demo=True))
    db.commit(); return {"seeded": True, "count": len(rows), "warning": "Demo records have zero rates and must be approved before quoting."}

@app.get("/api/v1/quotations")
def list_quotes(db: Session = Depends(get_db)):
    org = ensure_org(db); qs = db.scalars(select(Quotation).where(Quotation.organization_id == org.id).order_by(Quotation.created_at.desc())).all()
    return [{"id": q.id, "quote_number": q.quote_number, "title": q.title, "status": q.status, "revision_number": q.revision_number, "created_at": q.created_at.isoformat()} for q in qs]

@app.post("/api/v1/quotations", status_code=201)
def create_quote(payload: QuoteCreate, db: Session = Depends(get_db)):
    org = ensure_org(db)
    if payload.client_id and not db.get(Client, payload.client_id): raise HTTPException(404, "Client not found")
    year = "26-27"
    count = db.scalar(select(func.count(Quotation.id)).where(Quotation.organization_id == org.id)) or 0
    number = f"ADG/{year}/{count+1:04d}"
    q = Quotation(organization_id=org.id, client_id=payload.client_id, quote_number=number, title=payload.title, tax_mode=payload.tax_mode, discount_pct=payload.discount_pct)
    db.add(q); db.flush()
    for item in payload.items:
        data = item.model_dump()
        if data["quantity"] is None: data["quantity"] = qty_for(data)
        db.add(QuoteItem(quotation_id=q.id, **data))
    db.commit(); db.refresh(q); return quote_dict(q)

@app.get("/api/v1/quotations/{quote_id}")
def get_quote(quote_id: str, db: Session = Depends(get_db)):
    q = db.get(Quotation, quote_id)
    if not q: raise HTTPException(404, "Quotation not found")
    return {**quote_dict(q), "calculation": recalc(q)}

@app.patch("/api/v1/quotations/{quote_id}")
def update_quote(quote_id: str, payload: QuoteUpdate, db: Session = Depends(get_db)):
    q = db.get(Quotation, quote_id)
    if not q: raise HTTPException(404, "Quotation not found")
    if q.locked: raise HTTPException(409, "Locked quotation cannot be edited. Branch a new revision.")
    data = payload.model_dump(exclude_unset=True)
    items = data.pop("items", None)
    for key, value in data.items(): setattr(q, key, value)
    if items is not None:
        q.items.clear(); db.flush()
        for item in items:
            row = item.model_dump()
            if row["quantity"] is None: row["quantity"] = qty_for(row)
            q.items.append(QuoteItem(**row))
    db.commit(); db.refresh(q); return {**quote_dict(q), "calculation": recalc(q)}

@app.delete("/api/v1/quotations/{quote_id}", status_code=204)
def delete_quote(quote_id: str, db: Session = Depends(get_db)):
    q = db.get(Quotation, quote_id)
    if not q:
        raise HTTPException(404, "Quotation not found")
    if q.locked or q.status == "finalized":
        raise HTTPException(409, "Finalized quotations cannot be deleted.")
    db.delete(q)
    db.commit()
    return Response(status_code=204)

@app.post("/api/v1/quotations/{quote_id}/lock")
def lock_quote(quote_id: str, db: Session = Depends(get_db)):
    q = db.get(Quotation, quote_id)
    if not q: raise HTTPException(404, "Quotation not found")
    if q.locked: raise HTTPException(409, "Already locked")
    if not q.items: raise HTTPException(422, "Add at least one quotation item")
    if any(i.unit_rate is None or Decimal(str(i.unit_rate)) <= 0 for i in q.items if not i.hidden and not i.optional): raise HTTPException(422, "Every included line requires an approved non-zero rate")
    q.revision_number += 1; q.locked = True; q.status = "finalized"
    snap = {**quote_dict(q), "calculation": recalc(q)}
    db.add(Revision(quotation_id=q.id, revision_number=q.revision_number, snapshot=snap))
    db.commit(); return {"locked": True, "revision_number": q.revision_number, "snapshot": snap}

@app.post("/api/v1/quotations/{quote_id}/branch")
def branch_quote(quote_id: str, db: Session = Depends(get_db)):
    old = db.get(Quotation, quote_id)
    if not old or not old.locked: raise HTTPException(404, "Locked quotation not found")
    org = ensure_org(db); count = db.scalar(select(func.count(Quotation.id)).where(Quotation.organization_id == org.id)) or 0
    new = Quotation(organization_id=org.id, client_id=old.client_id, quote_number=f"ADG/26-27/{count+1:04d}", title=old.title, tax_mode=old.tax_mode, discount_pct=old.discount_pct)
    db.add(new); db.flush()
    for i in old.items:
        data = {c.name: getattr(i,c.name) for c in QuoteItem.__table__.columns if c.name not in ("id","quotation_id")}
        db.add(QuoteItem(quotation_id=new.id, **data))
    db.commit(); db.refresh(new); return quote_dict(new)

@app.get("/api/v1/quotations/{quote_id}/export.csv")
def export_csv(quote_id: str, db: Session = Depends(get_db)):
    q = db.get(Quotation, quote_id)
    if not q: raise HTTPException(404, "Quotation not found")
    def safe_cell(value):
        text = str(value)
        if text.startswith(("=", "+", "-", "@", "\t", "\r")): return "'" + text
        return text
    output = StringIO(); writer = csv.writer(output, quoting=csv.QUOTE_MINIMAL)
    writer.writerow(["Item", "Description", "Quantity", "Unit", "Rate INR", "Discount %", "Tax %", "Line taxable INR"])
    calc = recalc(q)
    for item, line in zip(q.items, calc["lines"]):
        if item.hidden: continue
        writer.writerow([safe_cell(item.title), safe_cell(item.description), line["quantity"], item.unit, str(item.unit_rate), str(item.discount_pct), str(item.gst_rate), line["taxable"]])
    data = "\ufeff" + output.getvalue()
    return Response(content=data, media_type="text/csv; charset=utf-8", headers={"Content-Disposition": f'attachment; filename="{q.quote_number.replace("/","-")}.csv"'})

@app.get("/api/v1/quotations/{quote_id}/export.pdf")
def export_pdf(quote_id: str, db: Session = Depends(get_db)):
    q = db.get(Quotation, quote_id)
    if not q: raise HTTPException(404, "Quotation not found")
    calc = recalc(q); buf = BytesIO(); c = canvas.Canvas(buf, pagesize=A4); width, height = A4
    c.setTitle(q.quote_number); c.setFont("Helvetica-Bold", 16); c.drawString(42, height-48, "AD GRAPHICS & COMPANY")
    c.setFont("Helvetica", 9); c.drawString(42, height-65, "Quotation | Kolkata, West Bengal")
    c.drawString(42, height-90, f"Quotation No: {q.quote_number}"); c.drawString(42, height-105, f"Subject: {q.title}")
    y = height-145; c.setFont("Helvetica-Bold", 8)
    for x, label in [(42,"Description"),(300,"Qty"),(350,"Unit"),(405,"Rate"),(480,"Amount")]: c.drawString(x,y,label)
    y -= 16; c.setFont("Helvetica",8)
    for item,line in zip(q.items,calc["lines"]):
        if item.hidden: continue
        if y < 100: c.showPage(); y=height-55; c.setFont("Helvetica",8)
        c.drawString(42,y,item.title[:48]); c.drawRightString(330,y,line["quantity"]); c.drawString(350,y,item.unit); c.drawRightString(455,y,str(item.unit_rate)); c.drawRightString(550,y,line["taxable"]); y-=15
    y -= 20; c.setFont("Helvetica-Bold",9)
    for label,key in [("Subtotal","subtotal"),("Quote discount","quote_discount"),("Taxable value","taxable_total"),("CGST","cgst"),("SGST","sgst"),("IGST","igst"),("Grand total","grand_total")]:
        c.drawRightString(455,y,label); c.drawRightString(550,y,calc[key]); y-=15
    c.setFont("Helvetica-Oblique",7); c.drawString(42,40,"Illustrative MVP PDF. Apply approved letterhead and CA-approved tax configuration before client dispatch.")
    c.save(); buf.seek(0)
    return Response(content=buf.read(), media_type="application/pdf", headers={"Content-Disposition": f'attachment; filename="{q.quote_number.replace("/","-")}.pdf"'})
