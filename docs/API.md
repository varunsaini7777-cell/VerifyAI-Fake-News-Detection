# VerifyAI API

The React client uses the following Flask endpoints under `http://127.0.0.1:5000/api`. Send JSON with `Content-Type: application/json`.

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Database and optional model status |
| POST | `/predict` | Check a claim and record it in local history |
| GET | `/news/latest` | Up to 20 recent articles. Use `?refresh=1` for a manual refresh. |
| GET | `/analytics` | Verdict counts, online matches and recent scores |
| POST | `/save_report` | Save a result and its evidence |
| GET | `/reports` | List reports, newest first |
| DELETE | `/reports/<id>` | Delete one report and its details |

## Check a claim

Send a text string of 5 to 5,000 characters to `POST /api/predict`.

```json
{"text": "Is the world flat?"}
```

The response includes `prediction`, `confidence`, `reason`, `verified_source`, `verified_online` and `signals`. See the [result definitions](../README.md#reading-results). A reference URL may be included even when the check uses a local rule. An unavailable evidence source can produce an UNVERIFIABLE response with HTTP 200.

## Save a report

Send the original text and the result fields to `POST /api/save_report`. Map `prediction` to `verdict` and `verified_source` to `source`.

```json
{
  "text": "Is the world flat?",
  "verdict": "FAKE",
  "confidence": 99,
  "reason": "Earth is roughly spherical.",
  "source": "https://oceanservice.noaa.gov/facts/earth-round.html"
}
```

The server returns HTTP 201 with the new record ID. Reports store client-supplied snapshots. They are editable inputs and provide no independent proof of verification.

Invalid requests return HTTP 400. Deleting a missing report returns 404. News returns 503 when no publisher supplies articles.

## Experimental routes

The separate `/api/v2` blueprint exposes `POST /predict`, `GET /result/<task_id>`, `POST /predict/sync` and `GET /providers`. See [setup](../SETUP.md#optional-v2-experiments) for the optional clients.
