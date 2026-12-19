"""
API v2 — Predict Routes (Two-Phase Response)

Phase 1 (POST /api/v2/predict):
  → 100ms: returns task_id + preliminary ML verdict

Phase 2 (GET /api/v2/result/<task_id>):
  → Client polls until status = "done"
  → Returns full verdict with LLM reasoning + cited evidence

POST /api/v2/predict/sync:
  → Blocking full pipeline (for testing / short texts)
"""

import uuid
import logging
import threading
from flask import Blueprint, request, jsonify

from backend.core import pipeline
from backend.services.cache import get_cached_prediction
from backend.ml.model_loader import ModelLoader
from backend.services.model_service import predict_news
from backend.providers.provider_factory import provider_info

logger = logging.getLogger(__name__)

predict_bp = Blueprint("predict_v2", __name__, url_prefix="/api/v2")

# In-memory task store  (replace with Redis in production scale-out)
_tasks: dict = {}


# ── POST /api/v2/predict ─────────────────────────────────────────
@predict_bp.route("/predict", methods=["POST"])
def predict():
    """
    Two-phase async prediction.

    Returns task_id + immediate ML preliminary verdict.
    Full result available via GET /api/v2/result/<task_id>.
    """
    data = request.get_json(silent=True) or {}
    text = str(data.get("text", "")).strip()

    if len(text) < 10:
        return jsonify({"error": "Text too short (min 10 chars)"}), 400
    if len(text) > 5000:
        return jsonify({"error": "Text too long (max 5000 chars)"}), 400

    # Fast cache hit — return immediately with a "done" task
    cached = get_cached_prediction(text)
    if cached:
        task_id = str(uuid.uuid4())
        cached["from_cache"] = True
        _tasks[task_id] = {"status": "done", "result": cached}
        return jsonify({
            "task_id":     task_id,
            "status":      "done",
            "from_cache":  True,
            "preliminary": {
                "verdict":    cached.get("verdict"),
                "confidence": cached.get("confidence"),
                "source":     "cache",
            },
        }), 200

    # ML preliminary result (fast — ~100ms)
    ml_label, ml_conf = _run_ml_quick(text)

    task_id = str(uuid.uuid4())
    _tasks[task_id] = {"status": "running", "result": None}

    # Run full pipeline in background thread
    def run_pipeline():
        try:
            result = pipeline.run(text)
            _tasks[task_id] = {"status": "done", "result": result}
        except Exception as exc:
            logger.error(f"Background pipeline error: {exc}", exc_info=True)
            _tasks[task_id] = {
                "status": "error",
                "result": {"error": "Pipeline failed", "verdict": "UNVERIFIABLE"},
            }

    t = threading.Thread(target=run_pipeline, daemon=True)
    t.start()

    return jsonify({
        "task_id": task_id,
        "status":  "running",
        "preliminary": {
            "verdict":    ml_label,
            "confidence": round(ml_conf, 1),
            "source":     "ml_prefilter",
        },
    }), 202


# ── GET /api/v2/result/<task_id> ─────────────────────────────────
@predict_bp.route("/result/<task_id>", methods=["GET"])
def poll_result(task_id):
    """Poll for the result of an async prediction task."""
    task = _tasks.get(task_id)
    if task is None:
        return jsonify({"error": "Task not found"}), 404

    if task["status"] == "running":
        return jsonify({"task_id": task_id, "status": "running"}), 202

    if task["status"] == "error":
        return jsonify({"task_id": task_id, "status": "error", **task["result"]}), 500

    # Done
    result = task["result"]
    # Clean up task from memory after retrieval
    _tasks.pop(task_id, None)
    return jsonify({"task_id": task_id, "status": "done", **result}), 200


# ── POST /api/v2/predict/sync ────────────────────────────────────
@predict_bp.route("/predict/sync", methods=["POST"])
def predict_sync():
    """
    Blocking full pipeline — for testing and short headlines.
    Returns the complete result in a single response.
    """
    data = request.get_json(silent=True) or {}
    text = str(data.get("text", "")).strip()

    if len(text) < 10:
        return jsonify({"error": "Text too short (min 10 chars)"}), 400
    if len(text) > 5000:
        return jsonify({"error": "Text too long (max 5000 chars)"}), 400

    try:
        result = pipeline.run(text)
        return jsonify(result), 200
    except Exception as exc:
        logger.error(f"Sync pipeline error: {exc}", exc_info=True)
        return jsonify({"error": "Pipeline failed", "verdict": "UNVERIFIABLE"}), 500


# ── GET /api/v2/providers ────────────────────────────────────────
@predict_bp.route("/providers", methods=["GET"])
def providers():
    """Return info on the active LLM provider."""
    return jsonify(provider_info()), 200


def _run_ml_quick(text: str) -> tuple[str, float]:
    try:
        model = ModelLoader.load_classifier()
        vec   = ModelLoader.load_vectorizer()
        if model and vec:
            return predict_news(model, vec, text)
    except Exception:
        pass
    return "UNVERIFIABLE", 50.0
