# Repository architecture

```text
vivektyagi05/
├── README.md                    # visual-first engineering portfolio (cards + Teddy Engine + stack)
├── teddy.config.json            # single config for featured projects, demos, stack, thresholds
├── teddy/                       # Teddy engine (Python, standard library only)
│   ├── __main__.py              #   CLI: build | render | validate | patrol | alerts | lesson | guestbook | commit-message
│   ├── engine.py                #   config validation -> source refresh -> state -> render -> integrity gate
│   ├── github.py                #   GitHub (user, repos, external repo, events, calendar) & LeetCode fetchers
│   ├── patrol.py                #   live-app HTTP checks, recovery timing & reliability confidence
│   ├── registry.py              #   canonical project evidence registry validator
│   ├── incidents.py             #   structured failure learning validator & Markdown renderer
│   ├── mood.py                  #   positive-only mood rules
│   ├── svg.py                   #   unified dark engineering SVG cards, Teddy telemetry & stack visuals
│   ├── art.py                   #   design system tokens, Debug Teddy mark, hero, footer & social preview
│   ├── readme.py                #   marker-based README updates and integrity validation
│   ├── git_ops.py               #   commit attribution verification & conventional commit classification
│   ├── guestbook.py             #   sanitiser and issue processing
│   ├── lessons.py               #   lessons storage
│   └── util.py                  #   paths, timestamps, JSON I/O, HTTP helper
├── data/                        # state.json, registry.json, incidents.json, guestbook.json
├── assets/                      # header, footer, social preview; assets/live is regenerated
├── scripts/                     # build_assets.py, benchmark_engine.py
├── tests/                       # automated unit and regression tests
└── docs/                        # PROJECTS.md, TEDDY_SYSTEM.md, INCIDENTS.md, adr/, experiments/
```
