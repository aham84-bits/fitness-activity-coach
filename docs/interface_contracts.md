# P49 – Interface Contracts

## 1. Component Responsibilities

| Member | Component | Responsibility |
|---|---|---|
| Member 1 | Conversation Orchestrator | Intent identification, decision logic and response generation |
| Member 2 | Fitness Tools | Validated fitness calculations and activity summaries |
| Member 3 | Memory | Storage and retrieval of fitness goals, activities and conversation context |
| Member 4 | User Interface | Accept user input and display responses |

## 2. Interface between Member 1 and Member 2

Member 1 invokes the fitness functions through a common tool execution interface.

```python
execute_tool(tool_name: str, parameters: dict) -> dict
```

| Function | Input Parameters | Output |
|---|---|---|
| get_daily_steps | activities, date | Total steps |
| calculate_goal_progress | target, actual, unit | Completion percentage |
| calculate_remaining_goal | target, actual, unit | Remaining activity |
| get_weekly_summary | activities, start_date, end_date | Weekly activity summary |
| compare_with_goal | target, actual, unit | Goal achievement status |
| get_activity_summary | activities, activity_type, start_date, end_date | Activity summary |
| generate_progress_feedback | target, actual, unit | Progress feedback |

### Sample Request

```json
{
    "tool_name": "calculate_goal_progress",
    "parameters": {
        "target": 8000,
        "actual": 6000,
        "unit": "steps"
    }
}
```

### Sample Response

```json
{
    "status": "success",
    "tool_name": "calculate_goal_progress",
    "data": {
        "target": 8000,
        "actual": 6000,
        "unit": "steps",
        "completion_percentage": 75.0
    },
    "error": null
}
```

### Error Response

```json
{
    "status": "error",
    "tool_name": "calculate_goal_progress",
    "data": null,
    "error": {
        "code": "INVALID_TARGET",
        "message": "Target must be greater than zero."
    }
}
```

## 3. Interface between Member 1 and Member 3

| Function | Input Parameters | Output |
|---|---|---|
| save_goal | user_id, goal | Saved goal |
| get_goal | user_id | Existing goal or None |
| save_activity | user_id, activity | Saved activity |
| get_activity_history | user_id, start_date, end_date | List of activity records |
| save_context | user_id, context | Confirmation |
| get_context | user_id | Conversation context |

### Fitness Goal Structure

```json
{
    "user_id": "U001",
    "activity_type": "walking",
    "target": 8000,
    "unit": "steps",
    "frequency": "daily"
}
```

### Activity Record Structure

```json
{
    "user_id": "U001",
    "date": "2026-12-01",
    "activity_type": "walking",
    "steps": 6000,
    "duration_minutes": 40,
    "distance_km": 4.5
}
```

## 4. Interface between Member 1 and Member 4

The user interface invokes the conversation orchestrator to process user messages.

```python
process_message(user_id: str, message: str) -> dict
```

### Sample Request

```json
{
    "user_id": "U001",
    "message": "How much of my goal have I completed?"
}
```

### Sample Response

```json
{
    "status": "success",
    "intent": "CHECK_PROGRESS",
    "response": "You have completed 75% of your daily goal.",
    "tool_calls": [
        "calculate_goal_progress"
    ]
}
```

## 5. Common Conventions

- Components communicate through Python function calls.
- Input and output data are represented using Python dictionaries and lists.
- Date format: YYYY-MM-DD.
- Supported units: steps, minutes and km.
- Fitness calculations are handled by Member 2.
- Goal, activity and context storage is handled by Member 3.
- Conversation orchestration is handled by Member 1.
- Errors are handled before displaying the response to the user.
