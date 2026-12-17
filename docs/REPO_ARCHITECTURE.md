# Repository architecture

```text
vivektyagi05/
├── README.md                    # story + auto-filled blocks (spotlight, projects, lessons, guestbook)
├── teddy.config.json            # the single place to edit projects, demos, stack, thresholds
├── teddy/                       # the Teddy engine (Python, standard library only)
│   ├── __main__.py              #   CLI: build | render | patrol | alerts | lesson | guestbook
│   ├── engine.py                #   source refresh -> state -> render -> README
│   ├── github.py                #   GitHub and LeetCode data
│   ├── patrol.py                #   live-app checks and incident transitions
│   ├── mood.py                  #   positive-only mood rules
│   ├── svg.py                   #   cards, stack, live apps board, pulse
│   ├── art.py                   #   Teddy drawing and static banners
│   ├── readme.py                #   marker-based README updates
│   ├── guestbook.py             #   sanitiser and issue processing
│   └── lessons.py               #   lessons storage
├── data/                        # state.json, lessons.json, guestbook.json
├── assets/                      # header, footer, social preview; assets/live is regenerated
├── tests/                       # automated tests
├── docs/                        # project docs, system design, Engine 5 plan/audit, discoverability and repo health
└── .github/                     # issue form and workflows: teddy-engine, guestbook, ci
```

| Decision | Why |
|---|---|
| Standard library only | No third-party runtime dependencies for the engine |
| One config file drives the page | Add a project once, the card, spotlight and checks follow |
| README edited only between marker comments | The engine can never damage the hand-written text |
| `render_all()` is pure | Testable and works offline |
| Last-known-good data is retained with source freshness metadata | Temporary API failures do not erase the profile or masquerade as fresh data |
| One concurrency group for writers | Two bots never fight over `README.md` |
