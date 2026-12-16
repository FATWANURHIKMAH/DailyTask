import tkinter as tk
from tkinter import ttk, messagebox

from task import CATEGORIES, parse_date
from task_manager import TaskManager
from storage import JsonStorage
from ui_components import apply_theme, Dashboard, TaskForm, TaskTable


class Aplikasi:
    """Kelas utama yang menghubungkan antarmuka, logika, dan penyimpanan."""

    STATUS_FILTER = {"Semua": None, "Belum Selesai": False, "Selesai": True}

    def __init__(self, root):
        self.root = root
        self.root.title("DailyTask - Pengelola Kegiatan Harian")
        self.root.geometry("920x740")
        self.root.minsize(820, 730)
        apply_theme(self.root)

        self.storage = JsonStorage()
        self.manager = TaskManager(self.storage.load_tasks())
        self.tasks = self.manager.tasks
        self.displayed_tasks = []

        self._build_interface()
        self.show_tasks()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    # ------------------------------------------------------------------
    # Membangun tampilan
    # ------------------------------------------------------------------
    def _build_interface(self):
        body = ttk.Frame(self.root, padding=14)
        body.pack(fill="both", expand=True)

        # Header
        header = ttk.Frame(body)
        header.pack(fill="x", pady=(0, 6))
        ttk.Label(header, text="DailyTask", style="Title.TLabel").pack(side="left")
        ttk.Label(header, text="Catat dan kelola kegiatan harianmu.",
                  style="Muted.TLabel").pack(side="left", padx=12, pady=(10, 0))

        # Dashboard statistik
        self.dashboard = Dashboard(body)
        self.dashboard.pack(fill="x", pady=(0, 8))

        # Form input
        self.form = TaskForm(body, self._add_from_form,
                             self._edit_from_form, self._clear_form)
        self.form.pack(fill="x", pady=(0, 8))

        # Baris pencarian + filter
        filter_frame = ttk.Frame(body)
        filter_frame.pack(fill="x", pady=(0, 8))
        ttk.Label(filter_frame, text="Cari:").pack(side="left")
        self.search_var = tk.StringVar()
        ttk.Entry(filter_frame, textvariable=self.search_var,
                  width=24).pack(side="left", padx=(6, 14))

        ttk.Label(filter_frame, text="Status:").pack(side="left")
        self.status_filter = tk.StringVar(value="Semua")
        status_box = ttk.Combobox(filter_frame, textvariable=self.status_filter,
                                  values=list(self.STATUS_FILTER), state="readonly",
                                  width=13)
        status_box.pack(side="left", padx=(6, 14))

        ttk.Label(filter_frame, text="Kategori:").pack(side="left")
        self.category_filter = tk.StringVar(value="Semua")
        category_box = ttk.Combobox(filter_frame, textvariable=self.category_filter,
                                    values=["Semua"] + CATEGORIES, state="readonly",
                                    width=12)
        category_box.pack(side="left", padx=6)
        self.status_label = ttk.Label(filter_frame, text="", style="Muted.TLabel")
        self.status_label.pack(side="right")

        status_box.bind("<<ComboboxSelected>>", lambda e: self.show_tasks())
        category_box.bind("<<ComboboxSelected>>", lambda e: self.show_tasks())

        # Tabel kegiatan
        self.table = TaskTable(body)
        self.table.pack(fill="both", expand=True)
        self.table.tree.bind("<<TreeviewSelect>>", self._select_task)

        # Tombol aksi + keterangan warna
        action_frame = ttk.Frame(body)
        action_frame.pack(fill="x", pady=(10, 0))
        ttk.Button(action_frame, text="✔ Tandai Selesai", style="Green.TButton",
                   command=self._mark_selected_done).pack(side="left", padx=(0, 8))
        ttk.Button(action_frame, text="Hapus", style="Red.TButton",
                   command=self._delete_selected).pack(side="left")
        ttk.Label(action_frame, text="Latar merah = terlambat, kuning = mendekati deadline",
                  style="Muted.TLabel").pack(side="right")

        # Pencarian berjalan langsung saat mengetik (dipasang setelah semua widget siap)
        self.search_var.trace_add("write", lambda *args: self.show_tasks())

    # ------------------------------------------------------------------
    # Method pengelolaan kegiatan sesuai rancangan kelas Aplikasi
    # ------------------------------------------------------------------
    def add_task(self, title, category, priority, deadline):
        task = self.manager.add_task(title, category, priority, deadline)
        self.save_to_json()
        self.show_tasks()
        return task

    def show_tasks(self):
        """Menampilkan kegiatan sesuai filter + pencarian, lalu menyegarkan dashboard."""
        status = self.STATUS_FILTER[self.status_filter.get()]
        category = self.category_filter.get()
        category = None if category == "Semua" else category

        self.displayed_tasks = self.filter_tasks(status, category, self.search_var.get())
        self.table.show(self.displayed_tasks)
        self.dashboard.update_stats(self.manager.get_statistics())
        self.status_label.config(
            text=f"{len(self.displayed_tasks)} dari {len(self.tasks)} kegiatan ditampilkan"
        )
        return self.displayed_tasks

    def edit_task(self, index, title, category, priority, deadline):
        self.manager.edit_task(index, title, category, priority, deadline)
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

    def filter_tasks(self, status=None, category=None, keyword=""):
        return self.manager.filter_tasks(status, category, keyword)

    def save_to_json(self):
        self.storage.save_tasks(self.tasks)

    # ------------------------------------------------------------------
    # Event handler antarmuka
    # ------------------------------------------------------------------
    def _selected_task_and_index(self):
        position = self.table.selected_position()
        if position is None:
            messagebox.showinfo("DailyTask", "Pilih kegiatan terlebih dahulu.")
            return None, None
        task = self.displayed_tasks[position]
        return task, self.tasks.index(task)

    def _read_form(self):
        """Mengambil isi form dan mengubah deadline menjadi objek date."""
        values = self.form.get_values()
        deadline = parse_date(values["deadline"])
        return values["title"], values["category"], values["priority"], deadline

    def _add_from_form(self):
        try:
            self.add_task(*self._read_form())
            self.form.clear()
        except ValueError as error:
            messagebox.showwarning("Input belum valid", str(error))

    def _edit_from_form(self):
        task, index = self._selected_task_and_index()
        if task is None:
            return
        try:
            self.edit_task(index, *self._read_form())
            self.form.clear()
        except ValueError as error:
            messagebox.showwarning("Input belum valid", str(error))

    def _clear_form(self):
        self.table.clear_selection()
        self.form.clear()

    def _select_task(self, event=None):
        position = self.table.selected_position()
        if position is not None:
            self.form.fill(self.displayed_tasks[position])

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
            self.form.clear()

    def _on_close(self):
        self.save_to_json()
        self.root.destroy()
