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
        self.__title = new_title

    # Menampilkan informasi dasar kegiatan
    def get_info(self):
        status = "Selesai" if self.__status else "Belum Selesai"
        return f"{self.__title} - {status}"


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
