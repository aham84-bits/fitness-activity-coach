
from datetime import date, timedelta
from math import isfinite

from src.intent import Intent
from src.intent_extraction import extract_intent


ACTIVITY_FIELDS = {
    "steps": "steps",
    "minutes": "duration_minutes",
    "km": "distance_km",
}


def response(status, intent, message, tool_calls=()):
    return {
        "status": status,
        "intent": intent.value,
        "response": message,
        "tool_calls": list(tool_calls),
    }


def valid_number(value, *, minimum=0):
    return (
        type(value) in (int, float)
        and isfinite(value)
        and value >= minimum
    )


def activity_date(value, today):
    if value is None or value == "today":
        return today

    if value == "yesterday":
        return today - timedelta(days=1)

    if isinstance(value, str):
        try:
            parsed = date.fromisoformat(value)
            if value == parsed.isoformat():
                return parsed
        except ValueError:
            pass

    raise ValueError(
        "Please use a date in YYYY-MM-DD format."
    )


class ConversationOrchestrator:

    def __init__(
        self,
        generate,
        memory,
        execute_tool,
        today=date.today
    ):
        self.generate = generate
        self.memory = memory
        self.execute_tool = execute_tool
        self.today = today

    def process_message(self, user_id: str, message: str) -> dict:

        if not isinstance(user_id, str) or not user_id.strip():
            return response(
                "error",
                Intent.UNKNOWN,
                "A user ID is required."
            )

        if not isinstance(message, str) or not message.strip():
            return response(
                "error",
                Intent.UNKNOWN,
                "Please enter a message."
            )

        intent = Intent.UNKNOWN
        calls = []

        try:
            # Retrieve conversation context
            context = self.memory.get_context(user_id) or {}

            pending = context.get("pending_intent")
            pending_details = context.get("pending_details", {})

            # Extract intent and parameters
            intent, details = extract_intent(
                message,
                self.generate,
                pending,
                pending_details
            )

            # Merge previously collected details
            if intent.value == pending and details:
                details = {
                    **pending_details,
                    **details
                }

            # Handle goal creation and updates
            if intent in (
                Intent.SET_GOAL,
                Intent.UPDATE_GOAL
            ):
                return self.save_goal(
                    user_id,
                    intent,
                    details
                )

            # Handle activity logging
            if intent == Intent.LOG_ACTIVITY:
                return self.log_activity(
                    user_id,
                    details
                )

            # Handle progress checking
            if intent == Intent.CHECK_PROGRESS:
                return self.check_progress(
                    user_id,
                    calls
                )

            # Handle weekly summary
            if intent == Intent.WEEKLY_SUMMARY:
                return self.weekly_summary(
                    user_id,
                    details,
                    calls
                )

            return response(
                "error",
                intent,
                "Please ask about setting a goal, logging activity, "
                "checking progress, or getting a weekly summary."
            )

        except InputError as error:
            return response(
                "error",
                intent,
                str(error),
                calls
            )

        except Exception:
            return response(
                "error",
                intent,
                "I couldn't complete that request. Please try again.",
                calls
            )

    # Save pending conversation details
    def ask(self, user_id, intent, details, question):

        context = self.memory.get_context(user_id) or {}

        self.memory.save_context(
            user_id,
            {
                **context,
                "pending_intent": intent.value,
                "pending_details": details,
            }
        )

        return response(
            "needs_clarification",
            intent,
            question
        )

    # Clear pending conversation details
    def clear_pending(self, user_id):

        context = self.memory.get_context(user_id) or {}

        if "pending_intent" in context:

            context = dict(context)

            context.pop("pending_intent", None)
            context.pop("pending_details", None)

            self.memory.save_context(
                user_id,
                context
            )

    # Create or update fitness goal
    def save_goal(self, user_id, intent, details):

        fields = (
            "activity_type",
            "target",
            "unit",
            "frequency"
        )

        goal = {}

        if intent == Intent.UPDATE_GOAL:

            previous = self.memory.get_goal(user_id)

            if previous is None:
                return response(
                    "error",
                    intent,
                    "Set a goal before updating it."
                )

            if not any(field in details for field in fields):
                return self.ask(
                    user_id,
                    intent,
                    {},
                    "What would you like to change?"
                )

            goal.update({
                field: previous[field]
                for field in fields
            })

        goal.update({
            field: details[field]
            for field in fields
            if field in details
        })

        # Validate target
        if "target" in goal:

            if not (
                valid_number(goal["target"])
                and goal["target"] > 0
                and (
                    goal.get("unit") != "steps"
                    or type(goal["target"]) is int
                )
            ):
                raise InputError(
                    "Please enter a positive goal target. "
                    "Use a whole number for steps."
                )

        # Validate unit
        if "unit" in goal:

            if goal["unit"] not in tuple(ACTIVITY_FIELDS):
                raise InputError(
                    "Please use steps, minutes, or km."
                )

        # Validate frequency
        if "frequency" in goal:

            if goal["frequency"] not in (
                "daily",
                "weekly"
            ):
                raise InputError(
                    "Please choose a daily or weekly goal."
                )

        # Validate activity
        if "activity_type" in goal:

            if (
                not isinstance(goal["activity_type"], str)
                or not goal["activity_type"].strip()
            ):
                raise InputError(
                    "Please name the activity for your goal."
                )

        # Identify missing fields
        missing = [
            field.replace("_", " ")
            for field in fields
            if field not in goal
        ]

        if missing:

            return self.ask(
                user_id,
                intent,
                goal,
                f"Please provide the goal's {', '.join(missing)}."
            )

        # Save completed goal
        self.memory.save_goal(
            user_id,
            {
                "user_id": user_id,
                **goal
            }
        )

        self.clear_pending(user_id)

        if intent == Intent.UPDATE_GOAL:

            text = (
                f"Your {goal['frequency']} goal has been updated "
                f"to {goal['target']:g} {goal['unit']}."
            )

        else:

            text = (
                f"Your {goal['frequency']} "
                f"{goal['activity_type']} goal of "
                f"{goal['target']:g} {goal['unit']} "
                f"has been saved."
            )

        return response(
            "success",
            intent,
            text
        )

    # Log fitness activity
    def log_activity(self, user_id, details):

        intent = Intent.LOG_ACTIVITY

        metrics = {
            key: details[key]
            for key in ACTIVITY_FIELDS.values()
            if key in details
        }

        activity = details.get("activity_type")

        if activity is not None and (
            not isinstance(activity, str)
            or not activity.strip()
        ):
            raise InputError(
                "Please name the activity you did."
            )

        for key, value in metrics.items():

            if not valid_number(value) or (
                key == "steps"
                and type(value) is not int
            ):
                raise InputError(
                    "Please enter a valid activity amount. "
                    "Use a whole number for steps."
                )

        try:

            day = activity_date(
                details.get("date"),
                self.today()
            ).isoformat()

        except ValueError as error:

            raise InputError(str(error)) from error

        if not activity:

            return self.ask(
                user_id,
                intent,
                details,
                "What activity did you do?"
            )

        if not metrics:

            return self.ask(
                user_id,
                intent,
                details,
                "How many steps, minutes, or kilometers?"
            )

        self.memory.save_activity(
            user_id,
            {
                "user_id": user_id,
                "activity_type": activity,
                "date": day,
                **metrics,
            }
        )

        self.clear_pending(user_id)

        amounts = [
            f"{metrics[key]:g} {unit}"
            for unit, key in ACTIVITY_FIELDS.items()
            if key in metrics
        ]

        return response(
            "success",
            intent,
            f"Your activity of {', '.join(amounts)} "
            "has been recorded."
        )

    # Execute fitness tools
    def tool(self, calls, name, **parameters):

        calls.append(name)

        result = self.execute_tool(
            name,
            parameters
        )

        if (
            result.get("status") != "success"
            or not isinstance(result.get("data"), dict)
        ):
            raise InputError(
                "The fitness calculation failed. Please try again."
            )

        return result["data"]

    # Check fitness goal progress
    def check_progress(self, user_id, calls):

        intent = Intent.CHECK_PROGRESS

        goal = self.memory.get_goal(user_id)

        if goal is None:

            return response(
                "error",
                intent,
                "Set a goal first so I can check your progress."
            )

        today = self.today()

        start = today

        if goal["frequency"] == "weekly":

            start -= timedelta(
                days=today.weekday()
            )

        start_date = start.isoformat()
        end_date = today.isoformat()

        activities = self.memory.get_activity_history(
            user_id,
            start_date,
            end_date
        )

        activities = [
            item
            for item in activities
            if item.get("activity_type") == goal["activity_type"]
        ]

        unit = goal["unit"]

        if unit == "steps" and start == today:

            totals = self.tool(
                calls,
                "get_daily_steps",
                activities=activities,
                date=end_date
            )

        else:

            totals = self.tool(
                calls,
                "get_activity_summary",
                activities=activities,
                activity_type=goal["activity_type"],
                start_date=start_date,
                end_date=end_date,
            )

        actual = totals[
            "total_" + ACTIVITY_FIELDS[unit]
        ]

        progress = self.tool(
            calls,
            "calculate_goal_progress",
            target=goal["target"],
            actual=actual,
            unit=unit
        )

        percentage = progress["completion_percentage"]

        return response(
            "success",
            intent,
            f"You have completed {percentage:g}% "
            f"of your {goal['frequency']} goal.",
            calls
        )

    # Generate weekly fitness summary
    def weekly_summary(self, user_id, details, calls):

        intent = Intent.WEEKLY_SUMMARY

        today = self.today()

        start = today - timedelta(
            days=today.weekday()
        )

        end = start + timedelta(days=6)

        try:

            if "start_date" in details:

                start = activity_date(
                    details["start_date"],
                    today
                )

            if "end_date" in details:

                end = activity_date(
                    details["end_date"],
                    today
                )

        except ValueError as error:

            raise InputError(str(error)) from error

        if start > end:

            raise InputError(
                "The start date must come before the end date."
            )

        start_date = start.isoformat()
        end_date = end.isoformat()

        activities = self.memory.get_activity_history(
            user_id,
            start_date,
            end_date
        )

        summary = self.tool(
            calls,
            "get_weekly_summary",
            activities=activities,
            start_date=start_date,
            end_date=end_date
        )

        total = summary["total_steps"]
        average = summary["average_daily_steps"]

        return response(
            "success",
            intent,
            f"You have recorded {total:g} steps this week, "
            f"with an average of {average:g} steps per day.",
            calls
        )


class InputError(ValueError):
    pass
print("DEBUG INTENT:", intent)
print("DEBUG DETAILS:", details)
print("DEBUG PENDING:", pending)
print("DEBUG PENDING DETAILS:", pending_details)
