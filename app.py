from flask import Flask, jsonify, redirect, url_for

from routes.health import health_bp
from routes.analysis import analysis_bp
from routes.dashboard import dashboard_bp
from routes.troubleshoot import troubleshoot_bp
from routes.case_library import case_library_bp
from routes.governance import governance_bp


# ============================================================
# APP FACTORY
# ============================================================

def create_app():

    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static"
    )


    # ========================================================
    # REGISTER BLUEPRINTS
    # ========================================================

    app.register_blueprint(
        health_bp
    )

    app.register_blueprint(
        analysis_bp
    )

    app.register_blueprint(
        dashboard_bp
    )

    app.register_blueprint(
        troubleshoot_bp
    )

    app.register_blueprint(
        case_library_bp
    )

    app.register_blueprint(
        governance_bp
    )


    # ========================================================
    # ROOT
    # ========================================================

    @app.route(
        "/",
        methods=["GET"]
    )
    def home():

        return redirect(
            url_for(
                "troubleshoot.troubleshoot"
            )
        )


    # ========================================================
    # APP INFORMATION
    # ========================================================

    @app.route(
        "/api/info",
        methods=["GET"]
    )
    def app_info():

        return jsonify({
            "success": True,

            "service":
                "NetSage AI",

            "version":
                "1.0.0",

            "architecture":
                (
                    "Local AI + deterministic "
                    "validation + human oversight"
                ),

            "pages": {
                "troubleshoot":
                    "/troubleshoot",

                "dashboard":
                    "/dashboard",

                "case_library":
                    "/cases",

                "review_history":
                    "/reviews",

                "responsible_ai":
                    "/responsible-ai"
            }
        })


    # ========================================================
    # 404
    # ========================================================

    @app.errorhandler(404)
    def not_found(error):

        return jsonify({
            "success": False,
            "error": "Endpoint not found"
        }), 404


    # ========================================================
    # 405
    # ========================================================

    @app.errorhandler(405)
    def method_not_allowed(error):

        return jsonify({
            "success": False,
            "error": "Method not allowed"
        }), 405


    # ========================================================
    # 500
    # ========================================================

    @app.errorhandler(500)
    def internal_error(error):

        return jsonify({
            "success": False,
            "error": "Internal server error"
        }), 500


    return app


# ============================================================
# APPLICATION
# ============================================================

app = create_app()


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":

    print("=" * 65)
    print("NETSAGE AI")
    print("=" * 65)

    print(
        "Troubleshoot  : "
        "http://127.0.0.1:5000/troubleshoot"
    )

    print(
        "Dashboard     : "
        "http://127.0.0.1:5000/dashboard"
    )

    print(
        "Case Library  : "
        "http://127.0.0.1:5000/cases"
    )

    print(
        "Review History: "
        "http://127.0.0.1:5000/reviews"
    )

    print(
        "Responsible AI: "
        "http://127.0.0.1:5000/responsible-ai"
    )

    print("=" * 65)

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )