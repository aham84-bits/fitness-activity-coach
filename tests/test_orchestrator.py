import json
from datetime import date, timedelta

import pytest

from src.orchestrator import ConversationOrchestrator


TODAY = date(2026, 12, 1)
USER = "U001"
SET_GOAL = "Set my daily walking goal to 8000 steps."
LOG_ACTIVITY = "I walked 6000 steps today."
CHECK_PROGRESS = "How much of my goal have I completed?"
WEEKLY_SUMMARY = "Summarize my activities for this week."
UPDATE_GOAL = "Change my daily goal to 10000 steps."


class Memory:
    def __init__(self):
        self.goals = {}
        self.activities = {}
        self.context = {}

    def get_goal(self, user_id):
        return self.goals.get(user_id)

    def save_goal(self, user_id, goal):
        self.goals[user_id] = goal
        return goal

    def save_activity(self, user_id, activity):
        self.activities.setdefault(user_id, []).append(activity)
        return activity

    def get_activity_history(self, user_id, start_date, end_date):
        return [
            activity for activity in self.activities.get(user_id, [])
            if start_date <= activity["date"] <= end_date
        ]

    def save_context(self, user_id, context):
        self.context[user_id] = context

    def get_context(self, user_id):
        return self.context.get(user_id)


def model_reply(messages):
    replies = {
        SET_GOAL: ("SET_GOAL", {"activity_type": "walking", "target": 8000, "unit": "steps", "frequency": "daily"}),
        LOG_ACTIVITY: ("LOG_ACTIVITY", {"activity_type": "walking", "steps": 6000, "date": "today"}),
        CHECK_PROGRESS: ("CHECK_PROGRESS", {}),
        WEEKLY_SUMMARY: ("WEEKLY_SUMMARY", {}),
        UPDATE_GOAL: ("UPDATE_GOAL", {"target": 10000}),
        "Log my walk.": ("LOG_ACTIVITY", {"activity_type": "walking"}),
        "6000 steps.": ("LOG_ACTIVITY", {"steps": 6000}),
        "I walked -5 steps.": ("LOG_ACTIVITY", {"activity_type": "walking", "steps": -5}),
    }
    message = messages[-1]["content"]
    if message == "6000 steps.":
        assert "previous turn asked for more details for LOG_ACTIVITY" in messages[0]["content"]
    intent, parameters = replies[message]
    return json.dumps({"intent": intent, "parameters": parameters})


def execute_tool(name, parameters):
    if name == "calculate_goal_progress":
        data = {"completion_percentage": parameters["actual"] / parameters["target"] * 100}
    else:
        assert name in ("get_daily_steps", "get_weekly_summary")
        total = sum(activity.get("steps", 0) for activity in parameters["activities"])
        data = {"total_steps": total}
        if name == "get_weekly_summary":
            start = date.fromisoformat(parameters["start_date"])
            end = date.fromisoformat(parameters["end_date"])
            data["average_daily_steps"] = total / ((end - start).days + 1)
    return {"status": "success", "tool_name": name, "data": data, "error": None}


@pytest.fixture
def setup_coach():
    memory = Memory()
    coach = ConversationOrchestrator(model_reply, memory, execute_tool, today=lambda: TODAY)
    return coach, memory


def test_set_goal(setup_coach):
    coach, memory = setup_coach
    result = coach.process_message(USER, SET_GOAL)
    assert result["intent"] == "SET_GOAL"
    assert result["response"] == "Your daily walking goal of 8000 steps has been saved."
    assert memory.get_goal(USER) == {
        "user_id": USER, "activity_type": "walking", "target": 8000, "unit": "steps", "frequency": "daily",
    }


def test_record_activity(setup_coach):
    coach, memory = setup_coach
    result = coach.process_message(USER, LOG_ACTIVITY)
    assert result["intent"] == "LOG_ACTIVITY"
    assert result["response"] == "Your activity of 6000 steps has been recorded."
    assert memory.activities[USER] == [
        {"user_id": USER, "activity_type": "walking", "date": TODAY.isoformat(), "steps": 6000},
    ]


def test_check_progress(setup_coach):
    coach, _ = setup_coach
    coach.process_message(USER, SET_GOAL)
    coach.process_message(USER, LOG_ACTIVITY)
    result = coach.process_message(USER, CHECK_PROGRESS)
    assert result == {
        "status": "success",
        "intent": "CHECK_PROGRESS",
        "response": "You have completed 75% of your daily goal.",
        "tool_calls": ["get_daily_steps", "calculate_goal_progress"],
    }


def test_weekly_summary(setup_coach):
    coach, memory = setup_coach
    monday = TODAY - timedelta(days=TODAY.weekday())
    for offset in range(7):
        memory.save_activity(USER, {"date": (monday + timedelta(days=offset)).isoformat(), "steps": 6000})
    result = coach.process_message(USER, WEEKLY_SUMMARY)
    assert result["status"] == "success"
    assert result["response"] == "You have recorded 42000 steps this week, with an average of 6000 steps per day."
    assert result["tool_calls"] == ["get_weekly_summary"]


def test_update_goal_and_check_progress(setup_coach):
    coach, memory = setup_coach
    coach.process_message(USER, SET_GOAL)
    coach.process_message(USER, LOG_ACTIVITY)
    assert "75%" in coach.process_message(USER, CHECK_PROGRESS)["response"]
    update = coach.process_message(USER, UPDATE_GOAL)
    assert update["response"] == "Your daily goal has been updated to 10000 steps."
    assert memory.get_goal(USER)["target"] == 10000
    assert coach.process_message(USER, "How much of my goal have I completed?")["response"] == (
        "You have completed 60% of your daily goal."
    )


def test_asks_for_missing_details_and_remembers_them(setup_coach):
    coach, memory = setup_coach
    assert coach.process_message(USER, "Log my walk.")["status"] == "needs_clarification"
    assert coach.process_message(USER, "6000 steps.")["status"] == "success"
    assert memory.activities[USER][0]["activity_type"] == "walking"
    assert memory.get_context(USER) == {}


def test_rejects_invalid_activity(setup_coach):
    coach, memory = setup_coach
    assert coach.process_message(USER, "I walked -5 steps.")["status"] == "error"
    assert memory.activities == {}


def test_handles_tool_failure(setup_coach):
    coach, _ = setup_coach
    coach.process_message(USER, SET_GOAL)
    coach.execute_tool = lambda *_: {"status": "error", "data": None}
    result = coach.process_message(USER, CHECK_PROGRESS)
    assert result["status"] == "error"
    assert result["tool_calls"] == ["get_daily_steps"]


def test_progress_requires_an_existing_goal(setup_coach):
    coach, _ = setup_coach
    result = coach.process_message(USER, CHECK_PROGRESS)
    assert result["status"] == "error"
    assert result["tool_calls"] == []
