# Project architecture notes

Simplified diagrams, drawn from each repository's README and description. Open the repo for the full detail.

<a id="medicore"></a>
## MediCore HMS
Hospital management with **role-based access** for patients, doctors and appointments. [Code](https://github.com/vivektyagi05/MediCore-HMS) · [Live](https://medi-core-hms-delta.vercel.app/)

```mermaid
flowchart LR
  UI["React + Vite"] -->|"REST + JWT"| API["Express API"]
  API --> MW{"Auth + role middleware"}
  MW --> P["Patients"]
  MW --> D["Doctors"]
  MW --> A["Appointments"]
  P --> DB[("MongoDB")]
  D --> DB
  A --> DB
```
**What it proves:** access control decided up front and enforced in one middleware layer.

<a id="ainews"></a>
## AI News Intelligence
Collects, analyses and visualises AI news through automated pipelines. [Code](https://github.com/vivektyagi05/AI-News-Intelligence-Platform) · [Live](https://ai-news-intelligence-platform-ur8l.vercel.app/)

```mermaid
flowchart LR
  S["News sources"] --> N8["n8n workflows"] --> API["Node.js API"] --> DB[("MongoDB")]
  API --> UI["React + TypeScript dashboard"]
```
**What it proves:** an automation pipeline taken all the way to a deployed product.

<a id="aigen"></a>
## AI Generator
Django app on Groq with OTP login, secure authentication and chat history. [Code](https://github.com/vivektyagi05/Ai_Generator) · [Live](https://ai-generator-k573.onrender.com/home/)

```mermaid
flowchart LR
  U["Browser"] --> V["Django views"]
  V --> AU["Auth + OTP verification"]
  V --> G["Groq LLM API"]
  V --> DB[("Chat history")]
```
**What it proves:** real authentication flows and an LLM integrated behind a backend.

<a id="smartattend"></a>
## SmartAttend AI
Attendance platform with a separate face-recognition service. [Code](https://github.com/vivektyagi05/SmartAttend-AI)

```mermaid
flowchart LR
  UI["React UI"] -->|"REST + JWT"| API["Express API"]
  API --> DB[("MongoDB")]
  API -->|"HTTP"| AI["Face-recognition service"]
  subgraph DK["Docker setup"]
    API
    AI
  end
```
**What it proves:** the AI part is its own service, so the core system does not care when the model changes.

<a id="pulsejam"></a>
## PulseJam
Real-time listening rooms with synchronized playback and shared queues. [Code](https://github.com/vivektyagi05/Btech_ICP_3SA_IB_PS06)

```mermaid
flowchart LR
  L1["Listener A"] <-->|"Socket.IO"| S{{"Node server"}}
  L2["Listener B"] <-->|"Socket.IO"| S
  S --> R["Room state"]
  R --> Q["Shared queue"]
  R --> P["Playback position"]
```
**What it proves:** one source of truth. The server owns room state, clients follow it.

<a id="crowdsense"></a>
## CrowdSense
Transit analytics built with a hackathon team of three. [Code](https://github.com/vivektyagi05/CrowdSense)

```mermaid
flowchart LR
  G["GTFS feeds"] --> I["Ingestion"] --> GP["Geospatial processing"] --> AN["Crowd + route analytics"] --> API["FastAPI"] --> UI["React map UI"]
```
**What it proves:** turning messy real-world data into a clean pipeline, and working in a team.
