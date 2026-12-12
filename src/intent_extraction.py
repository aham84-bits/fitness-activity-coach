
import json
import re
from collections.abc import Callable

from src.intent import Intent


GOAL_FIELDS = ("activity_type", "target", "unit", "frequency")

UNIT_ALIASES = {
    "step": "steps",
    "steps": "steps",
    "minute": "minutes",
    "minutes": "minutes",
    "min": "minutes",
    "km": "km",
    "kilometer": "km",
    "kilometers": "km",
    "kilometre": "km",
    "kilometres": "km",
}

FREQUENCY_ALIASES = {
    "daily": "daily",
    "day": "daily",
    "every day": "daily",
    "weekly": "weekly",
    "week": "weekly",
    "every week": "weekly",
}


def extract_followup(message: str, pending_intent: str, pending_details: dict):
    """Extract short answers for an existing clarification workflow."""

    try:
        intent = Intent(pending_intent)
    except ValueError:
        return None

    text = message.strip().lower()

    if intent in (Intent.SET_GOAL, Intent.UPDATE_GOAL):
        details = {}

        # Identify a numeric target.
        if "target" not in pending_details:
            number = re.search(r"\b\d+(?:\.\d+)?\b", text)
            if number:
                value = float(number.group())
                details["target"] = (
                    int(value) if value.is_integer() else value
                )

        # Identify the goal unit.
        if "unit" not in pending_details:
            for alias, unit in UNIT_ALIASES.items():
                if re.search(rf"\b{re.escape(alias)}\b", text):
                    details["unit"] = unit
                    break

        # Identify frequency.
        if "frequency" not in pending_details:
            for alias, frequency in FREQUENCY_ALIASES.items():
                if text == alias or re.search(
                    rf"\b{re.escape(alias)}\b", text
                ):
                    details["frequency"] = frequency
                    break

        # Identify activity type when it is still missing.
        if "activity_type" not in pending_details and "activity_type" not in details:
            activities = (
                "walking", "running", "cycling", "swimming",
                "exercise", "yoga", "workout"
            )
            for activity in activities:
                if re.search(rf"\b{activity}\b", text):
                    details["activity_type"] = activity
                    break

        if details:
            return intent, details

    if intent == Intent.LOG_ACTIVITY:
        details = {}

        if "activity_type" not in pending_details:
            activities = (
                "walking", "running", "cycling", "swimming",
                "exercise", "yoga", "workout"
            )
            for activity in activities:
                if re.search(rf"\b{activity}\b", text):
                    details["activity_type"] = activity
                    break

        number = re.search(r"\b\d+\b", text)
        if number:
            value = int(number.group())
            if "steps" in text:
                details["steps"] = value
            elif "minutes" in text or "min" in text:
                details["duration_minutes"] = value
            elif "km" in text:
                details["distance_km"] = value

        if details:
            return intent, details

    return None


def extract_intent(
    message: str,
    generate: Callable[[list[dict[str, str]]], str],
    pending_intent: str | None = None,
    pending_details: dict | None = None,
) -> tuple[Intent, dict]:

    if not message.strip():
        return Intent.UNKNOWN, {}

    pending_details = pending_details or {}

    # Handle short answers without depending on AI interpretation.
    if pending_intent:
        followup = extract_followup(
            message, pending_intent, pending_details
        )
        if followup:
            return followup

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
                "distance_km, start_date, end_date. "
                "Use steps, minutes, or km for units. "
                "Use daily or weekly for frequency. "
                "Return only valid JSON."
            ),
        },
        {"role": "user", "content": message},
    ]

    try:
        result = json.loads(generate(messages))
    except (json.JSONDecodeError, TypeError, ValueError):
        return Intent.UNKNOWN, {}

    if not isinstance(result, dict):
        return Intent.UNKNOWN, {}

    intent_value = result.get("intent")
    parameters = result.get("parameters")

    if not isinstance(intent_value, str) or not isinstance(parameters, dict):
        return Intent.UNKNOWN, {}

    try:
        intent = Intent(intent_value.strip().upper())
    except ValueError:
        return Intent.UNKNOWN, {}

    if intent == Intent.UNKNOWN:
        return intent, {}

    parameters = {
        key: value
        for key, value in parameters.items()
        if value is not None and (
            not isinstance(value, str) or value.strip()
        )
    }

    return intent, parameters
