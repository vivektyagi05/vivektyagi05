# Vivek Kumar

**Software Developer | Java & Backend Engineering**

[GitHub](https://github.com/vivektyagi05) · [LinkedIn](https://linkedin.com/in/vivektyagi007) · [LeetCode](https://leetcode.com/vivek_tyagi007) · [Email](mailto:thelegendofvivek0001@gmail.com)

---

## About Me

B.Tech Computer Science and Engineering undergraduate at GLA University, Mathura (2024–2028), focused on backend engineering, REST API design, and Data Structures & Algorithms in Java. I build modular backend systems with authentication, role-based access control, transactional data integrity, and automated testing.

---

## Technical Skills

| Category | Technologies & Fundamentals |
|---|---|
| **Languages** | Java (Primary), Python, JavaScript, SQL |
| **Backend Frameworks** | Spring Boot, Spring Security, Node.js, Express.js, FastAPI, Django |
| **Frontend** | React |
| **Databases** | MySQL, MongoDB, SQLite |
| **API & Realtime** | REST APIs, JWT, Socket.IO |
| **Tools** | Git, GitHub, Docker |
| **Core CS** | DSA, OOP, DBMS, Operating Systems, Computer Networks |

---

## Featured Projects

<!-- teddy:projects:start -->
### 1. MediCore HMS

Full-stack Hospital Management System for patient, doctor, administrative, and clinical operations.

**Stack:** React, Express, MongoDB, Socket.IO, Razorpay  
**Links:** [Repository](https://github.com/vivektyagi05/MediCore-HMS) · [Live Demo](https://medi-core-hms-delta.vercel.app/) · [Architecture](docs/PROJECTS.md#medicore)

- JWT authentication with refresh-session rotation and role-based access control across patient, doctor, and admin workflows.
- Appointment booking integrity, real-time notifications via Socket.IO, and server-verified payment, wallet, refund, and reconciliation lifecycles.
- Automated backend test suite (`backend/tests/run-all.mjs`) covering financial state transitions, duplicate-processing protection, and access boundaries.

### 2. CrowdSense

Bus journey planner and transit analytics platform built on Delhi static GTFS feeds.

**Stack:** FastAPI, SQLite, React, MapLibre  
**Links:** [Repository](https://github.com/vivektyagi05/CrowdSense) · [Architecture](docs/PROJECTS.md#crowdsense)

- Staged, validated, atomic GTFS importer processing 6,812 stops, 2,554 routes, 65,322 trips, and 2.38M+ stop-times into SQLite.
- Direct and one-transfer scheduled bus journey search with coordinate-based transfer validation and spatial stop/cluster lookup.
- Automated backend (`pytest`) and frontend (`Vitest`) test suites verifying GTFS ingestion, routing, and API contracts.

### 3. AI Generator

Credit-based Django AI SaaS platform supporting specialized text and image generation workflows.

**Stack:** Python, Django, Redis, Razorpay, Groq  
**Links:** [Repository](https://github.com/vivektyagi05/Ai_Generator) · [Architecture](docs/PROJECTS.md#aigen)

- Five specialized generators (Code, Story, Application, Proposal, Photo) plus Chat via Groq/LLaMA and Pollinations with automatic credit refunds on provider failure.
- Email OTP verification via Brevo, IP and email login throttling, Redis-backed rate limiting, and audit-safe account deletion.
- Row-locked `CreditTransaction` ledger (`select_for_update`), server-authoritative plan entitlements, Razorpay signature-verified webhooks, and 838 automated tests.

### 4. Collab-X · _Frontend Contributor (React)_

Collaborative developer project management platform with team workspaces and GitHub OAuth integration.

**Stack:** React, Vite, Tailwind CSS, Node.js, Express, MongoDB  
**Links:** [Repository](https://github.com/SudarshanAg31/Collab-X) · [Architecture](docs/PROJECTS.md#collabx)

- Platform features JWT authentication, encrypted GitHub OAuth tokens (AES-256-GCM), a transaction-guarded 2-active-project limit, skill-based project matching, and collaborator invites.
- Individual contribution (42 commits): built React pages and workspace components for project discovery, creation, applications, team members, announcements, meetings, notice board, repository explorer, and commit history.
<!-- teddy:projects:end -->

---

## Java & DSA

| Area | Project / Proof | Status |
|---|---|---|
| **Java & DSA** | 500+ LeetCode problems solved in Java ([LeetCode](https://leetcode.com/vivek_tyagi007) · [Repository](https://github.com/vivektyagi05/LEET_CODE_QUESTIONS)) | Practising |
| **Spring Boot** | [Smart Attendance System](https://github.com/vivektyagi05/Smart-Attendance-System) — role-based attendance prototype | Learning by building |
| **Core Java & OOP** | [Student Management System](https://github.com/vivektyagi05/CodeAlpha_StudentManagementSystem) (Swing + MySQL), [Hotel Reservation System](https://github.com/vivektyagi05/CodeAlpha_HotelReservationSystem) | Completed |

---

## Experience

**Java Developer Intern (Virtual)** — CodeAlpha · *February 2026*
- Built Core Java and object-oriented desktop/console applications backed by MySQL, implementing modular CRUD workflows and reservation state management.

---

## Education

**B.Tech in Computer Science and Engineering** — GLA University, Mathura *(2024–2028)*
- CGPA: 7.3

---

## Relevant Certifications

- **Java Programming Virtual Internship Certificate** — CodeAlpha *(February 2026)*
