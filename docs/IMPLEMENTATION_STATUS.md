# Implementation status and production gap register

## Implemented
- FastAPI service and OpenAPI docs.
- SQLAlchemy schema for organization, clients, catalogue, quotations, quote items and revision snapshots.
- Development database bootstrap and Alembic scaffold.
- Decimal-based deterministic calculations for area, length, count and fixed modes.
- Line and quotation discounts; hidden/optional line exclusion.
- Client and catalogue CRUD endpoints.
- Quote create/read/update, lock snapshot, branch, CSV and PDF endpoints.
- Next.js workspace, dashboard, client creation, catalogue template seeding, quote creation, finalization, branch and exports.
- Basic unit/API smoke tests.

## Not implemented — not production-ready
- Authentication, password reset, MFA, user/member management and server-enforced RBAC.
- PostgreSQL RLS, tenant-safe composite foreign keys and tenant isolation tests.
- CA-approved line-level GST engine, HSN/SAC governance, tax-inclusive pricing and tax treatment of freight/installation.
- Atomic quote numbering and optimistic concurrency.
- Database-level immutable revision protection.
- Catalogue rate approval/version history and bundle management.
- Advanced drag-and-drop, section groups, persisted column visibility and keyboard navigation.
- AI/LLM providers, RAG, voice/STT, staged review and provenance approval.
- Letterhead upload/calibration and professional PDF compositing.
- Email, Meta WhatsApp Cloud API, Google Drive, outbox and webhook verification.
- Object storage, encrypted secrets, malware scanning, audit ledger, backup/PITR and restore drills.
- Full E2E, security, accessibility, concurrency and visual regression tests.

## Production release gates
1. Complete identity/RBAC and tenant isolation.
2. Add PostgreSQL RLS and composite tenant foreign keys; test with a non-owner runtime role.
3. Implement CA-approved effective-dated tax master data and item-level calculation.
4. Add immutable revision enforcement, atomic numbering and optimistic concurrency.
5. Load approved AD Graphics catalogue rates and actual letterhead assets.
6. Configure integrations with real provider accounts and verified webhooks.
7. Run threat modelling, security tests, backup restore drills and production acceptance tests.
