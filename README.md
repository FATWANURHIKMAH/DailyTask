# DailyTask
Aplikasi desktop pengelolaan kegiatan harian menggunakan Python Tkinter dan OOP.

## Fitur
- Tambah, ubah, hapus, dan tandai selesai kegiatan
- **Prioritas** Rendah / Sedang / Tinggi dengan penanda warna (▲ ● ▼)
- **Deadline** (format `YYYY-MM-DD`): baris merah = terlambat, kuning = mendekati deadline (<= 3 hari)
- **Dashboard statistik**: total, selesai, belum selesai, persentase penyelesaian, jumlah terlambat
- **Kategori** (Akademik, Organisasi, Pribadi, Lainnya) dan **pencarian** berdasarkan nama
- Filter berdasarkan status dan kategori
- Data tersimpan otomatis di `data/tasks.json`

## Cara menjalankan
```
python main.py
```
Tidak membutuhkan library tambahan (hanya Python + Tkinter).

## Struktur & konsep OOP
| File | Kelas | Peran |
|------|-------|-------|
| `task.py` | `Task`, `DailyTask` | Model data. Encapsulation (atribut private + getter/setter), inheritance (`DailyTask` mewarisi `Task`), polymorphism (override `get_info`, `get_deadline_status`) |
| `task_manager.py` | `TaskManager` | Logika CRUD, filter/pencarian, statistik |
| `storage.py` | `JsonStorage` | Simpan/muat data JSON |
| `ui_components.py` | `Dashboard`, `TaskForm`, `TaskTable` | Komponen tampilan + tema gelap |
| `app.py` | `Aplikasi` | Menghubungkan UI, logika, dan penyimpanan |
