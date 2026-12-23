# ADG QMS — AD Graphics & Company

Standalone quotation management system for signage, fabrication, printing, installation and interiors.

## Stack
- Next.js 15, React 19 and TypeScript frontend
- FastAPI, Python 3.12 and SQLAlchemy backend
- PostgreSQL with SQLite local development support
- Decimal-based quotation calculations
- Docker Compose development environment

## Run locally

### Backend
```bash
cd apps/api
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

### Frontend
```bash
cd apps/web
cp .env.example .env.local
npm install
npm run dev
```

Open http://localhost:3000.

### Docker
```bash
docker compose up --build
```

## Implemented foundation
- Client directory and catalogue starter templates.
- Quotation creation with dimensional area/length/count/fixed calculations.
- Line and quote discounts, draft/finalized states and revision branching.
- PDF and CSV export.
- API health and dashboard endpoints.

## Production warning
This is a development foundation, not approved for live customer quotations. Authentication, tenant isolation/RLS, CA-approved item-level GST, robust concurrency and immutability, letterhead processing, AI/voice, email/WhatsApp/Drive integrations and production security remain unfinished. Demo rates and tax defaults are not approved commercial data. See `docs/IMPLEMENTATION_STATUS.md` and `docs/ROADMAP.md`.

Never commit secrets. Configure real credentials only through deployment environment secrets.
