class Task:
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

    # Menampilkan informasi dasar kegiatan
    def get_info(self):
        status = "Selesai" if self.__status else "Belum Selesai"
        return f"{self.__title} - {status}"

    def to_dict(self):
            return {
                "title": self.__title,
                "status": self.__status,
                "category": "Umum"
            }


class DailyTask(Task):
    def __init__(self, title, category="Umum"):
        super().__init__(title)
        self.__category = category

    # Mengambil kategori kegiatan
    def get_category(self):
        return self.__category

    # Mengubah informasi kegiatan sesuai jenis objek
    def get_info(self):
        status = "Selesai" if self.get_status() else "Belum Selesai"
        return f"{self.get_title()} - {self.__category} - {status}"

    def to_dict(self):
            data = super().to_dict()
            data["category"] = self.__category
            return data

    @classmethod
    def from_dict(cls, data):
        task = cls(
            title=data.get("title", "Tanpa Judul"),
            category=data.get("category", "Umum")
        )
        if data.get("status", False):
            task.mark_done()
        return task
