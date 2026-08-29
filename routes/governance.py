import csv
from collections import Counter
from pathlib import Path

from flask import Blueprint, jsonify, render_template


# ============================================================
# BLUEPRINT
# ============================================================

governance_bp = Blueprint(
    "governance",
    __name__
)


# ============================================================
# PATH
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

REVIEW_FILE = (
    BASE_DIR
    / "data"
    / "human_reviews.csv"
)


# ============================================================
# READ REVIEWS
# ============================================================

def load_reviews():

    if not REVIEW_FILE.exists():
        return []

    reviews = []

    with open(
        REVIEW_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            # Normalize fields
            row["human_verdict"] = str(
                row.get(
                    "human_verdict",
                    ""
                )
            ).upper().strip()

            row["evidence_verified"] = (
                str(
                    row.get(
                        "evidence_verified",
                        ""
                    )
                ).lower()
                == "true"
            )

            row["agreement"] = (
                str(
                    row.get(
                        "agreement",
                        ""
                    )
                ).lower()
                == "true"
            )

            try:
                row["ai_confidence"] = float(
                    row.get(
                        "ai_confidence",
                        0
                    )
                )
            except (ValueError, TypeError):
                row["ai_confidence"] = 0

            try:
                row["rule_confidence"] = float(
                    row.get(
                        "rule_confidence",
                        0
                    )
                )
            except (ValueError, TypeError):
                row["rule_confidence"] = 0

            reviews.append(row)

    return reviews


# ============================================================
# REVIEW HISTORY PAGE
# ============================================================

@governance_bp.route(
    "/reviews",
    methods=["GET"]
)
def reviews_page():

    return render_template(
        "reviews.html"
    )


# ============================================================
# RESPONSIBLE AI PAGE
# ============================================================

@governance_bp.route(
    "/responsible-ai",
    methods=["GET"]
)
def responsible_ai_page():

    return render_template(
        "responsible_ai.html"
    )


# ============================================================
# REVIEW HISTORY API
# ============================================================

@governance_bp.route(
    "/api/reviews",
    methods=["GET"]
)
def reviews_api():

    try:

        reviews = load_reviews()

        verdict_counter = Counter(
            item["human_verdict"]
            for item in reviews
        )

        accepted = verdict_counter.get(
            "ACCEPT",
            0
        )

        edited = verdict_counter.get(
            "EDIT",
            0
        )

        rejected = verdict_counter.get(
            "REJECT",
            0
        )

        verified = sum(
            1
            for item in reviews
            if item["evidence_verified"]
        )

        total = len(reviews)

        acceptance_rate = (
            round(
                accepted / total * 100,
                1
            )
            if total
            else 0
        )

        correction_rate = (
            round(
                (edited + rejected)
                / total
                * 100,
                1
            )
            if total
            else 0
        )

        evidence_rate = (
            round(
                verified
                / total
                * 100,
                1
            )
            if total
            else 0
        )

        return jsonify({
            "success": True,

            "summary": {
                "total": total,
                "accepted": accepted,
                "edited": edited,
                "rejected": rejected,
                "verified": verified,
                "acceptance_rate": acceptance_rate,
                "correction_rate": correction_rate,
                "evidence_rate": evidence_rate
            },

            "reviews": list(
                reversed(reviews)
            )
        })

    except Exception as error:

        return jsonify({
            "success": False,
            "error": str(error)
        }), 500


# ============================================================
# RESPONSIBLE AI API
# ============================================================

@governance_bp.route(
    "/api/responsible-ai",
    methods=["GET"]
)
def responsible_ai_api():

    try:

        reviews = load_reviews()

        correction_cases = [
            item
            for item in reviews
            if item["human_verdict"]
            in ["EDIT", "REJECT"]
        ]

        accepted_cases = [
            item
            for item in reviews
            if item["human_verdict"]
            == "ACCEPT"
        ]

        total = len(reviews)

        corrections = len(
            correction_cases
        )

        corrected_with_verified_evidence = sum(
            1
            for item in correction_cases
            if item["evidence_verified"]
        )

        correction_rate = (
            round(
                corrections
                / total
                * 100,
                1
            )
            if total
            else 0
        )

        responsible_ai_requirement_met = (
            corrections >= 5
        )

        remaining_for_requirement = max(
            0,
            5 - corrections
        )

        return jsonify({
            "success": True,

            "summary": {
                "total_reviews": total,

                "accepted_cases":
                    len(accepted_cases),

                "correction_cases":
                    corrections,

                "verified_corrections":
                    corrected_with_verified_evidence,

                "correction_rate":
                    correction_rate,

                "requirement_target":
                    5,

                "requirement_met":
                    responsible_ai_requirement_met,

                "remaining":
                    remaining_for_requirement
            },

            "correction_cases":
                list(
                    reversed(
                        correction_cases
                    )
                )
        })

    except Exception as error:

        return jsonify({
            "success": False,
            "error": str(error)
        }), 500