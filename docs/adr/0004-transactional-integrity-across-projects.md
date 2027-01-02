# ADR-0004: Transactional Integrity Across Featured Systems

## Context
Across the four featured repositories, correctness failures occur under concurrency, partial writes, or untrusted client callbacks: double-charging credits, trusting client-side payment callbacks, corrupting multi-million-row transit databases during import, or exceeding team project limits.

## Decision
Each system isolates critical state transitions behind explicit server-side boundaries:
- **AI Generator (`Ai_Generator`):** `CreditTransaction` ledger entries inside `transaction.atomic()` + `select_for_update()` with unique `(account, reference_id, transaction_type)` idempotency keys and signature-verified Razorpay webhooks.
- **MediCore HMS (`MediCore-HMS`):** Payment, wallet, refund, and reconciliation lifecycles isolated behind `backend/payments/paymentGateway.js` with server-side validation rather than trusting browser callbacks.
- **CrowdSense (`CrowdSense`):** Staged SQLite build (`<db>.staging`), row/referential validation, and atomic rename with automatic `<db>.previous` restore in `backend/app/gtfs/importer.py`.
- **Collab-X (`SudarshanAg31/Collab-X`):** Mongoose transactions incrementing `projectGuardVersion` to serialize concurrent project-creation requests against the 2-active-project limit, plus AES-256-GCM encryption for GitHub OAuth tokens.

## Verification
Documented in [data/registry.json](../../data/registry.json) with explicit verification boundaries (e.g., SQLite concurrency tests vs PostgreSQL production locking, test payment gateway vs live Razorpay sandbox).
