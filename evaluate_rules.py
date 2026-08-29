from case_loader import CaseLoader
from rule_checker import RuleChecker


loader = CaseLoader()
checker = RuleChecker()

all_cases = loader.all_cases()

pt_cases = [
    case for case in all_cases
    if str(case.get("case_id", "")).startswith("NS-PT-")
]

total = len(pt_cases)
matched_cases = 0
zero_match_cases = []

print("=" * 70)
print("NETSAGE RULE ENGINE — FULL PACKET TRACER EVALUATION")
print("=" * 70)

for case in pt_cases:

    case_id = case.get("case_id")
    scenario = case.get("case_name")
    expected_fault = case.get("expected_fault")

    result = checker.check_case(case)

    findings = result["findings"]

    print("\n" + "-" * 70)
    print(f"Case ID       : {case_id}")
    print(f"Scenario      : {scenario}")
    print(f"Expected Fault: {expected_fault}")
    print(f"Rules Triggered: {len(findings)}")

    if findings:

        matched_cases += 1

        primary = findings[0]

        print(f"Primary Rule  : {primary['rule_id']}")
        print(f"Diagnosis     : {primary['fault']}")
        print(f"Confidence    : {primary['confidence']}%")

        if len(findings) > 1:

            print("Secondary Findings:")

            for secondary in findings[1:]:

                print(
                    f"  - {secondary['rule_id']} "
                    f"({secondary['confidence']}%)"
                )

    else:

        zero_match_cases.append(
            {
                "case_id": case_id,
                "scenario": scenario,
                "expected_fault": expected_fault
            }
        )

        print("Primary Rule  : NONE")
        print("Diagnosis     : No deterministic match")


coverage = (
    matched_cases / total * 100
    if total > 0
    else 0
)

print("\n" + "=" * 70)
print("SUMMARY")
print("=" * 70)

print(f"Total Packet Tracer cases : {total}")
print(f"Cases with rule match     : {matched_cases}")
print(f"Cases with zero matches   : {len(zero_match_cases)}")
print(f"Rule coverage             : {coverage:.2f}%")

if zero_match_cases:

    print("\nCASES NEEDING RULE/EVIDENCE IMPROVEMENT")
    print("-" * 70)

    for case in zero_match_cases:

        print(
            f"{case['case_id']} | "
            f"{case['scenario']} | "
            f"{case['expected_fault']}"
        )

else:

    print("\nAll Packet Tracer cases produced at least one deterministic finding.")