import json
from pathlib import Path
from task import DailyTask


class JsonStorage:
    def __init__(self, file_path=None):
        root = Path(__file__).resolve().parent
        self.file_path = Path(file_path) if file_path else root / "data" / "tasks.json"

    def load_tasks(self):
        if not self.file_path.exists():
            return []

        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except (json.JSONDecodeError, OSError):
            return []

        if not isinstance(data, list):
            return []

        tasks = []
        for item in data:
            if isinstance(item, dict):
                tasks.append(DailyTask.from_dict(item))
        return tasks

    def save_tasks(self, tasks):
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        data = [task.to_dict() for task in tasks]
        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)
