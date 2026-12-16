from task import DailyTask

class TaskManager:
    #Mengelola daftar kegiatan: CRUD, filter/pencarian, dan statistik.

    def __init__(self, tasks=None):
        self.tasks = tasks if tasks is not None else []

    def add_task(self, title, category="Lainnya", priority="Sedang", deadline=None):
        title = title.strip()
        if not title:
            raise ValueError("Judul kegiatan tidak boleh kosong.")
        task = DailyTask(title, category, priority, deadline)
        self.tasks.append(task)
        return task

    def edit_task(self, index, new_title, category="Lainnya",
                  priority="Sedang", deadline=None):
        self._validate_index(index)
        self.tasks[index].update_details(new_title, category, priority, deadline)

    def delete_task(self, index):
        self._validate_index(index)
        return self.tasks.pop(index)

    def mark_task_done(self, index):
        self._validate_index(index)
        self.tasks[index].mark_done()

    def filter_tasks(self, status=None, category=None, keyword=""):
        """Filter berdasarkan status, kategori, dan kata kunci judul."""
        keyword = keyword.strip().lower()
        result = []
        for task in self.tasks:
            if status is not None and task.get_status() is not status:
                continue
            if category and task.get_category() != category:
                continue
            if keyword and keyword not in task.get_title().lower():
                continue
            result.append(task)
        return result

    def get_statistics(self):
        """Data untuk dashboard statistik."""
        total = len(self.tasks)
        done = sum(1 for t in self.tasks if t.get_status())
        statuses = [t.get_deadline_status() for t in self.tasks]
        return {
            "total": total,
            "done": done,
            "pending": total - done,
            "percent": round(done / total * 100) if total else 0,
            "overdue": statuses.count("Terlambat"),
            "soon": statuses.count("Mendekati"),
        }

    def _validate_index(self, index):
        if not isinstance(index, int) or index < 0 or index >= len(self.tasks):
            raise IndexError("Kegiatan yang dipilih tidak ditemukan.")