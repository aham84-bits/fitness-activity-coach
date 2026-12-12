"""
Fitness calculation tools.
"""

from datetime import date

from src.tool_validation import (
    validate_positive_number,
    validate_steps,
    validate_unit,
    validate_date,
    validate_activities
)


def get_daily_steps(activities, date):

    validate_activities(activities)
    validate_date(date)

    total_steps = sum(
        activity.get("steps", 0)
        for activity in activities
        if activity.get("date") == date
    )

    return {
        "date": date,
        "total_steps": total_steps
    }


def calculate_goal_progress(
    target,
    actual,
    unit
):

    validate_positive_number(target, "target")
    validate_positive_number(actual, "actual")
    validate_unit(unit)

    percentage = 0.0

    if target > 0:
        percentage = round(
            (actual / target) * 100,
            2
        )

    return {
        "target": target,
        "actual": actual,
        "unit": unit,
        "completion_percentage": percentage
    }


def calculate_remaining_goal(
    target,
    actual,
    unit
):

    validate_positive_number(target, "target")
    validate_positive_number(actual, "actual")
    validate_unit(unit)

    remaining = max(0, target - actual)

    return {
        "remaining": remaining,
        "unit": unit
    }


def compare_with_goal(
    target,
    actual,
    unit
):

    validate_positive_number(target, "target")
    validate_positive_number(actual, "actual")
    validate_unit(unit)

    achieved = actual >= target

    return {
        "goal_achieved": achieved,
        "goal_status":
            "Goal Achieved"
            if achieved
            else "Below Goal",
        "difference": abs(actual - target),
        "unit": unit
    }


def get_activity_summary(
    activities,
    activity_type,
    start_date,
    end_date
):

    validate_activities(activities)
    validate_date(start_date)
    validate_date(end_date)

    filtered = [
        activity
        for activity in activities
        if activity.get("activity_type")
        == activity_type
    ]

    return {
        "activity_type": activity_type,
        "total_sessions": len(filtered),
        "total_steps": sum(
            x.get("steps", 0)
            for x in filtered
        ),
        "total_duration_minutes": sum(
            x.get("duration_minutes", 0)
            for x in filtered
        ),
        "total_distance_km": sum(
            x.get("distance_km", 0)
            for x in filtered
        ),
    }


def get_weekly_summary(
    activities,
    start_date,
    end_date
):

    validate_activities(activities)
    validate_date(start_date)
    validate_date(end_date)

    total_steps = sum(
        x.get("steps", 0)
        for x in activities
    )

    total_duration = sum(
        x.get("duration_minutes", 0)
        for x in activities
    )

    total_distance = sum(
        x.get("distance_km", 0)
        for x in activities
    )

    active_days = len(
        set(
            x.get("date")
            for x in activities
            if "date" in x
        )
    )

    average_daily_steps = round(
        total_steps / active_days,
        2
    ) if active_days else 0

    return {
        "start_date": start_date,
        "end_date": end_date,
        "total_steps": total_steps,
        "total_duration_minutes":
            total_duration,
        "total_distance_km":
            total_distance,
        "average_daily_steps":
            average_daily_steps,
        "active_days":
            active_days
    }


def generate_progress_feedback(
    target,
    actual,
    unit
):

    progress = calculate_goal_progress(
        target,
        actual,
        unit
    )

    percentage = progress[
        "completion_percentage"
    ]

    if percentage >= 100:
        category = "excellent"
        feedback = (
            "Goal achieved. Keep up the consistency."
        )

    elif percentage >= 75:
        category = "good"
        feedback = (
            "You are close to reaching your goal."
        )

    elif percentage >= 50:
        category = "moderate"
        feedback = (
            "Good progress. Stay active."
        )

    else:
        category = "needs_improvement"
        feedback = (
            "Increase activity to reach your goal."
        )

    return {
        "completion_percentage":
            percentage,
        "feedback_category":
            category,
        "feedback":
            feedback,
    }
