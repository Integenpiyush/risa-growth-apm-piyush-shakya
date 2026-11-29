# Testing notes

## Completed checks

- Opened and inspected all 4 pages of the original assignment PDF. The strategy deck contains exactly three slides and includes the candidate name on slide 1.
- Read the original attendee workbook structure and recomputed daily marketing totals, registration counts, unique verified admissions, and campaign rollups from source rows.
- Checked that campaign-attributed unique admissions (1,945) plus unattributed unique admissions (145) reconcile to the all-source total (2,090).
- Exported the editable PowerPoint deck to PDF. The PDF was rendered to page images and visually inspected page by page; intermediate render images are not included in the submission package.
- Ran Python syntax compilation and launched the app locally. Exercised `/api/state` and `/api/chat` over HTTP; verified the analyst response over HTTP and that a changed campaign budget plus a task survived a save/reload.
- Verified the fallback analyst's campaign cost ranking, funnel diagnosis, recommendation, and unsupported-question response.
- Verified state updates for campaign planning and task records persist through the JSON state endpoint; the browser UI exposes task completion and deletion.

## How to repeat the app smoke checks

```bash
python3 -m py_compile server.py
python3 server.py
```

In another terminal:

```bash
curl -s http://localhost:8000/api/state
curl -s -X POST http://localhost:8000/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"question":"Which campaign gets the best cost per verified attendee?"}'
```

## Not verified / limitations

- No external LLM key was configured in the environment, so live OpenAI/Gemini provider responses were not exercised; only the explicit deterministic fallback was tested.
- No live deployment or public GitHub repository was created. No deployment URL is claimed.
- The app is a single-process, single-user prototype using JSON persistence. Scenario edits do not rewrite either source workbook; delete `data/state.json` to restore the committed seed. It has no authentication, concurrent-write protection, database, rate limiting, or CSRF protection. Do not publish it openly as-is.
- Responsive CSS includes desktop and narrow-screen breakpoints; no full cross-browser, screen-reader, or accessibility audit was performed.
- Growth effects are not forecast from causal uplift because the provided data has no randomized experiment or holdout.
