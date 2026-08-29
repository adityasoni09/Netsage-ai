from flask import Blueprint, jsonify, request

from services.network_analyzer import analyze_network
from services.gemini_service import gemini_service
from utils.validators import validate_network_data


analysis_bp = Blueprint(
    "analysis",
    __name__,
    url_prefix="/api"
)


@analysis_bp.post("/analyze")
def analyze():

    data = request.get_json(silent=True)

    valid, error = validate_network_data(data)

    if not valid:
        return jsonify({
            "success": False,
            "error": error
        }), 400

    # Deterministic analysis always runs.
    analysis = analyze_network(data)

    # Gemini is an enhancement layer.
    ai_analysis = gemini_service.analyze(analysis)

    return jsonify({
        "success": True,
        "data": {
            "network_analysis": analysis,
            "ai_analysis": ai_analysis,
            "ai_available": ai_analysis is not None
        }
    })