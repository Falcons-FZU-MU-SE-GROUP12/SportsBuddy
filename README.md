# SportsBuddy

Sports Buddy — a sports matchmaking platform for university students.

- **Team**: Falcons (Group 12)
- **Course**: EE308FZ Software Engineering
- **CSDN Team Account**: https://blog.csdn.net/2601_97187573

## Repository Structure

```
SportsBuddy/
├── WORKLOG.md              # team work log (add a row for every change)
├── assignment2/            # Assignment 2 — Team Formation & Topic Selection
│   ├── blog/               # team blog (markdown source)
│   ├── docs/               # Requirements Specification V2.2
│   └── slides/             # topic selection presentation
├── assignment3/            # Assignment 3 — Requirement Analysis
│   ├── blog/               # new blog post (markdown)
│   ├── srs/                # SRS V3.0 (Word + PDF)
│   ├── diagrams/           # UML class diagram, ER diagram, etc.
│   ├── prototypes/         # interface prototypes (Figma exports, images)
│   └── slides/             # requirements analysis presentation
└── src/                    # source code (added in the development phase)
```

## How to contribute

See [CONTRIBUTING.md](CONTRIBUTING.md). Each member uploads their work to the folder
that matches their role. Put files in the right folder and open a pull request.

## Demo & Public Deployment (Beta v0.2.0-beta)

- **Public Frontend (GitHub Pages, Live)**: https://falcons-fzu-mu-se-group12.github.io/SportsBuddy/src/frontend/frontend/
- **Public Backend (FastAPI Cloud, Live)**: https://sportmate-backend.fastapicloud.dev
  - Health Check: https://sportmate-backend.fastapicloud.dev/health
  - Interactive Swagger Docs: https://sportmate-backend.fastapicloud.dev/docs
- **Guides & Aligned Specs**:
  - Demo Guide: [`docs/DEMO.md`](docs/DEMO.md)
  - Backend Deployment Guide: [`docs/deploy-backend-render.md`](docs/deploy-backend-render.md)
  - Frontend Hosting Guide: [`docs/deploy-frontend-pages.md`](docs/deploy-frontend-pages.md)
  - SRS Credit Rules Alignment (DOC-02): [`docs/srs-credit-rules-sync.md`](docs/srs-credit-rules-sync.md) (initial `80`, check-in `+2`, late cancel `<2h` `-2`, no-show `-10`, range `[0, 100]`, `<60` blocked)
  - B7 LLM Fallback Contract (`#32`): [`docs/b7-llm-fallback-contract.md`](docs/b7-llm-fallback-contract.md)
  - B8 Notification Centre API (`#33`): [`docs/b8-notification-centre-api.md`](docs/b8-notification-centre-api.md)
  - Backend Coding Standard: [`docs/coding-standard-backend.md`](docs/coding-standard-backend.md)

> **Important (DEF-08 / Local Dev Override)**: `src/frontend/frontend/index.html` defaults to the live public backend (`useMock: false`, `apiBaseUrl: https://sportmate-backend.fastapicloud.dev`) for one-click grading/demo. When running locally or executing local E2E tests, **always append `?mock=0&api=http://127.0.0.1:8000`** so local writes never pollute the public demo database; append `?mock=1` for offline fallback.

```bash
# terminal A (local backend)
cd src/backend && python seed_demo.py && python -m uvicorn main:app --port 8000
# terminal B (local static frontend)
cd src/frontend && node tools/server.mjs
# open http://127.0.0.1:5178/frontend/?mock=0&api=http://127.0.0.1:8000  (demo_org / demo123456)
```

## Testing

Backend tests run against an in-memory SQLite database, no setup required. Recommended Python version: **3.11 / 3.12** (see `src/backend/.python-version`); on **Python 3.14**, install `pydantic>=2.12.5` if `pydantic==2.10.4` lacks a prebuilt wheel (DOC-03).

```bash
cd src/backend
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m pytest                     # 183 tests: 12/12 baseline (181) + 12/13 B7 evening draft fix (2)
python -m ruff check .               # code standard check (0 errors)
python tools/race_probe.py           # DEF-01 regression probe (exit 0 = capacity holds)
python tools/warmup_public.py        # public FastAPI Cloud warm-up probe (exit 0 = all 200)
cd ../frontend && node tools/verify.mjs  # 230 frontend static & contract checks (incl. B8 L, DEF-09 M, B7 N & multi-tab/NLP/modal/form O)
```

UI end-to-end test (real local backend + real headless browser, covers login → review):

```bash
# 1) backend on :8000 with a throwaway database
cd src/backend
SPORTMATE_DATABASE_URL=sqlite:///./e2e.db python -m uvicorn main:app --port 8000
# 2) static frontend on :5178 (another terminal)
cd src/frontend && node tools/server.mjs
# 3) drive the browser against local backend (?api= override avoids public DB), screenshots land in docs/e2e/
E2E_WEB="http://127.0.0.1:5178/frontend/?api=http://127.0.0.1:8000" node src/frontend/tools/e2e.mjs --out=docs/e2e
```

> 若你的环境使用 `py` 启动器，把上面的 `python` 换成 `py` 即可。
> Windows 下设置环境变量用 `$env:SPORTMATE_DATABASE_URL="sqlite:///./e2e.db"`。

Test & smoke reports:

- [`docs/beta-summary-3.3-runnable-info.md`](docs/beta-summary-3.3-runnable-info.md) — Beta Sprint Summary Section 3.3 Runnable Info (live URLs, Deployment `1a7a8b46`, demo accounts & local/Docker runbook)
- [`docs/beta-testing/public-smoke-2026-12-12.md`](docs/beta-testing/public-smoke-2026-12-12.md) — Beta Day 5 final `main` deploy (`1a7a8b46`) dual-end smoke (GitHub Pages DEF-09/10/11 live + FastAPI Cloud)
- [`docs/beta-day5-commits-2026-12-12.md`](docs/beta-day5-commits-2026-12-12.md) — Beta Day 5 per-member deliverables, commits & sprint progress ledger
- [`docs/beta-testing/public-smoke-2026-12-11.md`](docs/beta-testing/public-smoke-2026-12-11.md) — Beta Day 4 DEF-10 fixed `main` deploy (`b848f88e`), dual-end public smoke & live 409 check (`#39`)
- [`docs/beta-day4-commits-2026-12-11.md`](docs/beta-day4-commits-2026-12-11.md) — Beta Day 4 per-member deliverables, commits & sprint progress ledger (`#33`/`#39`)
- [`docs/beta-testing/public-smoke-2026-12-10.md`](docs/beta-testing/public-smoke-2026-12-10.md) — Beta Day 3 latest `main` deploy (`ad99b340`) dual-end public smoke, warm-up & B7/B8 live checks
- [`docs/beta-day3-commits-2026-12-10.md`](docs/beta-day3-commits-2026-12-10.md) — Beta Day 3 per-member deliverables, commits & sprint progress ledger
- [`docs/beta-testing/public-smoke-2026-12-09.md`](docs/beta-testing/public-smoke-2026-12-09.md) — Beta Day 2 dual-end public smoke (GitHub Pages + FastAPI Cloud, incl. B8 live) & link verification (`#35`)
- [`docs/beta-day2-commits-2026-12-09.md`](docs/beta-day2-commits-2026-12-09.md) — Beta Day 2 per-member deliverables, commits & sprint progress ledger (`#32`/`#33`/`#35`)
- [`docs/beta-testing/regression-2026-12-09.md`](docs/beta-testing/regression-2026-12-09.md) — Beta Day 1 full regression (`pytest` 142 + `verify` 197 + 9/9 E2E) & negative cases (`#29`)
- [`docs/beta-backend-verification-2026-12-08.md`](docs/beta-backend-verification-2026-12-08.md) — Beta Sprint B5–B8 backend verification, live public API results & screenshots (`#30`–`#33`)
- [`docs/beta-testing/defect-log.md`](docs/beta-testing/defect-log.md) — Defect & documentation alignment ledger (`DEF-01`–`DEF-08`, `DOC-01`–`DOC-03`)
- [`docs/test-report-2026-11-28.md`](docs/test-report-2026-11-28.md) — Alpha regression after DEF-01/DEF-02 fixes
- [`docs/e2e/e2e-report-2026-11-28.md`](docs/e2e/e2e-report-2026-11-28.md) — UI E2E run and the defects it found
- [`docs/alpha-test-report-2026-11-24.md`](docs/alpha-test-report-2026-11-24.md) — first Alpha test round
