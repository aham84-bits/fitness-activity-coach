"""
Tool registry and execution layer.
"""

from src.fitness_tools import (
    get_daily_steps,
    calculate_goal_progress,
    calculate_remaining_goal,
    get_weekly_summary,
    compare_with_goal,
    get_activity_summary,
    generate_progress_feedback
)


TOOLS = {
    "get_daily_steps":
        get_daily_steps,

    "calculate_goal_progress":
        calculate_goal_progress,

    "calculate_remaining_goal":
        calculate_remaining_goal,

    "get_weekly_summary":
        get_weekly_summary,

    "compare_with_goal":
        compare_with_goal,

    "get_activity_summary":
        get_activity_summary,

    "generate_progress_feedback":
        generate_progress_feedback,
}


def execute_tool(
    tool_name,
    parameters
):

    if tool_name not in TOOLS:

        return {
            "status": "error",
            "tool_name": tool_name,
            "data": None,
            "error": f"Unknown tool: {tool_name}"
        }

    try:

        result = TOOLS[
            tool_name
        ](**parameters)

        return {
            "status": "success",
            "tool_name": tool_name,
            "data": result,
            "error": None
        }

    except Exception as error:

        return {
            "status": "error",
            "tool_name": tool_name,
            "data": None,
            "error": str(error)
        }
