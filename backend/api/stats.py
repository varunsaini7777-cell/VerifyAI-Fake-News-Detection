# backend/api/stats.py
from flask import Blueprint, jsonify
from backend.models import QueryRecord
from backend.database import db
from sqlalchemy import func

bp = Blueprint("stats", __name__, url_prefix="/api")

@bp.route("/stats")
def stats():
    # total counts
    total = db.session.query(func.count(QueryRecord.id)).scalar() or 0
    real = db.session.query(func.count(QueryRecord.id)).filter(QueryRecord.label == "REAL").scalar() or 0
    fake = db.session.query(func.count(QueryRecord.id)).filter(QueryRecord.label == "FAKE").scalar() or 0

    # avg confidence by label
    avg_real = db.session.query(func.avg(QueryRecord.confidence)).filter(QueryRecord.label == "REAL").scalar() or 0
    avg_fake = db.session.query(func.avg(QueryRecord.confidence)).filter(QueryRecord.label == "FAKE").scalar() or 0

    # last 30 entries timeline (simple)
    timeline_rows = db.session.query(QueryRecord.created_at, QueryRecord.label).order_by(QueryRecord.created_at.desc()).limit(30).all()
    timeline = [{"t": r[0].isoformat(), "label": r[1]} for r in reversed(timeline_rows)]

    return jsonify({
        "total": total,
        "real": real,
        "fake": fake,
        "avg_real": round(float(avg_real or 0), 2),
        "avg_fake": round(float(avg_fake or 0), 2),
        "timeline": timeline
    })
