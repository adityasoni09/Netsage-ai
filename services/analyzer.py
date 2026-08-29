from services.classifier import predict
from services.knowledge_base import get_case

def analyze_network(metrics):
    result = predict(metrics)
    case = get_case(result["case_id"])

    if not case:
        raise ValueError(f"Knowledge-base entry not found for case {result['case_id']}")

    return {
        "case_id": result["case_id"],
        "case_name": case["case_name"],
        "confidence": result["confidence"],
        "severity": case["severity"],
        "diagnosis": case["diagnosis"],
        "explanation": case["explanation"],
        "solution": case["solution"],
        "troubleshooting": case["troubleshooting"],
    }
