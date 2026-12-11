# File: src/database.py
import os
import csv
from datetime import datetime

GOALS_FILE = "goals.csv"
ACTIVITIES_FILE = "activities.csv"

def init_db():
    if not os.path.exists(GOALS_FILE):
        with open(GOALS_FILE, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["user_id", "activity_type", "target", "unit", "frequency"])

    if not os.path.exists(ACTIVITIES_FILE):
        with open(ACTIVITIES_FILE, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["user_id", "activity_type", "date", "steps", "duration_minutes", "distance_km"])

def save_goal(user_id: str, goal_data: dict):
    init_db()
    goals = get_all_goals()
    goals[user_id] = {
        "activity_type": goal_data.get("activity_type", ""),
        "target": float(goal_data.get("target", 0)),
        "unit": goal_data.get("unit", ""),
        "frequency": goal_data.get("frequency", "")
    }
    _write_all_goals(goals)

def get_goal(user_id: str) -> dict | None:
    init_db()
    goals = get_all_goals()
    if user_id in goals:
        goal = goals[user_id]
        return {
            "user_id": user_id,
            "activity_type": goal["activity_type"],
            "target": int(goal["target"]) if goal["unit"] == "steps" else goal["target"],
            "unit": goal["unit"],
            "frequency": goal["frequency"]
        }
    return None

def get_all_goals() -> dict:
    goals = {}
    if not os.path.exists(GOALS_FILE):
        return goals
    with open(GOALS_FILE, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            goals[row["user_id"]] = {
                "activity_type": row["activity_type"],
                "target": float(row["target"]),
                "unit": row["unit"],
                "frequency": row["frequency"]
            }
    return goals

def _write_all_goals(goals: dict):
    with open(GOALS_FILE, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["user_id", "activity_type", "target", "unit", "frequency"])
        for uid, g in goals.items():
            writer.writerow([uid, g["activity_type"], g["target"], g["unit"], g["frequency"]])

def save_activity(user_id: str, activity_data: dict):
    init_db()
    with open(ACTIVITIES_FILE, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            user_id,
            activity_data.get("activity_type", ""),
            activity_data.get("date", ""),
            activity_data.get("steps", ""),
            activity_data.get("duration_minutes", ""),
            activity_data.get("distance_km", "")
        ])
