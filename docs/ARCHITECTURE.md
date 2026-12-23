# Architecture

Browser (Next.js / React / TypeScript) communicates with FastAPI through JSON REST endpoints. FastAPI owns all authoritative calculations and persistence. SQLAlchemy maps the domain to PostgreSQL; SQLite is supported for local development.

## Domain areas
- Organization and client directory
- Catalogue and rate governance
- Quotation aggregate and item lines
- Calculation policy
- Revision snapshots and generated documents
- AI draft session (planned)
- Delivery/integration event ledger (planned)

## Financial contract
Money is calculated with Python Decimal, persisted with SQL NUMERIC, and serialized as decimal strings. The current MVP applies one illustrative 18% tax rate; production must replace this with CA-approved item-level tax categories and versioned tax policy.

## Security boundary
Authentication and PostgreSQL RLS are not implemented in this foundation. Do not expose it publicly or use it for live customer quotations until the production gap register is closed.
