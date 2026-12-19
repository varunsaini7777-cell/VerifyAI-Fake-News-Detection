# Setup and training

Follow the [quick start](README.md#run-locally) for the main application. Run the backend from the project root.

## Local settings

Defaults work without a configuration file. To override them, copy `.env.example` to `.env` and edit the copy. Restart Flask after changes. The example contains no credentials.

- `DATABASE_URL` defaults to a SQLite database under `instance/`. Flask creates the tables at startup.
- `MODEL_PATH` defaults to `backend/model`. Only load pickle files you trust.
- `LOG_LEVEL` and `LOG_FILE` control local logging.

If PowerShell blocks activation, run `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` and `.\.venv\Scripts\python.exe run.py` directly. On macOS and Linux use `.venv/bin/python`.

## Optional writing-style classifier

The main verification flow works without model files. A clean checkout reports `"ml_model": "not loaded"` until the classifier and vectorizer are available. Long inputs can still receive linguistic clues.

1. Obtain labeled articles you have permission to use. Put `Fake.csv` and `True.csv` in the project root. Each file must contain a `text` column and enough rows for a stratified training and test split.
2. Activate the virtual environment and run the following commands. Training replaces any existing model files at the configured destination.

```sh
python -m pip install -r requirements-training.txt
python -X utf8 Model_training.py
```

3. Restart Flask and check `/api/health`. The training script writes `classifier.pkl`, `tfidf_vectorizer.pkl` and `model_info.json`. Dataset accuracy measures classification on the held-out articles. It cannot establish the truth of a new claim.

The separate legacy claim-type classifier can be rebuilt with `python -X utf8 backend/training/train_claim_model.py` using the small included sample. The React verification endpoint does not require this step.

## Optional v2 experiments

Install `python -m pip install -r backend/requirements-optional.txt` for the Groq, Gemini and Redis clients. Configure only the provider you intend to use. The v2 API can send submitted content to the configured provider. Its results and response fields differ from the main endpoint.

## Troubleshooting

- **JSON at port 5000** - Open the URL printed by Vite to use the interface.
- **Port 5173 occupied** - Use the next available port shown by Vite.
- **Feed unavailable** - Check outbound HTTPS access and retry. Third-party feeds can be temporarily unavailable.
- **Dashboard empty** - Submit a claim through Verify. History and reports are local to the configured database.
