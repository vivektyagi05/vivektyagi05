# Featured Project Architecture Notes

Technical summaries verified directly from each repository's source code.

<a id="medicore"></a>
## 1. MediCore HMS

Full-stack Hospital Management System covering patient, doctor, administrative, and clinical operations.
[Repository](https://github.com/vivektyagi05/MediCore-HMS) · [Live Demo](https://medi-core-hms-delta.vercel.app/)

```mermaid
flowchart LR
  UI["React 19 + Vite"] -->|"REST + JWT"| API["Express 5 API"]
  UI <-->|"Socket.IO"| WS["Realtime Server"]
  API --> MW["Auth & RBAC Middleware"]
  MW --> CTRL["Domain Controllers & Services"]
  CTRL --> DB[("MongoDB")]
  CTRL --> FIN["Payment, Wallet & Refund Gateway"]
```

- **Backend engineering:** JWT authentication with refresh-session rotation, role-based access control across patient/doctor/admin/operations, appointment booking integrity, and stateful payment/wallet/refund/reconciliation workflows (Razorpay adapter + in-repo test gateway).
- **Testing:** Automated backend test runner (`backend/tests/run-all.mjs`) validating financial transitions, idempotency, and role boundaries.

---

<a id="crowdsense"></a>
## 2. CrowdSense

Bus journey planner and transit analytics platform for Delhi built on static GTFS data.
[Repository](https://github.com/vivektyagi05/CrowdSense) · [Live Demo](https://crowd-sense-silk.vercel.app/)

```mermaid
flowchart LR
  GTFS["Delhi GTFS ZIP"] --> IMP["Staged Atomic Importer"]
  IMP --> DB[("SQLite")]
  DB --> DER["Spatial Index & Clusters"]
  DER --> DB
  DB --> API["FastAPI /api/v1"]
  API --> UI["React 19 + MapLibre GL JS"]
```

- **Data pipeline & routing:** Staged, validated, atomic GTFS import handling 6,812 stops, 2,554 routes, 65,322 trips, and 2.38M+ stop-times; direct and one-transfer scheduled bus journey search with coordinate-verified transfers and geospatial stop lookup.
- **Testing:** Automated backend `pytest` suite and frontend `Vitest` suite.

---

<a id="aigen"></a>
## 3. AI Generator

Credit-based Django AI SaaS platform supporting specialized text and image generation workflows.
[Repository](https://github.com/vivektyagi05/Ai_Generator) · [Live Demo](https://ai-generator-k573.onrender.com/home/)

```mermaid
flowchart LR
  UI["Django Templates"] --> VIEWS["Views & API"]
  VIEWS --> AUTH["Session Auth + Brevo OTP"]
  VIEWS --> CRED["Atomic Credit Engine"]
  CRED --> AI["Groq / LLaMA & Pollinations"]
  VIEWS --> PAY["Razorpay Webhooks"]
  CRED --> DB[("SQLite / PostgreSQL")]
  VIEWS --> CACHE[("Redis Rate Limiter")]
```

- **Verified capabilities:** Five specialized generators (Code, Story, Application, Proposal, Photo) plus Chat; Brevo email OTP verification and IP/email login throttling; row-locked `CreditTransaction` ledger (`transaction.atomic` + `select_for_update`) with automatic refunds on provider failure; server-authoritative plan entitlements; Razorpay signature-verified webhooks; audit-safe account deletion.
- **Testing:** 838 automated Django tests across 100 test files (`accounts/tests/`).

---

<a id="collabx"></a>
## 4. Collab-X

Collaborative developer project management platform with team workspaces and GitHub OAuth integration (group project).
[Repository](https://github.com/SudarshanAg31/Collab-X)

```mermaid
flowchart LR
  UI["React + Vite + Tailwind UI"] -->|"REST + JWT"| API["Express 5 API"]
  API --> MW["Role & Workspace Middleware"]
  MW --> DB[("MongoDB")]
  API --> GH["GitHub OAuth (AES-256-GCM) & Repo API"]
```

- **Platform architecture:** Node.js/Express 5/MongoDB backend with JWT auth, AES-256-GCM encrypted GitHub OAuth tokens, transaction-guarded 2-active-project limit, skill-based project matching, applications/leave-requests, and collaborator invites.
- **Vivek Kumar's contribution (evidenced by 42 repository commits):** Built the React frontend modules for project discovery (`Discover.jsx`), project creation (`CreateProject.jsx`), project details (`ProjectDetail.jsx`, `ProjectCard.jsx`), dashboard and applications (`Dashboard.jsx`, `StatCard.jsx`, `MyApplications.jsx`, `ReceivedApplications.jsx`), and workspace collaboration pages (`WorkspaceLayout.jsx`, `WorkspaceTabs.jsx`, `Overview.jsx`, `Announcements.jsx`, `Meetings.jsx`, `NoticeBoard.jsx`, `TeamMembers.jsx`, `RepositoryExplorer.jsx`, `CommitHistory.jsx`).
