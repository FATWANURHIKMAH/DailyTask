import tkinter as tk
from tkinter import ttk

def create_task_form(parent, add_command, edit_command):
    frame = ttk.LabelFrame(parent, text="Kegiatan", padding=10)
    frame.pack(fill="x", padx=12, pady=(8, 6))

    ttk.Label(frame, text="Nama kegiatan:").grid(row=0, column=0, sticky="w")
    title_entry = ttk.Entry(frame)
    title_entry.grid(row=1, column=0, sticky="ew", padx=(0, 8), pady=(4, 0))

    add_button = ttk.Button(frame, text="Tambah", command=add_command)
    add_button.grid(row=1, column=1, padx=3, pady=(4, 0))

    edit_button = ttk.Button(frame, text="Simpan Perubahan", command=edit_command)
    edit_button.grid(row=1, column=2, padx=3, pady=(4, 0))

    frame.columnconfigure(0, weight=1)
    return title_entry


def create_task_list(parent):
    """Membuat list kegiatan dengan scrollbar."""
    frame = ttk.LabelFrame(parent, text="Daftar Kegiatan", padding=10)
    frame.pack(fill="both", expand=True, padx=12, pady=6)

    listbox = tk.Listbox(frame, height=12, activestyle="dotbox")
    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=listbox.yview)
    listbox.configure(yscrollcommand=scrollbar.set)

    listbox.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    return listbox