from task import DailyTask


class TaskManager:
    #Mengelola daftar kegiatan dan operasi CRUD.
    def __init__(self, tasks=None):
        self.tasks = tasks if tasks is not None else []

    def add_task(self, title, category="Umum"):
        title = title.strip()
        if not title:
            raise ValueError("Judul kegiatan tidak boleh kosong.")
        task = DailyTask(title, category)
        self.tasks.append(task)
        return task

    def edit_task(self, index, new_title):
        self._validate_index(index)
        self.tasks[index].update_title(new_title)

    def delete_task(self, index):
        self._validate_index(index)
        return self.tasks.pop(index)

    def mark_task_done(self, index):
        self._validate_index(index)
        self.tasks[index].mark_done()

    def filter_tasks(self, status=None):
        if status is None:
            return list(self.tasks)
        return [task for task in self.tasks if task.get_status() is status]

    def _validate_index(self, index):
        if not isinstance(index, int) or index < 0 or index >= len(self.tasks):
            raise IndexError("Kegiatan yang dipilih tidak ditemukan.")
