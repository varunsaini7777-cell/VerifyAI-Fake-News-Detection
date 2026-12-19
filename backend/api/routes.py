import logging
from flask import Blueprint, request, jsonify
from backend.database import db
from backend.models import QueryRecord, ReportRecord, ReportDetail
from backend.ml.model_loader import ModelLoader
from backend.services.model_service import predict_news
from backend.services.verify_service import verify_claim
from backend.services.linguistic_analyzer import analyze_text
from backend.services.news_service import get_latest_news, web_url

logger = logging.getLogger(__name__)

api_bp = Blueprint("api", __name__, url_prefix="/api")


# ─────────────────────────────────────────────────────────
#  POST /api/predict
# ─────────────────────────────────────────────────────────
@api_bp.route("/predict", methods=["POST"])
def predict():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("text"), str):
        return jsonify(error="Enter a claim as text."), 400
    text = data["text"].strip()
    if not 5 <= len(text) <= 5000:
        return jsonify(error="Enter between 5 and 5000 characters."), 400

    response = verify_claim(text)
    # Writing style can help assess articles, but cannot establish truth.
    if len(text.split()) > 15:
        try:
            signals = analyze_text(text).get("signals", [])
            response["signals"] = list(signals)
            model = ModelLoader.load_classifier()
            vectorizer = ModelLoader.load_vectorizer()
            if model is not None and vectorizer is not None:
                label, score = predict_news(model, vectorizer, text)
                response["signals"].insert(0, f"Writing style classifier: {label} ({score:.0f}%)")
        except Exception:
            logger.exception("Optional style analysis failed")
    try:
        db.session.add(QueryRecord(
            text=text, label=response["prediction"], confidence=response["confidence"],
            verified=response["verified_online"], verified_source=response["verified_source"],
        ))
        db.session.commit()
    except Exception:
        db.session.rollback()
        logger.exception("Query history unavailable")
    return jsonify(response)


@api_bp.route("/save_report", methods=["POST"])
def save_report():
    """Save a verification result as a named report."""
    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict) or not isinstance(data.get("text"), str):
        return jsonify(error="Invalid report"), 400
    text = data["text"].strip()
    verdict = str(data.get("verdict", "")).upper()
    confidence = data.get("confidence", 0)
    if type(confidence) not in (int, float) or not 0 <= confidence <= 100:
        return jsonify(error="Invalid confidence"), 400

    reason = data.get("reason") or ""
    source = data.get("source")
    if not isinstance(reason, str) or len(reason) > 5000:
        return jsonify(error="Invalid explanation"), 400
    if source is not None and (not web_url(source) or len(source) > 4096):
        return jsonify(error="Invalid source"), 400
    if not 1 <= len(text) <= 5000 or verdict not in ("REAL", "FAKE", "UNVERIFIABLE", "REPORTED", "ANSWER"):
        return jsonify({"error": "Invalid data"}), 400

    try:
        record = ReportRecord(
            headline=text[:100] + ("..." if len(text) > 100 else ""),
            detail=ReportDetail(text=text, reason=reason, source=source),
            verdict=verdict,
            confidence=confidence,
        )
        db.session.add(record)
        db.session.commit()
        return jsonify({"message": "Report saved", "id": record.id}), 201
    except Exception as e:
        logger.error(f"Save report error: {e}")
        db.session.rollback()
        return jsonify({"error": "Failed to save report"}), 500


# ─────────────────────────────────────────────────────────
#  GET /api/reports
# ─────────────────────────────────────────────────────────
@api_bp.route("/reports", methods=["GET"])
def get_reports():
    """Return all saved reports."""
    try:
        records = ReportRecord.query.order_by(ReportRecord.created_at.desc()).all()
        return jsonify([r.to_dict() for r in records]), 200
    except Exception as e:
        logger.error(f"Reports fetch error: {e}")
        return jsonify({"error": "Failed to fetch reports"}), 500


# ─────────────────────────────────────────────────────────
#  DELETE /api/reports/<id>
# ─────────────────────────────────────────────────────────
@api_bp.route("/reports/<int:report_id>", methods=["DELETE"])
def delete_report(report_id):
    """Delete a saved report."""
    try:
        record = db.session.get(ReportRecord, report_id)
        if record is None:
            return jsonify(error="Report not found"), 404
        db.session.delete(record)
        db.session.commit()
        return jsonify({"message": "Report deleted"}), 200
    except Exception as e:
        logger.error(f"Delete report error: {e}")
        db.session.rollback()
        return jsonify({"error": "Failed to delete report"}), 500


# ─────────────────────────────────────────────────────────
#  GET /api/analytics
# ─────────────────────────────────────────────────────────
@api_bp.route("/analytics", methods=["GET"])
def analytics():
    """Return dashboard analytics data."""
    try:
        total         = QueryRecord.query.count()
        real          = QueryRecord.query.filter_by(label="REAL").count()
        fake          = QueryRecord.query.filter_by(label="FAKE").count()
        unverifiable  = QueryRecord.query.filter_by(label="UNVERIFIABLE").count()
        verified      = QueryRecord.query.filter_by(verified=True).count()
        last10        = QueryRecord.query.order_by(QueryRecord.created_at.desc()).limit(10).all()

        return jsonify({
            "total": total,
            "real": real,
            "fake": fake,
            "unverifiable": unverifiable,
            "answers": QueryRecord.query.filter_by(label="ANSWER").count(),
            "reported": QueryRecord.query.filter_by(label="REPORTED").count(),
            "verified": verified,
            "confidence": [r.confidence for r in reversed(last10)],
            "latest": [r.to_dict() for r in last10],
        }), 200

    except Exception as e:
        logger.error(f"Analytics error: {e}")
        return jsonify({"error": "Failed to get analytics"}), 500


# ─────────────────────────────────────────────────────────
#  GET /api/news/latest
# ─────────────────────────────────────────────────────────
@api_bp.route("/news/latest", methods=["GET"])
def news_latest():
    """Return latest news from free RSS feeds."""
    try:
        articles = get_latest_news(limit=20, refresh=request.args.get("refresh") == "1")
        if not articles:
            return jsonify(error="News sources are unavailable. Please retry shortly."), 503
        return jsonify(articles), 200
    except Exception as e:
        logger.error(f"News fetch error: {e}")
        return jsonify({"error": "Failed to fetch news"}), 500


# ─────────────────────────────────────────────────────────
#  GET /api/health
# ─────────────────────────────────────────────────────────
@api_bp.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    try:
        QueryRecord.query.count()
        ml_ready = ModelLoader.is_ready()
        return jsonify({
            "status": "healthy",
            "database": "connected",
            "ml_model": "loaded" if ml_ready else "not loaded",
        }), 200
    except Exception as e:
        return jsonify({"status": "unhealthy", "error": str(e)}), 503


def register_routes(app):
    app.register_blueprint(api_bp)
