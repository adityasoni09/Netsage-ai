from flask import Blueprint, jsonify, render_template, request
import math

import pandas as pd

from case_loader import CaseLoader
from diagnostic_engine import DiagnosticEngine
from human_review import HumanReviewSystem


# ============================================================
# BLUEPRINT
# ============================================================

troubleshoot_bp = Blueprint(
    "troubleshoot",
    __name__
)


# ============================================================
# SERVICES
# ============================================================

loader = CaseLoader()
diagnostic_engine = DiagnosticEngine()
review_system = HumanReviewSystem()


# ============================================================
# JSON SAFETY
# ============================================================

def make_json_safe(value):
    """
    Recursively convert pandas/numpy NaN, infinity,
    tuples and other problematic scalar values into
    JSON-safe Python values.

    This prevents responses such as:

        "osi_layer": NaN

    which are not valid JSON for browser JSON.parse().
    """

    # --------------------------------------------------------
    # DICTIONARY
    # --------------------------------------------------------

    if isinstance(value, dict):

        return {
            str(key): make_json_safe(item)
            for key, item in value.items()
        }


    # --------------------------------------------------------
    # LIST / TUPLE / SET
    # --------------------------------------------------------

    if isinstance(
        value,
        (list, tuple, set)
    ):

        return [
            make_json_safe(item)
            for item in value
        ]


    # --------------------------------------------------------
    # NUMPY/PANDAS SCALARS
    # --------------------------------------------------------

    # numpy values often expose .item()
    if hasattr(value, "item"):

        try:

            converted = value.item()

            if converted is not value:

                return make_json_safe(
                    converted
                )

        except Exception:
            pass


    # --------------------------------------------------------
    # FLOAT NaN / INFINITY
    # --------------------------------------------------------

    if isinstance(
        value,
        float
    ):

        if not math.isfinite(value):

            return None


    # --------------------------------------------------------
    # PANDAS MISSING VALUES
    # --------------------------------------------------------

    try:

        missing = pd.isna(value)

        if isinstance(
            missing,
            bool
        ) and missing:

            return None

    except Exception:
        pass


    # --------------------------------------------------------
    # NORMAL VALUE
    # --------------------------------------------------------

    return value


# ============================================================
# MAIN TROUBLESHOOTING PAGE
# ============================================================

@troubleshoot_bp.route(
    "/troubleshoot",
    methods=["GET"]
)
def troubleshoot():

    return render_template(
        "troubleshoot.html"
    )


# ============================================================
# GET ALL CASES
# ============================================================

@troubleshoot_bp.route(
    "/api/cases",
    methods=["GET"]
)
def get_cases():

    try:

        cases = loader.all_cases()

        case_list = []

        for case in cases:

            case_list.append({

                "case_id":
                    case.get(
                        "case_id"
                    ),

                "case_name":
                    case.get(
                        "case_name"
                    ),

                "category":
                    case.get(
                        "category"
                    ),

                "symptom":
                    case.get(
                        "symptom"
                    ),

                "topology":
                    case.get(
                        "topology_or_environment"
                    ),

                "osi_layer":
                    case.get(
                        "osi_layer"
                    ),

                "concept":
                    case.get(
                        "concept_tag"
                    )
            })


        response_data = {

            "success": True,

            "count":
                len(case_list),

            "cases":
                case_list
        }


        return jsonify(
            make_json_safe(
                response_data
            )
        )


    except Exception as error:

        return jsonify({

            "success": False,

            "error":
                str(error)

        }), 500


# ============================================================
# GET ONE CASE
# ============================================================

@troubleshoot_bp.route(
    "/api/case/<case_id>",
    methods=["GET"]
)
def get_case(case_id):

    try:

        case = loader.get_case(
            case_id
        )


        if case is None:

            return jsonify({

                "success": False,

                "error":
                    f"Case not found: {case_id}"

            }), 404


        response_data = {

            "success": True,

            "case":
                case
        }


        return jsonify(
            make_json_safe(
                response_data
            )
        )


    except Exception as error:

        return jsonify({

            "success": False,

            "error":
                str(error)

        }), 500


# ============================================================
# RUN NETSAGE AI DIAGNOSIS
# ============================================================

@troubleshoot_bp.route(
    "/api/diagnose/<case_id>",
    methods=["GET"]
)
def diagnose(case_id):

    try:

        result = (
            diagnostic_engine
            .diagnose_case(
                case_id
            )
        )


        if not result.get(
            "success"
        ):

            return jsonify(
                make_json_safe(
                    result
                )
            ), 404


        # ----------------------------------------------------
        # CRITICAL FIX
        #
        # Diagnostic result contains nested dictionaries,
        # lists and values originating from pandas.
        #
        # Clean the ENTIRE structure recursively before
        # Flask serializes it.
        # ----------------------------------------------------

        safe_result = (
            make_json_safe(
                result
            )
        )


        return jsonify(
            safe_result
        )


    except Exception as error:

        return jsonify({

            "success": False,

            "error":
                str(error)

        }), 500


# ============================================================
# SAVE HUMAN REVIEW
# ============================================================

@troubleshoot_bp.route(
    "/api/review",
    methods=["POST"]
)
def save_review():

    data = request.get_json(
        silent=True
    ) or {}


    # --------------------------------------------------------
    # REQUIRED FIELDS
    # --------------------------------------------------------

    required_fields = [

        "case_id",

        "verdict",

        "final_diagnosis"
    ]


    missing_fields = [

        field

        for field
        in required_fields

        if not data.get(
            field
        )
    ]


    if missing_fields:

        return jsonify({

            "success": False,

            "error":
                (
                    "Missing required fields: "
                    +
                    ", ".join(
                        missing_fields
                    )
                )

        }), 400


    # --------------------------------------------------------
    # VERDICT
    # --------------------------------------------------------

    verdict = str(
        data.get(
            "verdict",
            ""
        )
    ).upper().strip()


    allowed_verdicts = [

        "ACCEPT",

        "EDIT",

        "REJECT"
    ]


    if verdict not in allowed_verdicts:

        return jsonify({

            "success": False,

            "error":
                (
                    "Verdict must be "
                    "ACCEPT, EDIT, or REJECT."
                )

        }), 400


    # --------------------------------------------------------
    # SAVE REVIEW
    # --------------------------------------------------------

    try:

        result = (
            review_system
            .save_review(

                case_id=
                    data[
                        "case_id"
                    ],

                verdict=
                    verdict,

                final_diagnosis=
                    data[
                        "final_diagnosis"
                    ],

                correction=
                    data.get(
                        "correction",
                        ""
                    ),

                reason=
                    data.get(
                        "reason",
                        ""
                    ),

                evidence_verified=
                    data.get(
                        "evidence_verified",
                        True
                    ),

                reviewer=
                    data.get(
                        "reviewer",
                        "Human Reviewer"
                    )
            )
        )


        return jsonify(
            make_json_safe(
                result
            )
        )


    except ValueError as error:

        return jsonify({

            "success": False,

            "error":
                str(error)

        }), 400


    except Exception as error:

        return jsonify({

            "success": False,

            "error":
                str(error)

        }), 500