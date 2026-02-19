"""Analytics routes — summaries and AI insights."""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.schemas.analytics import AnalyticsQuerySchema
from app.services.analytics_service import AnalyticsService

analytics_bp = Blueprint("analytics", __name__)

query_schema = AnalyticsQuerySchema()


@analytics_bp.route("/summary", methods=["GET"])
@jwt_required()
def summary():
    """Return spending summary with category and date breakdowns."""
    user_id = int(get_jwt_identity())
    params = query_schema.load(request.args)
    result = AnalyticsService.get_summary(
        user_id=user_id,
        start_date=params.get("start_date"),
        end_date=params.get("end_date"),
    )
    return jsonify(result), 200


@analytics_bp.route("/insights", methods=["GET"])
@jwt_required()
def insights():
    """Return AI-generated spending insights."""
    user_id = int(get_jwt_identity())
    result = AnalyticsService.get_insights(user_id)
    return jsonify(result), 200
