"""
Tool registry and execution layer.

This module provides a single entry point for executing
fitness-related tools used by the chatbot.
"""

from src.fitness_tools import (
    get_daily_steps,
    calculate_goal_progress,
    calculate_remaining_goal,
    get_weekly_summary,
    compare_with_goal,
    get_activity_summary,
    generate_progress_feedback,
)

# Registry of all available tools
TOOLS = {
    "get_daily_steps": get_daily_steps,
    "calculate_goal_progress": calculate_goal_progress,
    "calculate_remaining_goal": calculate_remaining_goal,
    "get_weekly_summary": get_weekly_summary,
    "compare_with_goal": compare_with_goal,
    "get_activity_summary": get_activity_summary,
    "generate_progress_feedback": generate_progress_feedback,
}


def execute_tool(name, parameters):
    """
    Execute a registered fitness tool.

    Args:
        name (str):
            Name of the tool to execute.

        parameters (dict):
            Parameters required by the tool.

    Returns:
        dict:
        {
            "status": "success" | "error",
            "tool_name": str,
            "data": dict | None,
            "error": str | None
        }
    """

    # Check whether tool exists
    if name not in TOOLS:
        return {
            "status": "error",
            "tool_name": name,
            "data": None,
            "error": f"Unknown tool: {name}"
        }

    try:
        # Execute selected tool
        result = TOOLS[name](**parameters)

        return {
            "status": "success",
            "tool_name": name,
            "data": result,
            "error": None
        }

    except Exception as error:
        return {
            "status": "error",
            "tool_name": name,
            "data": None,
            "error": str(error)
        }