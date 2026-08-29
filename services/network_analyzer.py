from typing import Any


def analyze_network(data: dict[str, Any]) -> dict[str, Any]:
    """
    Perform deterministic network analysis.

    This function must work even when Gemini is unavailable.
    """

    latency = float(data.get("latency_ms", 0))
    packet_loss = float(data.get("packet_loss_percent", 0))
    bandwidth = float(data.get("bandwidth_mbps", 0))

    issues = []
    severity = "low"

    if latency > 150:
        issues.append("High network latency")

    if packet_loss > 5:
        issues.append("High packet loss")

    if bandwidth > 0 and bandwidth < 10:
        issues.append("Low available bandwidth")

    if packet_loss > 10 or latency > 300:
        severity = "high"
    elif issues:
        severity = "medium"

    return {
        "latency_ms": latency,
        "packet_loss_percent": packet_loss,
        "bandwidth_mbps": bandwidth,
        "issues": issues,
        "severity": severity,
        "anomaly_detected": len(issues) > 0
    }