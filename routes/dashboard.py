from flask import Blueprint, jsonify, render_template

from dashboard_service import dashboard_service


dashboard_bp = Blueprint(
    "dashboard",
    __name__
)


@dashboard_bp.route(
    "/dashboard",
    methods=["GET"]
)
def dashboard():

    return render_template(
        "dashboard.html"
    )


@dashboard_bp.route(
    "/api/dashboard",
    methods=["GET"]
)
def dashboard_data():

    try:

        data = (
            dashboard_service
            .get_summary()
        )

        return jsonify({
            "success": True,
            "data": data
        })

    except Exception as error:

        return jsonify({
            "success": False,
            "error": str(error)
        }), 500