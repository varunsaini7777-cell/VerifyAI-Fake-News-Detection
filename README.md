# VerifyAI

VerifyAI is a React and Flask application for checking specific factual claims and tracing news headlines to their publishers. It shows the reasoning and a source link when evidence is available.

## What you can do

- Ask questions about biographies, capitals, authors, heads of state or government, and Earth's shape.
- Search live headlines from BBC News, The Hindu, The Guardian and Times of India.
- Save a report with the original text, explanation and source. Review recent checks on the dashboard.
- Optionally train a writing-style classifier on labeled articles.

## Run locally

Use Python 3.12 and Node.js 22 or newer with npm. Run these commands from the repository root in two terminals.

**Terminal 1 - Flask API**

```sh
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# On macOS or Linux, use source .venv/bin/activate instead
python -m pip install -r requirements.txt
python run.py
```

**Terminal 2 - React app**

```sh
cd frontend
npm ci
npm run dev
```

Open the local URL printed by Vite, usually [localhost:5173](http://localhost:5173). The [API health check](http://127.0.0.1:5000/api/health) runs on port 5000. Vite proxies requests under `/api` to Flask.

No API key, dataset or trained model is required for the main interface. Live news and most reference checks require internet access. See [setup and training](SETUP.md) for optional configuration.

## Reading results

| Result | Meaning |
| --- | --- |
| REAL | The supported check agrees with the claim. |
| FAKE | The supported check contradicts the claim. |
| ANSWER | A reference supplies an answer to a supported open question. |
| REPORTED | A publisher ran the headline. The underlying event may still need corroboration. |
| UNVERIFIABLE | The app could not establish the claim, or the lookup failed. |

Try `Is the world flat?`, `What is the capital of India?` or a headline from Live News. Evidence scores are rule-based indicators. They do not measure the probability of truth. The app has limited coverage, and references can lag behind events.

## Development

```sh
python -m unittest discover -s tests -v
npm --prefix frontend run build
```

GitHub Actions runs the backend tests and frontend build on pushes and pull requests. The [API guide](docs/API.md) describes the endpoints used by the React client.

## Privacy

Use this as a local, single-user application. Queries and saved reports are stored in SQLite. The app sends search terms or names to external services including Google News, Wikipedia and Wikidata. Avoid entering sensitive information. The API has no user authentication or per-user storage.
