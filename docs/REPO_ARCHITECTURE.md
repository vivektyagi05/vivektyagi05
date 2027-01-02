# Repository architecture

```text
vivektyagi05/
├── README.md                    # concise developer portfolio + managed featured projects block
├── teddy.config.json            # single config for featured projects, demos, stack, thresholds
├── teddy/                       # Teddy engine (Python, standard library only)
│   ├── __main__.py              #   CLI: build | render | validate | patrol | alerts | lesson | guestbook | commit-message
│   ├── engine.py                #   config validation -> source refresh -> state -> render -> README integrity
│   ├── github.py                #   GitHub (user, repos, external repo, events, calendar) & LeetCode fetchers
│   ├── patrol.py                #   live-app HTTP checks and incident/recovery transitions
│   ├── mood.py                  #   positive-only mood rules
│   ├── svg.py                   #   self-hosted SVG widgets and project cards
│   ├── art.py                   #   Teddy artwork and static banners
│   ├── readme.py                #   marker-based README updates and integrity validation
│   ├── git_ops.py               #   commit attribution verification & conventional commit classification
│   ├── guestbook.py             #   sanitiser and issue processing
│   ├── lessons.py               #   lessons storage
│   └── util.py                  #   paths, timestamps, JSON I/O, HTTP helper
├── data/                        # state.json, guestbook.json
├── assets/                      # header, footer, social preview; assets/live is regenerated
├── tests/                       # automated unit and regression tests
├── docs/                        # project architecture, system design, discoverability, repo health
└── .github/                     # issue template and workflows: ci, teddy-engine, teddy-patrol, guestbook
```

| Decision | Why |
|---|---|
| Standard library only | No third-party runtime dependencies for the engine |
| One config file drives projects and checks | Add or update a project once; README, cards, and validation follow |
| README edited only between marker comments | The engine never damages hand-written portfolio sections |
| `validate` enforces README and config invariants | Prevents broken links, duplicate markers, or obsolete sections from shipping |
| `render_all()` is pure | Testable and works offline |
| Last-known-good data retained with freshness metadata | Temporary API failures do not erase state or masquerade as fresh data |
| One concurrency group (`teddy-writes`) | Scheduled workflows never race over `README.md` or `data/state.json` |
