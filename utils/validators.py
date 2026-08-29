from typing import Any


def validate_network_data(data: Any) -> tuple[bool, str | None]:

    if not isinstance(data, dict):
        return False, "Request body must be a JSON object."

    numeric_fields = [
        "latency_ms",
        "packet_loss_percent",
        "bandwidth_mbps"
    ]

    for field in numeric_fields:

        if field not in data:
            return False, f"Missing field: {field}"

        try:
            value = float(data[field])
        except (TypeError, ValueError):
            return False, f"{field} must be numeric."

        if value < 0:
            return False, f"{field} cannot be negative."

    if float(data["packet_loss_percent"]) > 100:
        return False, "packet_loss_percent cannot exceed 100."

    return True, None