import json
from datetime import date

import pytest

from src import database
from src.memory import FileSystemMemory
from src.orchestrator import ConversationOrchestrator
from src.tool_registry import execute_tool


TODAY = date(2026, 12, 10)
USER_ID = "integration_test_user"


def fake_generate(messages):
    """Use prepared replies so the test doesn't need to load the real AI model."""
    user_message = messages[-1]["content"]

    replies = {
        "Set my daily walking goal to 8000 steps.": {
            "intent": "SET_GOAL",
            "parameters": {
                "activity_type": "walking",
                "target": 8000,
                "unit": "steps",
                "frequency": "daily",
            },
        },
        "I walked 6000 steps today.": {
            "intent": "LOG_ACTIVITY",
            "parameters": {
                "activity_type": "walking",
                "steps": 6000,
                "date": "today",
            },
        },
        "How much of my goal have I completed?": {
            "intent": "CHECK_PROGRESS",
            "parameters": {},
        },
        "Log my walk.": {
            "intent": "LOG_ACTIVITY",
            "parameters": {"activity_type": "walking"},
        },
        "6000 steps.": {
            "intent": "LOG_ACTIVITY",
            "parameters": {"steps": 6000},
        },
    }

    reply = replies.get(
        user_message,
        {"intent": "UNKNOWN", "parameters": {}},
    )
    return json.dumps(reply)


@pytest.fixture
def chatbot(tmp_path, monkeypatch):
    # Keep test data in temporary files, separate from your real CSV files.
    monkeypatch.setattr(database, "GOALS_FILE", str(tmp_path / "goals.csv"))
    monkeypatch.setattr(database, "ACTIVITIES_FILE", str(tmp_path / "activities.csv"))

    memory = FileSystemMemory()

    return ConversationOrchestrator(
        generate=fake_generate,
        memory=memory,
        execute_tool=execute_tool,
        today=lambda: TODAY,
    ), memory


def test_goal_activity_and_progress_work_together(chatbot):
    app, memory = chatbot

    goal_result = app.process_message(
        USER_ID, "Set my daily walking goal to 8000 steps."
    )
    activity_result = app.process_message(
        USER_ID, "I walked 6000 steps today."
    )
    progress_result = app.process_message(
        USER_ID, "How much of my goal have I completed?"
    )

    assert goal_result["status"] == "success"
    assert activity_result["status"] == "success"
    assert progress_result["status"] == "success"
    assert "75%" in progress_result["response"]
    assert memory.get_goal(USER_ID)["target"] == 8000


def test_chatbot_remembers_missing_details(chatbot):
    app, memory = chatbot

    first_result = app.process_message(USER_ID, "Log my walk.")
    follow_up_result = app.process_message(USER_ID, "6000 steps.")

    assert first_result["status"] == "needs_clarification"
    assert follow_up_result["status"] == "success"

    history = memory.get_activity_history(
        USER_ID, TODAY.isoformat(), TODAY.isoformat()
    )
    assert len(history) == 1
    assert history[0]["steps"] == 6000


def test_unsupported_request_gets_a_clear_reply(chatbot):
    app, _ = chatbot

    result = app.process_message(USER_ID, "Tell me a joke.")

    assert result["intent"] == "UNKNOWN"
    assert result["status"] == "error"
