# File: src/memory.py
from src import database

class FileSystemMemory:
    def __init__(self):
        self._contexts = {}

    def get_goal(self, user_id: str) -> dict | None:
        return database.get_goal(user_id)

    def save_goal(self, user_id: str, goal: dict):
        database.save_goal(user_id, goal)

    def save_activity(self, user_id: str, activity: dict):
        database.save_activity(user_id, activity)

    def get_activity_history(self, user_id: str, start_date: str, end_date: str) -> list[dict]:
        return database.get_activity_history(user_id, start_date, end_date)

    def save_context(self, user_id: str, context: dict):
        self._contexts[user_id] = context

    def get_context(self, user_id: str) -> dict | None:
        return self._contexts.get(user_id)
