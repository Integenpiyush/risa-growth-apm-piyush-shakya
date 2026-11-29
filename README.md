# RISA Growth Command Center — Challenge A

**Candidate:** Piyush Shakya  
**Challenge:** Attendee Growth · **Chosen city:** Bengaluru (planning choice)  
**Package status:** Local, GitHub-ready repository. No GitHub repository or deployment URL has been created.

## Deliverables

- `RISA_Growth_Strategy_3slides.pdf` — exactly three slides, submission-ready.
- `RISA_Growth_Strategy_3slides.pptx` — editable source deck.
- `app/index.html` + `server.py` — responsive growth command center, campaign planning, task workflow, and embedded analyst.
- `data/Attendee Dataset.xlsx` — complete original selected-track dataset.
- `data/Sponsor Dataset.xlsx` — second original workbook, retained for completeness; not used because Challenge A is selected.
- `data/Original Assignment.pdf` — exact assignment prompt used to guide the work.
- `data/seed.json` — reproducible dashboard seed / derived campaign facts.
- `data/campaign_metrics.csv` — corrected, deduplicated campaign metrics for inspection or reuse.
- `scripts/rebuild_seed.py` — reproducible rollup from the original attendee workbook.
- `.env.example`, `requirements.txt`, `.gitignore`, `ASSUMPTIONS_AND_CALCULATIONS.md`, `TESTING_NOTES.md`, `RUBRIC_REVIEW.md`.

## Run locally

Requires Python 3.10+; the app uses only the standard library at runtime.

```bash
cd RISA_Growth_Command_Center
python3 server.py
```

Open `http://localhost:8000`. Campaign actual scenario fields, campaign planning fields, and tasks save to `data/state.json` on the server. Delete that file to restore the committed seed. To regenerate `data/seed.json` and `data/campaign_metrics.csv` from the workbook, run `python scripts/rebuild_seed.py`; the runtime does not need `openpyxl`.

### Optional real LLM

The analyst works without an API key through a transparent, dataset-grounded deterministic fallback. For a real model, copy `.env.example` into `.env`, populate either `OPENAI_API_KEY` (optionally set `OPENAI_BASE_URL` and `OPENAI_MODEL`) or `GEMINI_API_KEY` (optionally `GEMINI_MODEL`), then export those values in the shell before running the server. Keys are never placed in browser code. Responses receive the live dashboard state and must distinguish facts from assumptions. If the provider call fails, the app labels and returns the local fallback.

Example shell setup (do not commit `.env`):

```bash
set -a; source .env; set +a
python3 server.py
```

## Product workflow

1. Inspect the actuals, funnel, and campaign efficiency on Overview.
2. Edit campaign budget, registration target, or status in Campaigns; changes are persisted and recalculate target progress and budget pacing.
3. Ask the Analyst for a comparison or diagnosis. It grounds the response in current dashboard data, identifies unsupported questions, and flags observational attribution.
4. Review a recommendation and explicitly confirm its conversion to a task. Assign an owner and due date on the task board; status changes persist.

## Data sources and scope

The assignment permits simulated data, but this package deliberately uses the selected Challenge A workbook as the historical baseline. The workbook describes **fictional CampusFest 2025**, with synthetic records from 15 January through 20 April 2025. It is not RISA customer or patient data. The package keeps the original workbook intact. `seed.json` is a derived snapshot, not a replacement for source rows. Sponsor Dataset was inspected but not used because Challenge A was selected.

Tools used: Python standard library for the app, `openpyxl` for source workbook extraction, `python-pptx` for the editable deck, and LibreOffice for PDF export. No paid services are needed for local fallback mode.

See `ASSUMPTIONS_AND_CALCULATIONS.md` for formulas, row handling, and the distinction between sourced results and planning assumptions. See `TESTING_NOTES.md` for checks performed and limitations.

## Deployment notes

This local demo is not currently deployed. For a concrete Render path: (1) push the repository to your GitHub account; (2) in Render, choose **New → Web Service** and connect that repository; (3) select **Python 3**, set Build Command to `pip install -r requirements.txt`, Start Command to `python server.py`; (4) add `BIND_HOST=0.0.0.0` and leave `PORT` to the platform; (5) under Advanced, attach a persistent disk mounted at `/opt/render/project/src/runtime` and set `STATE_FILE=/opt/render/project/src/runtime/state.json`; (6) add `OPENAI_API_KEY` or `GEMINI_API_KEY` as a secret if desired; (7) deploy, wait for the service to report Live, open its assigned URL, and verify `/api/state` returns JSON. Render requires a public port bound on `0.0.0.0`; its default service filesystem is ephemeral, while persistent disks are available for paid web services and only preserve files under their mount path. See [Render Web Services](https://render.com/docs/web-services) and [Render Persistent Disks](https://render.com/docs/disks).

The code binds to loopback locally and reads `PORT` / `BIND_HOST` in hosted environments. No service has been created or verified. Use a private demo until authentication, request limits, CSRF protections, and multi-user storage are added. The included single-process JSON server is for an assignment demo; it is not production-hardened or safe to expose publicly without those controls.

## GitHub checklist

Create an empty repository under your own GitHub account (do not initialize it with a README), then connect this already initialized local repository: 

```bash
git remote add origin <your-created-repository-url>
git push -u origin main
```

Replace the placeholder only after GitHub returns the real URL. No repository, public link, or deployment is claimed in this package.
