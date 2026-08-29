from flask import Blueprint, jsonify, render_template
import pandas as pd

from case_loader import CaseLoader


# ============================================================
# BLUEPRINT
# ============================================================

case_library_bp = Blueprint(
    "case_library",
    __name__
)


# ============================================================
# SERVICES
# ============================================================

loader = CaseLoader()


# ============================================================
# JSON CLEANING HELPERS
# ============================================================

def clean_value(value):
    """
    Convert pandas NaN / missing values into None
    so Flask returns valid JSON.
    """

    try:
        if pd.isna(value):
            return None
    except Exception:
        pass

    return value


def clean_case(case):
    """
    Convert all values in a case dictionary
    into JSON-safe values.
    """

    cleaned = {}

    for key, value in case.items():
        cleaned[key] = clean_value(value)

    return cleaned


# ============================================================
# CASE LIBRARY PAGE
# ============================================================

@case_library_bp.route(
    "/cases",
    methods=["GET"]
)
def case_library():

    return render_template(
        "case_library.html"
    )


# ============================================================
# CASE LIBRARY API
# ============================================================

@case_library_bp.route(
    "/api/library/cases",
    methods=["GET"]
)
def library_cases():

    try:

        cases = loader.all_cases()

        result = []

        for case in cases:

            cleaned = clean_case(case)

            result.append({

                "case_id":
                    cleaned.get(
                        "case_id"
                    ),

                "case_name":
                    cleaned.get(
                        "case_name"
                    ),

                "category":
                    cleaned.get(
                        "category"
                    ),

                "symptom":
                    cleaned.get(
                        "symptom"
                    ),

                "topology":
                    cleaned.get(
                        "topology_or_environment"
                    ),

                "expected_fault":
                    cleaned.get(
                        "expected_fault"
                    ),

                "osi_layer":
                    cleaned.get(
                        "osi_layer"
                    ),

                "concept":
                    cleaned.get(
                        "concept_tag"
                    ),

                "evidence":
                    cleaned.get(
                        "evidence"
                    ),

                "next_command":
                    cleaned.get(
                        "next_command_or_test"
                    ),

                "recommended_fix":
                    cleaned.get(
                        "recommended_fix"
                    )
            })

        return jsonify({
            "success": True,
            "count": len(result),
            "cases": result
        })

    except Exception as error:

        return jsonify({
            "success": False,
            "error": str(error)
        }), 500