import pytest

from src.fitness_tools import (
    get_daily_steps,
    calculate_goal_progress,
    calculate_remaining_goal,
    compare_with_goal,
    get_activity_summary,
    get_weekly_summary,
    generate_progress_feedback
)


@pytest.fixture
def sample_activities():
    return [
        {
            "date": "2026-12-01",
            "activity_type": "walking",
            "steps": 6000,
            "duration_minutes": 60,
            "distance_km": 4.5
        },
        {
            "date": "2026-12-02",
            "activity_type": "walking",
            "steps": 7000,
            "duration_minutes": 70,
            "distance_km": 5.5
        },
        {
            "date": "2026-12-03",
            "activity_type": "cycling",
            "steps": 0,
            "duration_minutes": 45,
            "distance_km": 12.0
        }
    ]


# --------------------------------------------------
# get_daily_steps
# --------------------------------------------------

def test_get_daily_steps(sample_activities):

    result = get_daily_steps(
        sample_activities,
        "2026-12-01"
    )

    assert result["date"] == "2026-12-01"
    assert result["total_steps"] == 6000


def test_get_daily_steps_no_activity(sample_activities):

    result = get_daily_steps(
        sample_activities,
        "2026-12-10"
    )

    assert result["total_steps"] == 0


# --------------------------------------------------
# calculate_goal_progress
# --------------------------------------------------

def test_calculate_goal_progress():

    result = calculate_goal_progress(
        target=8000,
        actual=6000,
        unit="steps"
    )

    assert result["target"] == 8000
    assert result["actual"] == 6000
    assert result["completion_percentage"] == 75.0


def test_calculate_goal_progress_full_completion():

    result = calculate_goal_progress(
        target=8000,
        actual=8000,
        unit="steps"
    )

    assert result["completion_percentage"] == 100.0


# --------------------------------------------------
# calculate_remaining_goal
# --------------------------------------------------

def test_calculate_remaining_goal():

    result = calculate_remaining_goal(
        target=8000,
        actual=6000,
        unit="steps"
    )

    assert result["remaining"] == 2000
    assert result["unit"] == "steps"


def test_calculate_remaining_goal_when_completed():

    result = calculate_remaining_goal(
        target=8000,
        actual=9000,
        unit="steps"
    )

    assert result["remaining"] == 0


# --------------------------------------------------
# compare_with_goal
# --------------------------------------------------

def test_compare_with_goal_achieved():

    result = compare_with_goal(
        target=8000,
        actual=9000,
        unit="steps"
    )

    assert result["goal_achieved"] is True
    assert result["goal_status"] == "Goal Achieved"


def test_compare_with_goal_not_achieved():

    result = compare_with_goal(
        target=8000,
        actual=6500,
        unit="steps"
    )

    assert result["goal_achieved"] is False
    assert result["goal_status"] == "Below Goal"


# --------------------------------------------------
# get_activity_summary
# --------------------------------------------------

def test_get_activity_summary_walking(sample_activities):

    result = get_activity_summary(
        activities=sample_activities,
        activity_type="walking",
        start_date="2026-12-01",
        end_date="2026-12-07"
    )

    assert result["activity_type"] == "walking"
    assert result["total_sessions"] == 2
    assert result["total_steps"] == 13000
    assert result["total_duration_minutes"] == 130


def test_get_activity_summary_cycling(sample_activities):

    result = get_activity_summary(
        activities=sample_activities,
        activity_type="cycling",
        start_date="2026-12-01",
        end_date="2026-12-07"
    )

    assert result["total_sessions"] == 1
    assert result["total_distance_km"] == 12.0


# --------------------------------------------------
# get_weekly_summary
# --------------------------------------------------

def test_get_weekly_summary(sample_activities):

    result = get_weekly_summary(
        activities=sample_activities,
        start_date="2026-12-01",
        end_date="2026-12-07"
    )

    assert result["total_steps"] == 13000
    assert result["active_days"] == 3
    assert result["average_daily_steps"] == round(
        13000 / 3,
        2
    )


# --------------------------------------------------
# generate_progress_feedback
# --------------------------------------------------

def test_feedback_excellent():

    result = generate_progress_feedback(
        target=8000,
        actual=9000,
        unit="steps"
    )

    assert result["feedback_category"] == "excellent"


def test_feedback_good():

    result = generate_progress_feedback(
        target=8000,
        actual=6500,
        unit="steps"
    )

    assert result["feedback_category"] == "good"


def test_feedback_moderate():

    result = generate_progress_feedback(
        target=8000,
        actual=4500,
        unit="steps"
    )

    assert result["feedback_category"] == "moderate"


def test_feedback_needs_improvement():

    result = generate_progress_feedback(
        target=8000,
        actual=2000,
        unit="steps"
    )

    assert result["feedback_category"] == "needs_improvement"


# --------------------------------------------------
# Validation tests
# --------------------------------------------------

def test_negative_target_raises_error():

    with pytest.raises(ValueError):

        calculate_goal_progress(
            target=-8000,
            actual=1000,
            unit="steps"
        )


def test_negative_actual_raises_error():

    with pytest.raises(ValueError):

        calculate_goal_progress(
            target=8000,
            actual=-100,
            unit="steps"
        )


def test_invalid_unit_raises_error():

    with pytest.raises(ValueError):

        calculate_goal_progress(
            target=8000,
            actual=6000,
            unit="calories"
        )


def test_invalid_date_raises_error(sample_activities):

    with pytest.raises(ValueError):

        get_daily_steps(
            sample_activities,
            "01-12-2026"
        )