import csv
from pathlib import Path
from datetime import datetime

from diagnostic_engine import DiagnosticEngine


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

REVIEW_FILE = (
    BASE_DIR
    / "data"
    / "human_reviews.csv"
)


# ============================================================
# HUMAN REVIEW SYSTEM
# ============================================================

class HumanReviewSystem:

    def __init__(self):

        self.engine = DiagnosticEngine()

        REVIEW_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.headers = [
            "review_id",
            "timestamp",

            "case_id",
            "scenario",

            # Deterministic support
            "rule_root_cause",
            "rule_confidence",

            # AI diagnosis
            "ai_root_cause",
            "ai_confidence",

            # IMPORTANT:
            # This now means:
            # human accepted AI diagnosis
            "agreement",

            # Human decision
            "human_verdict",

            "human_final_diagnosis",
            "human_correction",
            "correction_reason",

            "evidence_verified",

            "reviewer"
        ]

        self._ensure_review_file()


    # ========================================================
    # CREATE CSV IF NEEDED
    # ========================================================

    def _ensure_review_file(self):

        if REVIEW_FILE.exists():

            # If existing file is empty,
            # recreate the header.
            if REVIEW_FILE.stat().st_size > 0:
                return

        with open(
            REVIEW_FILE,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow(
                self.headers
            )


    # ========================================================
    # REVIEW ID
    # ========================================================

    def _generate_review_id(self):

        stamp = datetime.now().strftime(
            "%Y%m%d%H%M%S%f"
        )

        return (
            f"REV-{stamp}"
        )


    # ========================================================
    # SAVE HUMAN REVIEW
    # ========================================================

    def save_review(
        self,
        case_id,
        verdict,
        final_diagnosis,
        correction="",
        reason="",
        evidence_verified=True,
        reviewer="Human Reviewer"
    ):

        # ----------------------------------------------------
        # VALIDATE VERDICT
        # ----------------------------------------------------

        verdict = str(
            verdict
        ).upper().strip()

        valid_verdicts = [
            "ACCEPT",
            "EDIT",
            "REJECT"
        ]

        if verdict not in valid_verdicts:

            raise ValueError(
                "Verdict must be ACCEPT, EDIT, or REJECT."
            )


        # ----------------------------------------------------
        # RUN CURRENT NETSAGE DIAGNOSIS
        # ----------------------------------------------------

        result = (
            self.engine
            .diagnose_case(
                case_id
            )
        )


        if not result.get(
            "success"
        ):

            raise ValueError(
                result.get(
                    "error",
                    "NetSage diagnosis failed."
                )
            )


        # ----------------------------------------------------
        # EXTRACT CURRENT ARCHITECTURE
        # ----------------------------------------------------

        case_data = (
            result.get(
                "case",
                {}
            )
        )


        ai_data = (
            result.get(
                "ai_analysis",
                {}
            )
        )


        support_data = (
            result.get(
                "deterministic_support",
                {}
            )
        )


        # ----------------------------------------------------
        # AI / HUMAN AGREEMENT
        # ----------------------------------------------------
        #
        # IMPORTANT:
        #
        # This does NOT mean:
        # AI agrees with Rule Engine.
        #
        # It means:
        # Human reviewer accepted AI output.
        #
        # ACCEPT = True
        # EDIT/REJECT = False
        # ----------------------------------------------------

        human_ai_agreement = (
            verdict == "ACCEPT"
        )


        # ----------------------------------------------------
        # NORMALIZE CORRECTION
        # ----------------------------------------------------

        if verdict == "ACCEPT":

            correction = ""

        elif not correction:

            correction = (
                final_diagnosis
            )


        # ----------------------------------------------------
        # DEFAULT REVIEW REASON
        # ----------------------------------------------------

        if not reason:

            if verdict == "ACCEPT":

                reason = (
                    "Human reviewer accepted the "
                    "AI troubleshooting diagnosis "
                    "after reviewing the CLI evidence."
                )

            elif verdict == "EDIT":

                reason = (
                    "Human reviewer edited the "
                    "AI troubleshooting diagnosis."
                )

            else:

                reason = (
                    "Human reviewer rejected the "
                    "AI troubleshooting diagnosis."
                )


        # ----------------------------------------------------
        # CREATE ROW
        # ----------------------------------------------------

        row = [

            self._generate_review_id(),

            datetime.now().isoformat(
                timespec="seconds"
            ),

            case_data.get(
                "case_id",
                case_id
            ),

            case_data.get(
                "scenario",
                ""
            ),

            # Deterministic supporting signal
            support_data.get(
                "finding",
                ""
            ),

            support_data.get(
                "confidence",
                ""
            ),

            # AI diagnosis
            ai_data.get(
                "root_cause",
                ""
            ),

            ai_data.get(
                "confidence",
                ""
            ),

            # Human accepted AI?
            human_ai_agreement,

            # Human verdict
            verdict,

            final_diagnosis,

            correction,

            reason,

            bool(
                evidence_verified
            ),

            reviewer
        ]


        # ----------------------------------------------------
        # WRITE REVIEW
        # ----------------------------------------------------

        with open(
            REVIEW_FILE,
            "a",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(
                file
            )

            writer.writerow(
                row
            )


        # ----------------------------------------------------
        # RETURN RESPONSE
        # ----------------------------------------------------

        return {

            "success": True,

            "review_id":
                row[0],

            "case_id":
                case_id,

            "verdict":
                verdict,

            "ai_diagnosis":
                ai_data.get(
                    "root_cause"
                ),

            "ai_confidence":
                ai_data.get(
                    "confidence"
                ),

            "human_final_diagnosis":
                final_diagnosis,

            "human_ai_agreement":
                human_ai_agreement,

            "evidence_verified":
                bool(
                    evidence_verified
                ),

            "saved_to":
                str(
                    REVIEW_FILE
                )
        }


# ============================================================
# CLI TEST
# ============================================================

if __name__ == "__main__":

    review_system = (
        HumanReviewSystem()
    )


    print(
        "=" * 70
    )

    print(
        "NETSAGE HUMAN REVIEW SYSTEM"
    )

    print(
        "=" * 70
    )


    case_id = input(
        "\nEnter Case ID: "
    ).strip()


    diagnosis = (
        review_system
        .engine
        .diagnose_case(
            case_id
        )
    )


    if not diagnosis.get(
        "success"
    ):

        print(
            "\nError:",
            diagnosis.get(
                "error"
            )
        )

        raise SystemExit


    ai = diagnosis.get(
        "ai_analysis",
        {}
    )


    support = diagnosis.get(
        "deterministic_support",
        {}
    )


    print(
        "\n"
        + "-" * 70
    )


    print(
        f"Case: "
        f"{diagnosis['case'].get('case_id')}"
    )


    print(
        f"Scenario: "
        f"{diagnosis['case'].get('scenario')}"
    )


    print(
        "\nNETSAGE AI"
    )


    print(
        f"Diagnosis : "
        f"{ai.get('root_cause')}"
    )


    print(
        f"Confidence: "
        f"{ai.get('confidence')}%"
    )


    print(
        "\nDETERMINISTIC SUPPORT"
    )


    print(
        f"Finding   : "
        f"{support.get('finding')}"
    )


    print(
        f"Confidence: "
        f"{support.get('confidence')}%"
    )


    print(
        "\n"
        + "=" * 70
    )


    print(
        "Human Decision"
    )


    print(
        "1 = ACCEPT AI"
    )

    print(
        "2 = EDIT AI"
    )

    print(
        "3 = REJECT AI"
    )


    choice = input(
        "\nSelect: "
    ).strip()


    verdict_map = {

        "1": "ACCEPT",

        "2": "EDIT",

        "3": "REJECT"
    }


    verdict = verdict_map.get(
        choice
    )


    if verdict is None:

        print(
            "Invalid selection."
        )

        raise SystemExit


    # --------------------------------------------------------
    # ACCEPT
    # --------------------------------------------------------

    if verdict == "ACCEPT":

        final_diagnosis = (
            ai.get(
                "root_cause",
                ""
            )
        )

        correction = ""

        reason = (
            "AI troubleshooting diagnosis "
            "accepted after reviewing CLI evidence."
        )


    # --------------------------------------------------------
    # EDIT
    # --------------------------------------------------------

    elif verdict == "EDIT":

        final_diagnosis = input(
            "\nEnter corrected diagnosis: "
        ).strip()

        correction = (
            final_diagnosis
        )

        reason = input(
            "Reason for editing AI diagnosis: "
        ).strip()


    # --------------------------------------------------------
    # REJECT
    # --------------------------------------------------------

    else:

        final_diagnosis = input(
            "\nEnter correct diagnosis: "
        ).strip()

        correction = (
            final_diagnosis
        )

        reason = input(
            "Reason AI diagnosis was rejected: "
        ).strip()


    evidence_response = input(
        "CLI evidence verified? (y/n): "
    ).strip().lower()


    evidence_verified = (
        evidence_response
        == "y"
    )


    reviewer = input(
        "Reviewer ID: "
    ).strip()


    if not reviewer:

        reviewer = (
            "Human Reviewer"
        )


    saved = (
        review_system
        .save_review(

            case_id=
                case_id,

            verdict=
                verdict,

            final_diagnosis=
                final_diagnosis,

            correction=
                correction,

            reason=
                reason,

            evidence_verified=
                evidence_verified,

            reviewer=
                reviewer
        )
    )


    print(
        "\n"
        + "=" * 70
    )


    print(
        "REVIEW SAVED"
    )


    print(
        "=" * 70
    )


    print(
        f"Review ID: "
        f"{saved['review_id']}"
    )


    print(
        f"AI Diagnosis: "
        f"{saved['ai_diagnosis']}"
    )


    print(
        f"Human Verdict: "
        f"{saved['verdict']}"
    )


    print(
        f"Human Diagnosis: "
        f"{saved['human_final_diagnosis']}"
    )