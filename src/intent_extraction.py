import json
from collections.abc import Callable

from src.intent import Intent


def extract_intent(
    message: str,
    generate: Callable[[list[dict[str, str]]], str],
    pending_intent: str | None = None,
) -> tuple[Intent, dict]:
    if not message.strip():
        return Intent.UNKNOWN, {}

    messages = [
        {
            "role": "system",
            "content": (
                'Return a JSON object with "intent" and "parameters". '
                "Use SET_GOAL for a new goal, UPDATE_GOAL for a change, "
                "LOG_ACTIVITY to record activity, CHECK_PROGRESS to check a goal, "
                "WEEKLY_SUMMARY for a weekly summary, and UNKNOWN otherwise. "
                "Extract only details the user supplied. Use these keys when relevant: "
                "activity_type, target, unit, frequency, steps, date, duration_minutes, "
                "distance_km, start_date, end_date. Use steps, minutes, or km for units. "
                "Use an empty object if there are no parameters. Return only JSON."
            ),
        },
        {"role": "user", "content": message},
    ]

    if pending_intent in (Intent.SET_GOAL, Intent.UPDATE_GOAL, Intent.LOG_ACTIVITY):
        messages[0]["content"] += (
            f" The previous turn asked for more details for {pending_intent}. "
            "If the user supplies those details, use that intent. "
            "If the user makes a new request, use the intent for the new request."
        )

    try:
        result = json.loads(generate(messages))
    except json.JSONDecodeError:
        return Intent.UNKNOWN, {}

    if not isinstance(result, dict):
        return Intent.UNKNOWN, {}

    intent = result.get("intent")
    parameters = result.get("parameters")
    if not isinstance(intent, str) or not isinstance(parameters, dict):
        return Intent.UNKNOWN, {}

    try:
        intent = Intent(intent.strip().upper())
    except ValueError:
        return Intent.UNKNOWN, {}
    if intent == Intent.UNKNOWN:
        return intent, {}

    parameters = {
        key: value
        for key, value in parameters.items()
        if value is not None and (not isinstance(value, str) or value.strip())
    }
    return intent, parameters
