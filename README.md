# SportsBuddy

[![SportsBuddy CI](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/actions/workflows/ci.yml/badge.svg)](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/actions/workflows/ci.yml)

Sports Buddy — a campus sports matchmaking & anti-flake platform for university students (`v0.2.0-beta`).

- **Team**: Falcons (Group 12)
- **Course**: EE308FZ Software Engineering
- **CSDN Team Account**: https://blog.csdn.net/2601_97187573

## What's New in Beta Sprint (`v0.2.0-beta`)

- **All Alpha Defects Closed (DEF-01 – DEF-05)**: Fixed DEF-05 raw English icon keys across all frontend views via unified `sportEmoji()` mapping, completing the closure of all five Alpha defects alongside SRS credit score alignment (`docs/SRS-信用分口径对齐说明.md`).
- **One-Sentence NLP Time Matching & Reliability Weighting**: `GET /match/parse` parses Chinese time expressions (`今晚` / `明天` / `明晚` / `周末` / `上午` / `下午` / `晚上`) and campus/level synonyms, weighting high-reliability organizers (`>= 80`) and favorite sports with human-readable Chinese match explanations.
- **In-App Reminders, Credit Score Audit Logs & Personal Sports Stats**: Added `GET /me/credit-logs` (`credit_logs` table recording initial/check-in/late-cancel/no-show events), `GET /me/stats` (attendance rate, completed count, sport breakdown), and frontend UI cards on Discover, Me, and Manage pages powered by `GET /reminders`.
- **Activity Keyword Search & Pagination Fix**: Added `GET /activities?q=<keyword>` full-text substring filtering across title/location/description/sport and fixed `only_available=true` pagination ordering before `offset`/`limit`.
- **Automated CI & One-Click Demo Launcher**: Added GitHub Actions CI (`.github/workflows/ci.yml`) running `ruff`, `pytest`, `race_probe.py`, and frontend `verify.mjs` on every push/PR, plus Windows one-click launcher `start-beta.cmd`.

## Repository Structure

```
SportsBuddy/
├── .github/workflows/ci.yml # GitHub Actions CI (backend lint/pytest/race_probe + frontend verify)
├── start-beta.cmd          # Windows one-click Beta v0.2.0 local demo launcher
├── WORKLOG.md              # team work log (add a row for every change)
├── assignment2/            # Assignment 2 — Team Formation & Topic Selection
│   ├── blog/               # team blog (markdown source)
│   ├── docs/               # Requirements Specification V2.2
│   └── slides/             # topic selection presentation
├── assignment3/            # Assignment 3 — Requirement Analysis
│   ├── blog/               # new blog post (markdown)
│   ├── srs/                # SRS V3.0 / V3.1 (Word + PDF)
│   ├── diagrams/           # UML class diagram, ER diagram, etc.
│   ├── prototypes/         # interface prototypes (Figma exports, images)
│   └── slides/             # requirements analysis presentation
├── assignment4/            # Assignment 4 — Interface Prototype Design (MoDao + regression)
├── assignment6/            # Assignment 6 — Beta Sprint Deliverables (v0.2.0-beta)
│   ├── README.md           # Beta submission guide & checklist
│   ├── blogs/              # 11 CSDN Markdown blogs (collection, retrospective, plan, 5 logs, survey, summary)
│   ├── charts/             # burn-up charts (Day 1–5) & Alpha vs Beta metrics chart
│   ├── evidence/           # Beta verification reports & real-backend screenshots (shots/)
│   ├── slides/             # 14-slide Defense PPTX & reproducible build script
│   └── survey/             # 12-question campus usability survey & analysis pipeline
├── docs/                   # DEMO guide, SRS credit alignment note, Alpha test & E2E reports
└── src/                    # source code (FastAPI backend + zero-dependency ES Module frontend)
```

## How to contribute

See [CONTRIBUTING.md](CONTRIBUTING.md). Each member uploads their work to the folder
that matches their role. Put files in the right folder and open a pull request.

## Demo

To run the **Beta (`v0.2.0-beta`)** or Alpha version locally for the defence, follow [docs/DEMO.md](docs/DEMO.md).

### Windows One-Click Launch (Recommended)

```cmd
start-beta.cmd
```

This seeds the idempotent demo database, starts FastAPI on `:8000` and the frontend static server on `:5178`, and opens `http://127.0.0.1:5178/frontend/?mock=0` (accounts: `demo_org` / `demo_lisi` / `demo_wangwu`, password `demo123456`).

### Manual Launch (Windows / macOS / Linux)

```bash
# terminal A
cd src/backend && python seed_demo.py && python -m uvicorn main:app --port 8000
# terminal B
cd src/frontend && node tools/server.mjs
# open http://127.0.0.1:5178/frontend/?mock=0  (demo_lisi / demo123456)
# Swagger UI: http://127.0.0.1:8000/docs
```

## Testing & CI

Continuous integration runs automatically via [`.github/workflows/ci.yml`](.github/workflows/ci.yml) on `push` and `pull_request` to `main` and `feat/**`:
- `backend-check` (Python 3.11): `ruff check .` → `pytest -q` → `python tools/race_probe.py`
- `frontend-check` (Node 20): `node src/frontend/tools/verify.mjs`

Backend tests run against an in-memory SQLite database, no external setup required:

```bash
cd src/backend
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m pytest -q                  # 115 tests: Alpha 12 acceptance files + E2E + Beta suites
python -m ruff check .               # code standard check (0 errors)
python tools/race_probe.py           # DEF-01 regression probe (exit 0 = capacity holds)
```

Frontend programmatic verification (zero-dependency, no browser required):

```bash
node src/frontend/tools/verify.mjs   # 234 assertions: API contract, rules, UI views, DEF-05 & Beta UI
```

UI end-to-end test & Beta real-backend screenshot capture (real backend + headless Edge):

```bash
# 1) backend on :8000 with a throwaway database
cd src/backend
SPORTMATE_DATABASE_URL=sqlite:///./e2e.db python -m uvicorn main:app --port 8000
# 2) static frontend on :5178 (another terminal)
cd src/frontend && node tools/server.mjs
# 3) drive the browser E2E (screenshots land in docs/e2e/)
node src/frontend/tools/e2e.mjs --out=docs/e2e
# 4) capture 9 Beta showcase screenshots (seed_demo.py first)
node src/frontend/tools/shot_beta.mjs --out=assignment6/evidence/shots
```

> 若你的环境使用 `py` 启动器，把上面的 `python` 换成 `py` 即可。
> Windows 下设置环境变量用 `$env:SPORTMATE_DATABASE_URL="sqlite:///./e2e.db"`。

Test reports & evidence:

- [`assignment6/evidence/`](assignment6/evidence/) — Beta Sprint verification evidence & real-backend screenshots
- [`docs/SRS-信用分口径对齐说明.md`](docs/SRS-信用分口径对齐说明.md) — SRS V3.1 vs implementation credit score reconciliation
- [`docs/test-report-2026-11-28.md`](docs/test-report-2026-11-28.md) — Alpha regression after the DEF-01/DEF-02 fixes
- [`docs/e2e/e2e-report-2026-11-28.md`](docs/e2e/e2e-report-2026-11-28.md) — Alpha UI E2E run and the defects it found
- [`docs/alpha-test-report-2026-11-24.md`](docs/alpha-test-report-2026-11-24.md) — first Alpha test round
