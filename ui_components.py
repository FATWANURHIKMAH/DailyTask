import tkinter as tk
from tkinter import ttk

from task import CATEGORIES, PRIORITIES

# ---------- Palet warna tema cerah (pastel) ----------
BG = "#fdf2f8"        # latar utama: pink lembut
CARD = "#ffffff"      # latar kartu / panel
INPUT = "#f3e8ff"     # kolom input: lavender muda
BORDER = "#e9d5ff"
TEXT = "#3b2a5a"
MUTED = "#8b7aa8"
ACCENT = "#8b5cf6"    # ungu cerah
PINK = "#ec4899"
GREEN = "#10b981"
YELLOW = "#d97706"
RED = "#e11d48"
BLUE = "#3b82f6"
ROW_LATE = "#ffe4e6"  # latar baris terlambat
ROW_SOON = "#fef3c7"  # latar baris mendekati deadline

FONT = "Segoe UI"


def apply_theme(root):
    """Mengatur tema warna seluruh aplikasi (ttk style 'clam' + warna kustom)."""
    style = ttk.Style(root)
    style.theme_use("clam")
    root.configure(bg=BG)

    style.configure(".", background=BG, foreground=TEXT,
                    fieldbackground=INPUT, font=(FONT, 10))
    style.configure("TFrame", background=BG)
    style.configure("Card.TFrame", background=CARD)
    style.configure("TLabel", background=BG, foreground=TEXT)
    style.configure("Card.TLabel", background=CARD, foreground=TEXT)
    style.configure("Muted.TLabel", foreground=MUTED)
    style.configure("Title.TLabel", font=(FONT, 24, "bold"), foreground=PINK)
    style.configure("Heading.TLabel", background=CARD, font=(FONT, 11, "bold"))

    # Input
    style.configure("TEntry", fieldbackground=INPUT, foreground=TEXT,
                    insertcolor=TEXT, bordercolor=BORDER, lightcolor=BORDER,
                    darkcolor=BORDER, padding=6)
    style.configure("TCombobox", fieldbackground=INPUT, background=INPUT,
                    foreground=TEXT, arrowcolor=TEXT, bordercolor=BORDER,
                    lightcolor=BORDER, darkcolor=BORDER, padding=5)
    style.map("TCombobox",
              fieldbackground=[("readonly", INPUT)],
              foreground=[("readonly", TEXT)],
              selectbackground=[("readonly", INPUT)],
              selectforeground=[("readonly", TEXT)])
    root.option_add("*TCombobox*Listbox.background", INPUT)
    root.option_add("*TCombobox*Listbox.foreground", TEXT)
    root.option_add("*TCombobox*Listbox.selectBackground", ACCENT)

    # Tombol
    for name, color, hover in [("TButton", ACCENT, "#7c3aed"),
                               ("Green.TButton", GREEN, "#059669"),
                               ("Red.TButton", "#f43f5e", RED),
                               ("Ghost.TButton", INPUT, BORDER)]:
        style.configure(name, background=color, foreground="white",
                        borderwidth=0, padding=(14, 7), font=(FONT, 10, "bold"))
        style.map(name, background=[("active", hover)])

    style.configure("Ghost.TButton", foreground=ACCENT)

    # Tabel
    style.configure("Treeview", background=CARD, fieldbackground=CARD,
                    foreground=TEXT, rowheight=30, borderwidth=0,
                    bordercolor=CARD, lightcolor=CARD, darkcolor=CARD)
    style.configure("Treeview.Heading", background=INPUT, foreground=MUTED,
                    relief="flat", font=(FONT, 10, "bold"), padding=6)
    # Peta ini juga memperbaiki bug warna tag Treeview pada Tk 8.6.9
    style.map("Treeview",
              background=[("selected", ACCENT)],
              foreground=[("selected", "white")])
    style.map("Treeview.Heading", background=[("active", BORDER)])

    # Progress bar & scrollbar
    style.configure("Horizontal.TProgressbar", troughcolor=INPUT,
                    background=PINK, borderwidth=0, thickness=12,
                    bordercolor=BG, lightcolor=PINK, darkcolor=PINK)
    style.configure("Vertical.TScrollbar", background=INPUT, troughcolor=CARD,
                    arrowcolor=MUTED, borderwidth=0, bordercolor=CARD,
                    lightcolor=INPUT, darkcolor=INPUT)


class Dashboard(ttk.Frame):
    """Dashboard statistik: total, selesai, belum selesai, persentase."""

    def __init__(self, parent):
        super().__init__(parent)
        cards = ttk.Frame(self)
        cards.pack(fill="x")
        self._values = {}
        for i, (key, title, color) in enumerate([
            ("total", "Total Tugas", BLUE),
            ("done", "Selesai", GREEN),
            ("pending", "Belum Selesai", YELLOW),
            ("percent", "Penyelesaian", ACCENT),
        ]):
            cards.columnconfigure(i, weight=1, uniform="stat")
            self._values[key] = self._make_card(cards, i, title, color)

        self.progress = ttk.Progressbar(self, maximum=100)
        self.progress.pack(fill="x", pady=(10, 4))
        self.alert_label = ttk.Label(self, text="", style="Muted.TLabel")
        self.alert_label.pack(anchor="w")

    def _make_card(self, parent, column, title, color):
        card = tk.Frame(parent, bg=CARD)
        card.grid(row=0, column=column, sticky="ew",
                  padx=(0 if column == 0 else 8, 0))
        tk.Frame(card, bg=color, height=3).pack(fill="x")   # garis aksen atas
        tk.Label(card, text=title, bg=CARD, fg=MUTED,
                 font=(FONT, 9)).pack(anchor="w", padx=12, pady=(6, 0))
        value = tk.Label(card, text="0", bg=CARD, fg=color,
                         font=(FONT, 20, "bold"))
        value.pack(anchor="w", padx=12, pady=(0, 6))
        return value

    def update_stats(self, stats):
        self._values["total"].config(text=stats["total"])
        self._values["done"].config(text=stats["done"])
        self._values["pending"].config(text=stats["pending"])
        self._values["percent"].config(text=f"{stats['percent']}%")
        self.progress["value"] = stats["percent"]
        self.alert_label.config(
            text=f"⚠ Terlambat: {stats['overdue']}    ⏰ Mendekati deadline: {stats['soon']}",
            foreground=RED if stats["overdue"] else MUTED,
        )


class TaskForm(ttk.Frame):
    """Form input kegiatan: nama, kategori, prioritas, deadline."""

    def __init__(self, parent, add_command, edit_command, clear_command):
        super().__init__(parent, style="Card.TFrame", padding=12)
        ttk.Label(self, text="Tambah / Edit Kegiatan",
                  style="Heading.TLabel").grid(row=0, column=0, columnspan=3,
                                               sticky="w", pady=(0, 4))

        ttk.Label(self, text="Nama kegiatan", style="Card.TLabel").grid(row=1, column=0, sticky="w")
        self.title_entry = ttk.Entry(self)
        self.title_entry.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(2, 6))

        ttk.Label(self, text="Kategori", style="Card.TLabel").grid(row=3, column=0, sticky="w")
        ttk.Label(self, text="Prioritas", style="Card.TLabel").grid(row=3, column=1, sticky="w", padx=(8, 0))
        ttk.Label(self, text="Deadline (YYYY-MM-DD)", style="Card.TLabel").grid(row=3, column=2, sticky="w", padx=(8, 0))

        self.category_box = ttk.Combobox(self, values=CATEGORIES, state="readonly")
        self.category_box.grid(row=4, column=0, sticky="ew", pady=(2, 0))
        self.priority_box = ttk.Combobox(self, values=PRIORITIES, state="readonly")
        self.priority_box.grid(row=4, column=1, sticky="ew", padx=(8, 0), pady=(2, 0))
        self.deadline_entry = ttk.Entry(self)
        self.deadline_entry.grid(row=4, column=2, sticky="ew", padx=(8, 0), pady=(2, 0))

        buttons = ttk.Frame(self, style="Card.TFrame")
        buttons.grid(row=5, column=0, columnspan=3, sticky="w", pady=(10, 0))
        ttk.Button(buttons, text="+ Tambah", command=add_command).pack(side="left")
        ttk.Button(buttons, text="Simpan Perubahan", style="Green.TButton",
                   command=edit_command).pack(side="left", padx=8)
        ttk.Button(buttons, text="Bersihkan", style="Ghost.TButton",
                   command=clear_command).pack(side="left")

        for col in range(3):
            self.columnconfigure(col, weight=1, uniform="form")
        self.clear()

    def get_values(self):
        return {
            "title": self.title_entry.get().strip(),
            "category": self.category_box.get(),
            "priority": self.priority_box.get(),
            "deadline": self.deadline_entry.get().strip(),
        }

    def fill(self, task):
        """Mengisi form dari objek kegiatan yang dipilih."""
        self.clear()
        self.title_entry.insert(0, task.get_title())
        self.category_box.set(task.get_category())
        self.priority_box.set(task.get_priority())
        if task.get_deadline():
            self.deadline_entry.insert(0, task.get_deadline().isoformat())

    def clear(self):
        self.title_entry.delete(0, tk.END)
        self.deadline_entry.delete(0, tk.END)
        self.category_box.set(CATEGORIES[0])
        self.priority_box.set("Sedang")
        self.title_entry.focus_set()


class TaskTable(ttk.Frame):
    """Tabel daftar kegiatan dengan penanda prioritas dan status deadline."""

    PRIORITY_MARK = {"Tinggi": "▲ Tinggi", "Sedang": "● Sedang", "Rendah": "▼ Rendah"}

    def __init__(self, parent):
        super().__init__(parent, style="Card.TFrame", padding=8)
        columns = ("title", "category", "priority", "deadline", "status")
        self.tree = ttk.Treeview(self, columns=columns, show="headings",
                                 selectmode="browse", height=5)
        for col, text, width, stretch in [
            ("title", "Kegiatan", 190, True),
            ("category", "Kategori", 95, False),
            ("priority", "Prioritas", 90, False),
            ("deadline", "Deadline", 230, False),
            ("status", "Status", 100, False),
        ]:
            self.tree.heading(col, text=text, anchor="w")
            self.tree.column(col, width=width, stretch=stretch, anchor="w")

        # Warna teks = prioritas, warna latar = kondisi deadline
        self.tree.tag_configure("Tinggi", foreground=RED)
        self.tree.tag_configure("Sedang", foreground=YELLOW)
        self.tree.tag_configure("Rendah", foreground=GREEN)
        self.tree.tag_configure("Selesai", foreground=MUTED)
        self.tree.tag_configure("Terlambat", background=ROW_LATE)
        self.tree.tag_configure("Mendekati", background=ROW_SOON)

        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def show(self, tasks):
        self.tree.delete(*self.tree.get_children())
        for i, task in enumerate(tasks):
            done = task.get_status()
            deadline_status = task.get_deadline_status()
            # Baris selesai hanya abu-abu; baris lain memakai warna prioritas
            tags = ("Selesai",) if done else (task.get_priority(), deadline_status)
            self.tree.insert("", "end", iid=str(i), tags=tags, values=(
                task.get_title(),
                task.get_category(),
                self.PRIORITY_MARK[task.get_priority()],
                task.get_deadline_text(),
                "✔ Selesai" if done else "Belum",
            ))

    def selected_position(self):
        """Posisi baris terpilih pada daftar yang ditampilkan (None jika kosong)."""
        selection = self.tree.selection()
        return int(selection[0]) if selection else None

    def clear_selection(self):
        self.tree.selection_remove(self.tree.selection())