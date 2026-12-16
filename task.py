from datetime import date, datetime

# Konstanta yang dipakai bersama oleh logika dan antarmuka
CATEGORIES = ["Akademik", "Organisasi", "Pribadi", "Lainnya"]
PRIORITIES = ["Rendah", "Sedang", "Tinggi"]
DUE_SOON_DAYS = 3  # tugas dianggap "mendekati deadline" jika sisa hari <= 3


def parse_date(text):
    #Mengubah teks 'YYYY-MM-DD' menjadi objek date. Teks kosong -> None.
    text = text.strip()
    if not text:
        return None
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("Format deadline harus YYYY-MM-DD, contoh: 2026-12-31.")


class Task:
    #Kelas induk: menyimpan data dasar sebuah kegiatan (encapsulation).

    def __init__(self, title):
        self.__title = title     
        self.__status = False     

    # Mengambil judul kegiatan
    def get_title(self):
        return self.__title

    # Mengambil status kegiatan
    def get_status(self):
        return self.__status

    # Mengubah status kegiatan menjadi selesai
    def mark_done(self):
        self.__status = True

    # Mengubah judul kegiatan
    def update_title(self, new_title):
        new_title = new_title.strip()
        if not new_title:
            raise ValueError("Judul kegiatan tidak boleh kosong.")
        self.__title = new_title

    # Status deadline: kelas dasar tidak mengenal deadline
    def get_deadline_status(self, today=None):
        return "Selesai" if self.__status else "Tanpa deadline"

    # Menampilkan informasi dasar kegiatan
    def get_info(self):
        status = "Selesai" if self.__status else "Belum Selesai"
        return f"{self.__title} - {status}"

    def to_dict(self):
        return {"title": self.__title, "status": self.__status}


class DailyTask(Task):
    #Kelas turunan: menambah kategori, prioritas, dan deadline.

    def __init__(self, title, category="Lainnya", priority="Sedang", deadline=None):
        super().__init__(title)
        self.__category = category
        self.__priority = priority
        self.__deadline = deadline   # objek date atau None

    # ---------- getter ----------
    def get_category(self):
        return self.__category

    def get_priority(self):
        return self.__priority

    def get_deadline(self):
        return self.__deadline

    # ---------- setter dengan validasi ----------
    def set_category(self, category):
        if category not in CATEGORIES:
            raise ValueError("Kategori tidak valid.")
        self.__category = category

    def set_priority(self, priority):
        if priority not in PRIORITIES:
            raise ValueError("Prioritas harus Rendah, Sedang, atau Tinggi.")
        self.__priority = priority

    def set_deadline(self, deadline):
        self.__deadline = deadline

    def update_details(self, title, category, priority, deadline):
        """Mengubah semua data kegiatan sekaligus."""
        self.update_title(title)   # judul divalidasi lebih dulu
        self.set_category(category)
        self.set_priority(priority)
        self.set_deadline(deadline)

    # ---------- deadline ----------
    def days_left(self, today=None):
        """Sisa hari menuju deadline (negatif jika sudah lewat)."""
        if self.__deadline is None:
            return None
        today = today or date.today()
        return (self.__deadline - today).days

    # Method overriding: perilaku berbeda dari kelas induk
    def get_deadline_status(self, today=None):
        if self.get_status():
            return "Selesai"
        days = self.days_left(today)
        if days is None:
            return "Tanpa deadline"
        if days < 0:
            return "Terlambat"
        if days <= DUE_SOON_DAYS:
            return "Mendekati"
        return "Aman"

    def get_deadline_text(self, today=None):
        #Teks deadline untuk ditampilkan di tabel.
        if self.__deadline is None:
            return "-"
        text = self.__deadline.strftime("%d/%m/%Y")
        if self.get_status():
            return text
        days = self.days_left(today)
        if days < 0:
            return f"{text}  (terlambat {abs(days)} hari)"
        if days == 0:
            return f"{text}  (hari ini)"
        if days == 1:
            return f"{text}  (besok)"
        return f"{text}  ({days} hari lagi)"

    # Method overriding: info lebih lengkap dari kelas induk
    def get_info(self):
        status = "Selesai" if self.get_status() else "Belum Selesai"
        return (f"{self.get_title()} - {self.__category} - "
                f"Prioritas {self.__priority} - {status}")

    def to_dict(self):
        data = super().to_dict()
        data["category"] = self.__category
        data["priority"] = self.__priority
        data["deadline"] = self.__deadline.isoformat() if self.__deadline else None
        return data

    @classmethod
    def from_dict(cls, data):
        category = data.get("category", "Lainnya")
        if category not in CATEGORIES:      # data lama ("Umum") -> "Lainnya"
            category = "Lainnya"
        priority = data.get("priority", "Sedang")
        if priority not in PRIORITIES:
            priority = "Sedang"
        try:
            deadline = parse_date(data.get("deadline") or "")
        except ValueError:
            deadline = None

        task = cls(data.get("title", "Tanpa Judul"), category, priority, deadline)
        if data.get("status", False):
            task.mark_done()
        return task