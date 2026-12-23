# ADG QMS — AD Graphics & Company

Standalone quotation management system for signage, fabrication, printing, installation and interiors.

## Source package

The complete initial source snapshot is provided in `source/adg-qms-source.tar.gz`. Extract it to obtain the application workspace. The archive excludes Git metadata and secrets.

## Stack
- Next.js 15, React 19 and TypeScript frontend
- FastAPI, Python 3.12 and SQLAlchemy backend
- PostgreSQL with SQLite local development support
- Decimal-based quotation calculations
- Docker Compose development environment

## Local run

```bash
tar -xzf source/adg-qms-source.tar.gz
cd adg-qms
cp apps/api/.env.example apps/api/.env
cd apps/api && pip install -r requirements.txt && uvicorn app.main:app --reload
```

In another terminal:

```bash
cd adg-qms/apps/web
cp .env.example .env.local
npm install && npm run dev
```

See `docs/IMPLEMENTATION_STATUS.md` and `docs/ROADMAP.md` for implemented features and production gaps. This is a development foundation, not yet approved for live customer quotations: authentication, tenant isolation, CA-approved GST configuration, concurrency controls, integrations and production hardening remain required.
