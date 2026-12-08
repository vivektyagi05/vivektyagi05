<div align="center">

<img src="assets/header.svg" alt="Vivek Kumar (विवेक): backend and full-stack developer learning one bug at a time. Debug Teddy waves from the corner." width="100%" />

<p>
  <a href="https://github.com/vivektyagi05"><img src="https://img.shields.io/badge/GitHub-vivektyagi05-181717?style=for-the-badge&logo=github" alt="GitHub" /></a>
  <a href="https://linkedin.com/in/vivektyagi007"><img src="https://img.shields.io/badge/LinkedIn-connect-0A66C2?style=for-the-badge&logo=linkedin" alt="LinkedIn" /></a>
  <a href="https://leetcode.com/vivek_tyagi007"><img src="https://img.shields.io/badge/LeetCode-vivek__tyagi007-FFA116?style=for-the-badge&logo=leetcode&logoColor=black" alt="LeetCode" /></a>
  <a href="mailto:thelegendofvivek0001@gmail.com"><img src="https://img.shields.io/badge/Email-say%20hi-EA4335?style=for-the-badge&logo=gmail&logoColor=white" alt="Email" /></a>
</p>

<sub>
<a href="#teddy">🧸 Teddy</a> ·
<a href="#pulse">📊 Pulse</a> ·
<a href="#journey">🗺️ Journey</a> ·
<a href="#workshop">🛠️ Workshop</a> ·
<a href="#training">🏋️ Training</a> ·
<a href="#guestbook">📖 Guestbook</a>
</sub>

</div>

**Vivek Kumar (विवेक)** is a B.Tech CSE student and **backend / full-stack developer from India**, building with **Java + Spring Boot, Node.js + Express, React, MongoDB, Django and FastAPI**. *Viveka* means discernment: knowing what really matters. That is the goal of every project below: not just making it run, but knowing **why** it runs.

> [!NOTE]
> **Everything on this page is real and alive.** The mood, the numbers, the demo status and the guestbook are produced by my own Python code (the *Teddy engine*) running on GitHub Actions. No third-party widgets that can die, no fake stats.

<a id="teddy"></a>

## 🧸 Meet Teddy: the reason this page is alive

<img src="assets/live/teddy-live.svg" width="100%" alt="Teddy's live mood, computed from my real GitHub activity and the health of my deployed projects." />

Teddy started as my rubber-duck debugging buddy: *if I can't explain it to Teddy, I don't understand it yet.* Then I gave him real jobs. **Each job exists because of a problem I actually ran into:**

| 🧸 Teddy's job | The real problem | How it works | Where to see it |
|---|---|---|---|
| 🩺 **Watcher** | Free-tier demos sleep or break silently, and a visitor clicks a dead link | Every 6 h Teddy opens each live project, retries once, alarms only after **2 failed patrols** | [Patrol board](#pulse) · [`teddy/patrol.py`](teddy/patrol.py) |
| 📊 **Mirror** | Third-party stat widgets die (mine showed `402` errors) | My code reads the GitHub API and **draws its own SVG cards** | [Pulse](#pulse) · [`teddy/svg.py`](teddy/svg.py) |
| 🧠 **Memory** | I fix a bug, then forget what it taught me | `python -m teddy lesson` asks 3 questions and the answer lands on this page | [Lessons](#training) · [`teddy/lessons.py`](teddy/lessons.py) |
| 📖 **Host** | A profile is one-way: you read, you leave | Open an issue form, an Action cleans the text and adds you to the guestbook | [Guestbook](#guestbook) · [`teddy/guestbook.py`](teddy/guestbook.py) |

**Why does his mood change?** It is computed, never typed:

| Mood | Triggered when |
|---|---|
| 😟 **worried** | a live demo failed **two patrols in a row** |
| 😴 **napping** | no push for **7+ days** |
| 🤩 **buzzing** | **5+ pushes** in the last 7 days |
| 😊 **happy** | everything is fine |

<details>
<summary><b>🔌 How the pieces connect (end to end)</b></summary>

```mermaid
flowchart LR
  subgraph IN["Sources"]
    GH[("GitHub API")]
    DM["7 live demos"]
    LC["LeetCode"]
    IS["Guestbook issue form"]
    ME["python -m teddy lesson"]
  end
  subgraph ENG["Teddy engine on GitHub Actions"]
    FE["fetch"] --> RE["render"]
    PA["patrol"] --> MO["mood"] --> RE
    SA["sanitiser"] --> RE
  end
  GH --> FE
  LC --> FE
  DM --> PA
  IS --> SA
  ME --> RE
  RE --> OUT["assets/live/*.svg + README blocks"] --> PAGE["this profile page"]
```

Failures never make the page worse: if any source is unreachable, Teddy keeps the last good value. Full design notes in [`docs/TEDDY_SYSTEM.md`](docs/TEDDY_SYSTEM.md).
</details>

<a id="pulse"></a>

## 📊 Pulse: my real numbers

<img src="assets/live/dashboard.svg" width="100%" alt="GitHub pulse: repositories, stars, followers, contributions, streaks, LeetCode solved, language share and a contribution heat map, all drawn by my own code." />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/vivektyagi05/vivektyagi05/output/github-snake-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/vivektyagi05/vivektyagi05/output/github-snake.svg" />
  <img alt="A snake eating my contribution graph" src="https://raw.githubusercontent.com/vivektyagi05/vivektyagi05/output/github-snake-dark.svg" width="100%" />
</picture>

### 🩺 Are my projects actually running right now?

<img src="assets/live/patrol.svg" width="100%" alt="Live patrol of my deployed projects: status, HTTP code and response time." />

> [!TIP]
> **WAKING** is not a bug: free hosting (Render, Vercel) puts idle apps to sleep, and the first visit wakes them in a few seconds. If a demo is slow, give it 30 seconds. 🧸

<a id="journey"></a>

## 🗺️ Journey: from `printf` to real-time systems

My public repos tell the story honestly. *(Chapters, not exact dates.)*

```mermaid
timeline
    title How my projects evolved
    Roots : C programming : Java OOP basics : Python tools
    Frontend craft : HTML CSS and JavaScript : Weather and theme experiments
    Full-stack : Django Flask and FastAPI : React Express and MongoDB
    AI-powered products : Groq and Gemini : n8n automation
    Systems thinking : Socket.IO real-time : GTFS geospatial data : Spring Boot
```

| Chapter | Proof in my repos | What it taught me |
|---|---|---|
| 🌱 **Roots** | [C-programming](https://github.com/vivektyagi05/C-programming), [Simple-Bank-Account-](https://github.com/vivektyagi05/Simple-Bank-Account-), [Port_Scanner](https://github.com/vivektyagi05/Port_Scanner) | Fundamentals decide how fast everything later is learned |
| 🎨 **Frontend craft** | [frontend-theme-lab](https://github.com/vivektyagi05/frontend-theme-lab), [WeatherNow](https://github.com/vivektyagi05/WeatherNow) | A UI is a system too: themes, state, accessibility |
| 🔧 **Full-stack** | [MediCore HMS](https://github.com/vivektyagi05/MediCore-HMS), [TaskMaster-API](https://github.com/vivektyagi05/TaskMaster-API), [FocusMonitor](https://github.com/vivektyagi05/FocusMonitor) | Decide **who can do what** before writing endpoints |
| 🤖 **AI products** | [NovaAI](https://github.com/vivektyagi05/NovaAI), [DocChecker-AI](https://github.com/vivektyagi05/DocChecker-AI), [Ai_Generator](https://github.com/vivektyagi05/Ai_Generator) | An AI feature is still a backend problem: streaming, auth, errors |
| 🧭 **Systems thinking** | [PulseJam](https://github.com/vivektyagi05/Btech_ICP_3SA_IB_PS06), [CrowdSense](https://github.com/vivektyagi05/CrowdSense), [Smart-Attendance-System](https://github.com/vivektyagi05/Smart-Attendance-System) | Who owns the truth, and how messy data becomes clean answers |

<a id="workshop"></a>

## 🛠️ Workshop: flagship builds

Each build has a **simplified architecture** (my own view of how the parts talk) and the **lesson** it gave me.

<details>
<summary><b>🏥 MediCore HMS</b> · hospital management with role-based access · <i>React · Express · MongoDB · JWT</i></summary>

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
💡 **Lesson:** roles are an architecture decision, not a patch. [Repository →](https://github.com/vivektyagi05/MediCore-HMS)
</details>

<details>
<summary><b>🤖 SmartAttend AI</b> · attendance with a face-recognition service · <i>React · Express · MongoDB · Docker</i></summary>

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
💡 **Lesson:** keep the AI part a separate service, so the core system doesn't care when the model changes. [Repository →](https://github.com/vivektyagi05/SmartAttend-AI)
</details>

<details>
<summary><b>🎧 PulseJam</b> · real-time listening rooms · <i>React · Node · Socket.IO</i></summary>

```mermaid
flowchart LR
  L1["Listener A"] <-->|"Socket.IO"| S{{"Node server"}}
  L2["Listener B"] <-->|"Socket.IO"| S
  S --> R["Room state"]
  R --> Q["Shared queue"]
  R --> P["Playback position"]
```
💡 **Lesson:** in real-time apps the hard question is *who owns the truth*. The server decides; clients listen. [Repository →](https://github.com/vivektyagi05/Btech_ICP_3SA_IB_PS06)
</details>

<details>
<summary><b>💬 NovaAI</b> · AI chat that streams answers · <i>React + TypeScript · Express · Gemini</i></summary>

```mermaid
sequenceDiagram
  participant U as React UI
  participant A as Express API
  participant G as Gemini
  U->>A: message (JWT)
  A->>G: prompt
  G-->>A: token stream
  A-->>U: Server-Sent Events
```
💡 **Lesson:** streaming is a UX feature *and* a backend problem: errors mid-stream, auth on a long connection. [Repository →](https://github.com/vivektyagi05/NovaAI)
</details>

<details>
<summary><b>🚌 CrowdSense</b> · public-transport analytics · <i>Python · FastAPI · React</i></summary>

```mermaid
flowchart LR
  G["GTFS feeds"] --> I["Ingestion"] --> GP["Geospatial processing"] --> AN["Crowd + route analytics"] --> API["FastAPI"] --> UI["React map UI"]
```
💡 **Lesson:** messy real-world data is the real boss, so clean pipelines beat clever models. [Repository →](https://github.com/vivektyagi05/CrowdSense)
</details>

<details>
<summary><b>📚 More projects</b> · CRM, AI apps, tools, Java · with live demos</summary>

| Project | What it does | Stack | Demo |
|---|---|---|---|
| [AI Academia CRM](https://github.com/vivektyagi05/Ai-academia-CRM) | Academic partnerships, pipelines, meetings, documents | React · Express · MongoDB | |
| [AI-News-Intelligence-Platform](https://github.com/vivektyagi05/AI-News-Intelligence-Platform) | Collects, analyses and visualises AI news with n8n | Node · React · TS | [live](https://ai-news-intelligence-platform-ur8l.vercel.app/) |
| [Ai_Generator](https://github.com/vivektyagi05/Ai_Generator) | AI app with OTP login and chat history | Django · Groq | [live](https://ai-generator-k573.onrender.com/home/) |
| [DocChecker-AI](https://github.com/vivektyagi05/DocChecker-AI) | Contract analysis and risk assessment | Flask · Gemini | [live](https://docchecker-ai.onrender.com/) |
| [TaskMaster-API](https://github.com/vivektyagi05/TaskMaster-API) | Task REST API with Swagger docs | FastAPI · SQLAlchemy | |
| [FocusMonitor](https://github.com/vivektyagi05/FocusMonitor) | Productivity and system monitoring | Django · Flutter | |
| [Smart-Attendance-System](https://github.com/vivektyagi05/Smart-Attendance-System) | Employee attendance prototype with roles | Spring Boot ☕ | |
| [frontend-theme-lab](https://github.com/vivektyagi05/frontend-theme-lab) | Dark-mode architecture and accessibility | HTML · CSS · JS | [live](https://frontend-theme-lab.vercel.app) |
| [code-in-action](https://github.com/vivektyagi05/code-in-action) | Animation and responsive design in vanilla JS | HTML · CSS · JS | [live](https://code-in-action.vercel.app/) |
| [WeatherNow](https://github.com/vivektyagi05/WeatherNow) | Real-time forecasts, glassmorphism UI | JavaScript | [live](https://weather-checker-six-teal.vercel.app) |
| [CodeAlpha Student Management](https://github.com/vivektyagi05/CodeAlpha_StudentManagementSystem) | Java Swing + MySQL internship project | Java | |
| [AES tool](https://github.com/vivektyagi05/AES-Encryption-Decryption-Web-Tool) · [Port scanner](https://github.com/vivektyagi05/Port_Scanner) | Security learning tools | Python | |

</details>

<a id="training"></a>

## 🏋️ Training ground

| Track | Status |
|---|---|
| ☕ **DSA in Java** | Solutions in [LEET_CODE_QUESTIONS](https://github.com/vivektyagi05/LEET_CODE_QUESTIONS): recursion, backtracking, trees, graphs, DP. The solved count is in the Pulse card above. |
| 🚩 **CTFs** | IIT Jodhpur (offline CTF) · IIT (BHU) Varanasi CodeFest'26 CTF. They taught me to ask *"how would I break my own auth?"* before calling it done. |
| 📜 **Certificate** | CodeAlpha: Java Programming Virtual Internship (Feb 2026) |

<!-- teddy:lessons:start -->
<!-- teddy:lessons:end -->

### 📓 Teddy's logbook: what I pushed most recently

<!-- teddy:logbook:start -->
| Repo | What it is | Language | Last push |
|---|---|---|---|
| [**Btech_ICP_3SA_IB_PS06**](https://github.com/vivektyagi05/Btech_ICP_3SA_IB_PS06) | PulseJam is a real-time collaborative music listening platform featuring synchronized playback, shared queues, listener reactions, and room-based listening experiences powered by WebSockets and Socket.IO. | JavaScript | 06 Dec 2026 |
| [**LEET_CODE_QUESTIONS**](https://github.com/vivektyagi05/LEET_CODE_QUESTIONS) | Best Question in Java. | Java | 29 Nov 2026 |
| [**CrowdSense**](https://github.com/vivektyagi05/CrowdSense) | CrowdSense is a transit analytics platform for GTFS data ingestion, geospatial processing, crowd monitoring, route analysis, and public transport insights. | Python | 21 Nov 2026 |
| [**MediCore-HMS**](https://github.com/vivektyagi05/MediCore-HMS) | Modular Hospital Management System built with React, Express, MongoDB, and JWT. Designed with role-based access control, scalable architecture, and healthcare workflow management. | JavaScript | 13 Nov 2026 |
| [**tws-earbuds-intelligence**](https://github.com/vivektyagi05/tws-earbuds-intelligence) | Engineering-focused TWS earbuds intelligence prototypes for speech isolation, earbud recovery, listening exposure, and predictive battery intelligence. | Python | 12 Nov 2026 |
<!-- teddy:logbook:end -->

<a id="guestbook"></a>

## 📖 Guestbook: say hi to Teddy

Sign it in 20 seconds: **[✍️ open the guestbook form](https://github.com/vivektyagi05/vivektyagi05/issues/new?template=guestbook.yml)**. An Action reads your note, **strips links and special characters for safety**, adds it below and closes the issue. One note per person per day.

<!-- teddy:guestbook:start -->
_No signatures yet. Be the first to make Teddy smile 🧸_
<!-- teddy:guestbook:end -->

<div align="center">

<img src="assets/footer.svg" width="100%" alt="A sleepy teddy bear says: thanks for stopping by. Keep learning, keep building, commit early." />

<sub>
Built from scratch, with Teddy · [how it works](docs/TEDDY_SYSTEM.md) · [debugging playbook](docs/DEBUG_TEDDY.md) · [repo architecture](docs/REPO_ARCHITECTURE.md)<br/>
If this inspires you, make yours <i>yours</i>. A ⭐ or a mention is always appreciated. 🧸
</sub>

</div>
