from collections.abc import Sequence

import httpx


def build_comparison(previous, current):
    metrics = [
        ("glucose", "Glucose"),
        ("haemoglobin", "Haemoglobin"),
        ("cholesterol", "Cholesterol"),
    ]
    items = []
    for field, label in metrics:
        prev_value = getattr(previous, field) if previous else None
        curr_value = getattr(current, field)
        if prev_value is None:
            direction = "new"
            delta = None
            summary = f"First recorded {label.lower()} check."
        else:
            delta = round(curr_value - prev_value, 2)
            if delta < 0:
                direction = "improved"
                summary = f"{label} improved from {prev_value} to {curr_value}."
            elif delta > 0:
                direction = "declined"
                summary = f"{label} increased from {prev_value} to {curr_value}."
            else:
                direction = "unchanged"
                summary = f"{label} stayed at {curr_value}."
        items.append(
            {
                "metric": label,
                "previous": prev_value,
                "current": curr_value,
                "direction": direction,
                "delta": delta,
                "summary": summary,
            }
        )

    risk_category_changed = bool(previous and previous.risk_category != current.risk_category)
    if previous:
        plain_english = " ".join(item["summary"] for item in items)
        if risk_category_changed:
            plain_english += f" Risk category changed from {previous.risk_category} to {current.risk_category}."
    else:
        plain_english = "This is the first health check for this patient."

    return {
        "risk_category_changed": risk_category_changed,
        "risk_category_previous": getattr(previous, "risk_category", None),
        "risk_category_current": current.risk_category,
        "items": items,
        "plain_english": plain_english,
    }


async def call_predict_service(base_url: str, payload: dict) -> dict:
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(f"{base_url.rstrip('/')}/predict", json=payload)
        response.raise_for_status()
        return response.json()

