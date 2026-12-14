import tkinter as tk
from tkinter import ttk, messagebox

from task_manager import TaskManager
from storage import JsonStorage
from ui_components import create_task_form, create_task_list


class Aplikasi:
    """Kelas utama yang menghubungkan antarmuka, logika, dan penyimpanan."""

    def __init__(self, root):
        self.root = root
        self.root.title("DailyTask - Pengelola Kegiatan Harian")
        self.root.geometry("720x560")
        self.root.minsize(560, 440)

        self.storage = JsonStorage()
        self.manager = TaskManager(self.storage.load_tasks())
        self.tasks = self.manager.tasks
        self.displayed_tasks = []

        self._build_interface()
        self.show_tasks()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_interface(self):
        header = ttk.Frame(self.root, padding=(12, 12, 12, 4))
        header.pack(fill="x")
        ttk.Label(
            header, text="DailyTask",
            font=("Segoe UI", 20, "bold")
        ).pack(anchor="w")
        ttk.Label(
            header, text="Catat dan kelola kegiatan harianmu."
        ).pack(anchor="w")

        self.title_entry = create_task_form(
            self.root, self._add_from_form, self._edit_from_form
        )

        filter_frame = ttk.Frame(self.root, padding=(12, 4))
        filter_frame.pack(fill="x")
        ttk.Label(filter_frame, text="Tampilkan:").pack(side="left")
        self.filter_value = tk.StringVar(value="Semua")
        filter_box = ttk.Combobox(
            filter_frame,
            textvariable=self.filter_value,
            values=["Semua", "Belum Selesai", "Selesai"],
            state="readonly",
            width=20
        )
        filter_box.pack(side="left", padx=8)
        filter_box.bind("<<ComboboxSelected>>", lambda event: self.show_tasks())

        self.task_list = create_task_list(self.root)
        self.task_list.bind("<<ListboxSelect>>", self._select_task)

        action_frame = ttk.Frame(self.root, padding=(12, 6, 12, 12))
        action_frame.pack(fill="x")
        ttk.Button(
            action_frame, text="Tandai Selesai",
            command=self._mark_selected_done
        ).pack(side="left", padx=(0, 6))
        ttk.Button(
            action_frame, text="Hapus",
            command=self._delete_selected
        ).pack(side="left")

        self.status_label = ttk.Label(action_frame, text="")
        self.status_label.pack(side="right")

    # Method pengelolaan kegiatan sesuai rancangan kelas Aplikasi.
    def add_task(self, title):
        task = self.manager.add_task(title)
        self.save_to_json()
        self.show_tasks()
        return task

    def show_tasks(self):
        selected_filter = self.filter_value.get() if hasattr(self, "filter_value") else "Semua"
        if selected_filter == "Belum Selesai":
            self.displayed_tasks = self.filter_tasks(False)
        elif selected_filter == "Selesai":
            self.displayed_tasks = self.filter_tasks(True)
        else:
            self.displayed_tasks = self.filter_tasks(None)

        if hasattr(self, "task_list"):
            self.task_list.delete(0, tk.END)
            for task in self.displayed_tasks:
                self.task_list.insert(tk.END, task.get_info())
            self.status_label.config(
                text=f"{len(self.displayed_tasks)} kegiatan ditampilkan"
            )
        return self.displayed_tasks

    def edit_task(self, index, new_title):
        self.manager.edit_task(index, new_title)
        self.save_to_json()
        self.show_tasks()

    def delete_task(self, index):
        removed = self.manager.delete_task(index)
        self.save_to_json()
        self.show_tasks()
        return removed

    def mark_task_done(self, index):
        self.manager.mark_task_done(index)
        self.save_to_json()
        self.show_tasks()

    def filter_tasks(self, status=None):
        return self.manager.filter_tasks(status)

    def save_to_json(self):
        self.storage.save_tasks(self.tasks)

    def _selected_task_and_index(self):
        selection = self.task_list.curselection()
        if not selection:
            messagebox.showinfo("DailyTask", "Pilih kegiatan terlebih dahulu.")
            return None, None

        task = self.displayed_tasks[selection[0]]
        return task, self.tasks.index(task)

    def _add_from_form(self):
        title = self.title_entry.get().strip()
        try:
            self.add_task(title)
            self.title_entry.delete(0, tk.END)
            self.title_entry.focus_set()
        except ValueError as error:
            messagebox.showwarning("Input belum valid", str(error))

    def _edit_from_form(self):
        task, index = self._selected_task_and_index()
        if task is None:
            return
        title = self.title_entry.get().strip()
        try:
            self.edit_task(index, title)
            self.title_entry.delete(0, tk.END)
        except ValueError as error:
            messagebox.showwarning("Input belum valid", str(error))

    def _select_task(self, event=None):
        selection = self.task_list.curselection()
        if selection:
            task = self.displayed_tasks[selection[0]]
            self.title_entry.delete(0, tk.END)
            self.title_entry.insert(0, task.get_title())

    def _mark_selected_done(self):
        task, index = self._selected_task_and_index()
        if task is None:
            return
        if task.get_status():
            messagebox.showinfo("DailyTask", "Kegiatan ini sudah selesai.")
            return
        self.mark_task_done(index)

    def _delete_selected(self):
        task, index = self._selected_task_and_index()
        if task is None:
            return
        if messagebox.askyesno("Konfirmasi", f"Hapus kegiatan '{task.get_title()}'?"):
            self.delete_task(index)
            self.title_entry.delete(0, tk.END)

    def _on_close(self):
        self.save_to_json()
        self.root.destroy()
