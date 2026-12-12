"""
Validation helpers for fitness tools.
"""

from datetime import date


VALID_UNITS = {"steps", "minutes", "km"}


def validate_positive_number(value, field_name="value"):
    if not isinstance(value, (int, float)):
        raise ValueError(f"{field_name} must be numeric.")

    if value < 0:
        raise ValueError(f"{field_name} cannot be negative.")

    return True


def validate_steps(value):
    if not isinstance(value, int):
        raise ValueError("Steps must be a whole number.")

    if value < 0:
        raise ValueError("Steps cannot be negative.")

    return True


def validate_unit(unit):
    if unit not in VALID_UNITS:
        raise ValueError(
            f"Unit must be one of {', '.join(VALID_UNITS)}."
        )

    return True


def validate_date(date_string):

    if not isinstance(date_string, str):
        raise ValueError("Date must be a string.")

    try:
        date.fromisoformat(date_string)
    except ValueError:
        raise ValueError(
            "Date must be in YYYY-MM-DD format."
        )

    return True


def validate_activities(activities):

    if not isinstance(activities, list):
        raise ValueError(
            "Activities must be a list."
        )

    return True
