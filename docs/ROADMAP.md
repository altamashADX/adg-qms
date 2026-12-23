# Build roadmap

## Sprint 1 — core safety
- Authentication, membership, role checks and organization scoping.
- PostgreSQL RLS and tenant-safe composite foreign keys.
- Atomic quote numbering and optimistic concurrency.
- Versioned calculation policy and item-level GST engine.

## Sprint 2 — quotation editor
- Section groups, persisted column order/visibility, row reorder and keyboard navigation.
- Catalogue drag-insertion, bundles, rate approval and history.
- Draft autosave and conflict resolution.

## Sprint 3 — documents
- Actual ADG letterhead upload and safe-area preview.
- Unicode PDF font embedding, Indian amount-in-words, page headers/footers and UPI QR.
- PDF regression suite against real quotations.

## Sprint 4 — AI and voice
- Provider adapters and admin-configured model routing.
- Bengali-English/Hinglish STT evaluation.
- Retrieval-grounded parser, field evidence, staging review and approval gate.
- Golden evals and prompt-injection tests.

## Sprint 5 — delivery
- Email, Meta WhatsApp Cloud API and Google Drive integration.
- Transactional outbox, webhook signature validation, idempotency and retries.

## Sprint 6 — production hardening
- Security review, accessibility, concurrency/load testing.
- Encrypted backup and restore drills.
- Monitoring, incident runbooks, deployment rollback and release checklist.
