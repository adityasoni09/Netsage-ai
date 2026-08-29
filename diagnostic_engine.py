from case_loader import CaseLoader
from rule_checker import RuleChecker
from ai_engine import LocalAIEngine


class DiagnosticEngine:

    def __init__(self):

        self.loader = CaseLoader()

        self.rule_checker = RuleChecker()

        self.ai_engine = LocalAIEngine()


    def diagnose_case(self, case_id):

        case = self.loader.get_case(
            case_id
        )

        if case is None:

            return {
                "success": False,
                "error": f"Case not found: {case_id}"
            }


        # =====================================================
        # LOCAL AI = PRIMARY TROUBLESHOOTING ENGINE
        # =====================================================

        ai_result = self.ai_engine.diagnose(
            case,
            exclude_case_id=case_id
        )

        if not ai_result.get("success"):

            return {
                "success": False,
                "error": ai_result.get(
                    "error",
                    "AI diagnosis failed"
                )
            }


        # =====================================================
        # DETERMINISTIC CHECKER = INTERNAL SUPPORT ONLY
        # =====================================================

        rule_result = self.rule_checker.check_case(
            case
        )

        rule_findings = (
            rule_result.get(
                "findings",
                []
            )
        )

        primary_rule = (
            rule_findings[0]
            if rule_findings
            else None
        )


        # =====================================================
        # HUMAN REVIEW IS ALWAYS AVAILABLE
        # =====================================================

        # We do NOT decide whether AI "agrees" or "disagrees".
        # Human reviewer decides whether AI is correct.

        if ai_result.get("confidence", 0) < 65:

            review_priority = "HIGH"

        elif ai_result.get("confidence", 0) < 80:

            review_priority = "MEDIUM"

        else:

            review_priority = "NORMAL"


        # =====================================================
        # STRUCTURED OUTPUT
        # =====================================================

        return {

            "success": True,

            "case": {

                "case_id":
                    case.get("case_id"),

                "scenario":
                    case.get("case_name"),

                "symptom":
                    case.get("symptom"),

                "topology":
                    case.get(
                        "topology_or_environment"
                    ),

                "evidence":
                    case.get("evidence"),

                "osi_layer":
                    case.get("osi_layer"),

                "concept":
                    case.get("concept_tag")
            },


            # =================================================
            # THIS IS THE MAIN NETSAGE AI ANSWER
            # =================================================

            "ai_analysis": {

                "root_cause":
                    ai_result.get(
                        "root_cause"
                    ),

                "confidence":
                    ai_result.get(
                        "confidence"
                    ),

                "evidence":
                    ai_result.get(
                        "evidence",
                        []
                    ),

                "osi_layer":
                    ai_result.get(
                        "osi_layer"
                    ),

                "concept":
                    ai_result.get(
                        "concept"
                    ),

                "next_command":
                    ai_result.get(
                        "next_command"
                    ),

                "recommended_fix":
                    ai_result.get(
                        "recommended_fix"
                    ),

                "matched_reference_case":
                    ai_result.get(
                        "matched_reference_case"
                    ),

                "similarity":
                    ai_result.get(
                        "similarity"
                    )
            },


            # =================================================
            # INTERNAL SAFETY / VALIDATION INFORMATION
            # =================================================

            "deterministic_support": {

                "rules_triggered":
                    len(rule_findings),

                "primary_check":
                    (
                        primary_rule.get(
                            "rule_id"
                        )
                        if primary_rule
                        else None
                    ),

                "finding":
                    (
                        primary_rule.get(
                            "fault"
                        )
                        if primary_rule
                        else None
                    ),

                "confidence":
                    (
                        primary_rule.get(
                            "confidence"
                        )
                        if primary_rule
                        else None
                    )
            },


            # =================================================
            # HUMAN REVIEW METADATA
            # =================================================

            "human_review": {

                "required": True,

                "review_priority":
                    review_priority,

                "allowed_actions": [
                    "ACCEPT",
                    "EDIT",
                    "REJECT"
                ],

                "message":
                    (
                        "Review the AI troubleshooting "
                        "diagnosis using the supplied CLI "
                        "evidence before making the final decision."
                    )
            }
        }


if __name__ == "__main__":

    engine = DiagnosticEngine()

    test_cases = [
        "NS-PT-04",
        "NS-PT-09",
        "NS-PT-19",
        "NS-PT-21",
        "NS-PT-30"
    ]

    print("=" * 70)
    print("NETSAGE AI TROUBLESHOOTING ENGINE")
    print("=" * 70)

    for case_id in test_cases:

        result = engine.diagnose_case(
            case_id
        )

        print("\n" + "-" * 70)

        if not result["success"]:

            print(
                result["error"]
            )

            continue


        print(
            f"Case: "
            f"{result['case']['case_id']}"
        )

        print(
            f"Scenario: "
            f"{result['case']['scenario']}"
        )


        print("\nAI TROUBLESHOOTING ANALYSIS")

        print(
            f"Root Cause : "
            f"{result['ai_analysis']['root_cause']}"
        )

        print(
            f"Confidence : "
            f"{result['ai_analysis']['confidence']}%"
        )

        print(
            f"Next Cmd   : "
            f"{result['ai_analysis']['next_command']}"
        )

        print(
            f"Fix        : "
            f"{result['ai_analysis']['recommended_fix']}"
        )


        print("\nHUMAN REVIEW")

        print(
            f"Priority   : "
            f"{result['human_review']['review_priority']}"
        )

        print(
            "Actions    : ACCEPT / EDIT / REJECT"
        )