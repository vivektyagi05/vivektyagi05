# Repository architecture

```text
vivektyagi05/
├── README.md                    # story + auto-filled blocks (spotlight, projects, lessons, guestbook)
├── teddy.config.json            # the single place to edit projects, demos, stack, thresholds
├── teddy/                       # the Teddy engine (Python, standard library only)
│   ├── __main__.py              #   CLI: build | render | patrol | alerts | lesson | guestbook
│   ├── engine.py                #   fetch -> patrol -> mood -> draw -> README
│   ├── github.py                #   GitHub and LeetCode data
│   ├── patrol.py                #   live-app checks
│   ├── mood.py                  #   positive-only mood rules
│   ├── svg.py                   #   cards, stack, live apps board, pulse
│   ├── art.py                   #   Teddy drawing and static banners
│   ├── readme.py                #   marker-based README updates
│   ├── guestbook.py             #   sanitiser and issue processing
│   └── lessons.py               #   lessons storage
├── data/                        # state.json, lessons.json, guestbook.json
├── assets/                      # header, footer, social preview; assets/live is regenerated
├── tests/                       # automated tests
├── docs/                        # PROJECTS, TEDDY_SYSTEM, DEBUG_TEDDY, DISCOVERABILITY, REPO_HEALTH
└── .github/                     # issue form and workflows: teddy-engine, guestbook, ci
```

| Decision | Why |
|---|---|
| Standard library only | Nothing to install, nothing to break |
| One config file drives the page | Add a project once, the card, spotlight and checks follow |
| README edited only between marker comments | The engine can never damage the hand-written text |
| `render_all()` is pure | Testable and works offline |
| Every network call can fail safely | The page only ever gets better, never worse |
| One concurrency group for writers | Two bots never fight over `README.md` |
