
"""
SISTEM MANAJEMEN FILE - Aplikasi TUI PBO
Database: SQLite (otomatis dibuat sebagai manajemen_file.db)
Jalankan: python sistem_manajemen_file_tui.py
"""

import sqlite3
from abc import ABC, abstractmethod


# ===================== CUSTOM EXCEPTIONS =====================

class SistemFileError(Exception):
    """Exception dasar sistem manajemen file."""


class ValidasiDataError(SistemFileError, ValueError):
    pass


class AksesDitolakError(SistemFileError, PermissionError):
    pass


class JenisFileError(SistemFileError, ValueError):
    pass


class StrukturFolderError(SistemFileError, TypeError):
    pass


class FileTidakDitemukanError(SistemFileError):
    pass


# ============================ MODEL ============================

class HakAkses:
    def __init__(self, read=True, write=False):
        if not isinstance(read, bool) or not isinstance(write, bool):
            raise ValidasiDataError("Izin harus berupa True atau False.")
        self.__read = read
        self.__write = write

    @property
    def read(self):
        return self.__read

    @property
    def write(self):
        return self.__write

    def boleh_baca(self):
        return self.__read

    def boleh_tulis(self):
        return self.__write

    def ubah_izin(self, read, write):
        if not isinstance(read, bool) or not isinstance(write, bool):
            raise ValidasiDataError("Izin harus berupa True atau False.")
        self.__read, self.__write = read, write


class File(ABC):
    """Abstract Base Class untuk semua jenis file."""

    def __init__(self, nama, ukuran, pemilik, folder="Umum",
                 izin_baca=True, izin_tulis=False, file_id=None):
        if not isinstance(nama, str) or not nama.strip():
            raise ValidasiDataError("Nama file tidak boleh kosong.")
        try:
            ukuran = float(ukuran)
        except (ValueError, TypeError):
            raise ValidasiDataError("Ukuran harus berupa angka.")
        if ukuran < 0:
            raise ValidasiDataError("Ukuran tidak boleh negatif.")
        if not isinstance(folder, str) or not folder.strip():
            raise ValidasiDataError("Nama folder tidak boleh kosong.")

        self.__id = file_id
        self.__nama = nama.strip()
        self.__ukuran = ukuran
        self.__pemilik = pemilik
        self.__folder = folder.strip()
        self.__hak_akses = HakAkses(izin_baca, izin_tulis)

    @property
    def id(self):
        return self.__id

    @property
    def nama(self):
        return self.__nama

    @property
    def ukuran(self):
        return self.__ukuran

    @ukuran.setter
    def ukuran(self, nilai):
        try:
            nilai = float(nilai)
        except (ValueError, TypeError):
            raise ValidasiDataError("Ukuran harus berupa angka.")
        if nilai < 0:
            raise ValidasiDataError("Ukuran tidak boleh negatif.")
        self.__ukuran = nilai

    @property
    def pemilik(self):
        return self.__pemilik

    @property
    def folder(self):
        return self.__folder

    @property
    def hak_akses(self):
        return self.__hak_akses

    @abstractmethod
    def info(self):
        pass

    @abstractmethod
    def baca(self):
        pass

    def periksa_izin_baca(self):
        if not self.__hak_akses.boleh_baca():
            raise AksesDitolakError(
                "Izin membaca file ini sedang dinonaktifkan."
            )

    def detail_khusus(self):
        return ""

    def data_database(self):
        return {
            "nama": self.nama,
            "jenis": self.__class__.__name__.lower(),
            "ukuran": self.ukuran,
            "pemilik": self.pemilik,
            "folder": self.folder,
            "izin_baca": int(self.hak_akses.read),
            "izin_tulis": int(self.hak_akses.write),
            "detail": self.detail_khusus(),
        }

    def __str__(self):
        return f"{self.nama} ({self.ukuran:g} MB)"


class Dokumen(File):
    def __init__(self, nama, ukuran, pemilik, format="PDF", **kwargs):
        super().__init__(nama, ukuran, pemilik, **kwargs)
        self.__format = (
            format.strip().upper()
            if isinstance(format, str) and format.strip()
            else "PDF"
        )

    @property
    def format(self):
        return self.__format

    def baca(self):
        self.periksa_izin_baca()
        return f"Membuka dokumen {self.nama} dalam format {self.__format}."

    def info(self):
        return f"{self.nama} | Dokumen {self.__format} | {self.ukuran:g} MB"

    def detail_khusus(self):
        return self.__format


class Gambar(File):
    def __init__(self, nama, ukuran, pemilik, resolusi="1920x1080", **kwargs):
        super().__init__(nama, ukuran, pemilik, **kwargs)
        self.__resolusi = resolusi

    @property
    def resolusi(self):
        return self.__resolusi

    def baca(self):
        self.periksa_izin_baca()
        return f"Menampilkan gambar {self.nama} dengan resolusi {self.__resolusi}."

    def info(self):
        return f"{self.nama} | Gambar | {self.__resolusi} | {self.ukuran:g} MB"

    def detail_khusus(self):
        return self.__resolusi


class Video(File):
    def __init__(self, nama, ukuran, pemilik, durasi=0, **kwargs):
        try:
            durasi = float(durasi)
        except (ValueError, TypeError):
            raise ValidasiDataError("Durasi video harus berupa angka.")
        if durasi < 0:
            raise ValidasiDataError("Durasi video tidak boleh negatif.")
        super().__init__(nama, ukuran, pemilik, **kwargs)
        self.__durasi = durasi

    @property
    def durasi(self):
        return self.__durasi

    def baca(self):
        self.periksa_izin_baca()
        return f"Memutar video {self.nama} dengan durasi {self.__durasi:g} detik."

    def info(self):
        return f"{self.nama} | Video | {self.__durasi:g} detik | {self.ukuran:g} MB"

    def detail_khusus(self):
        return str(self.__durasi)


class Folder:
    def __init__(self, nama, pemilik):
        if not isinstance(nama, str) or not nama.strip():
            raise ValidasiDataError("Nama folder tidak boleh kosong.")
        self.__nama = nama.strip()
        self.__pemilik = pemilik
        self.__isi = []

    @property
    def nama(self):
        return self.__nama

    @property
    def pemilik(self):
        return self.__pemilik

    def tambah_item(self, item):
        if not isinstance(item, (File, Folder)):
            raise StrukturFolderError("Isi folder harus berupa File atau Folder.")
        self.__isi.append(item)

    def tampilkan_isi(self):
        if not self.__isi:
            return f"Folder {self.nama} masih kosong."
        return ", ".join(item.nama for item in self.__isi)


class Pengguna:
    def __init__(self, username):
        if not isinstance(username, str) or not username.strip():
            raise ValidasiDataError("Username tidak boleh kosong.")
        self.__username = username.strip()

    @property
    def username(self):
        return self.__username

    def buat_file(self, jenis, nama, ukuran, **kwargs):
        kelas = {
            "dokumen": Dokumen,
            "gambar": Gambar,
            "video": Video,
        }
        jenis = jenis.lower().strip()
        if jenis not in kelas:
            raise JenisFileError(
                "Jenis file harus dokumen, gambar, atau video."
            )
        return kelas[jenis](nama, ukuran, self.username, **kwargs)

    def buat_folder(self, nama):
        return Folder(nama, self.username)


# ========================= REPOSITORY =========================

class FileRepository:
    def __init__(self, nama_database="manajemen_file.db"):
        self.nama_database = nama_database
        self._buat_tabel()

    def _connect(self):
        conn = sqlite3.connect(self.nama_database)
        conn.row_factory = sqlite3.Row
        return conn

    def _buat_tabel(self):
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS files (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nama TEXT NOT NULL,
                    jenis TEXT NOT NULL,
                    ukuran REAL NOT NULL,
                    pemilik TEXT NOT NULL,
                    folder TEXT NOT NULL,
                    izin_baca INTEGER NOT NULL DEFAULT 1,
                    izin_tulis INTEGER NOT NULL DEFAULT 0,
                    detail TEXT NOT NULL DEFAULT ''
                )
            """)

    def tambah(self, data):
        with self._connect() as conn:
            cursor = conn.execute("""
                INSERT INTO files
                (nama, jenis, ukuran, pemilik, folder,
                 izin_baca, izin_tulis, detail)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data["nama"], data["jenis"], data["ukuran"],
                data["pemilik"], data["folder"], data["izin_baca"],
                data["izin_tulis"], data["detail"]
            ))
            return cursor.lastrowid

    def semua(self):
        with self._connect() as conn:
            return conn.execute(
                "SELECT * FROM files ORDER BY id DESC"
            ).fetchall()

    def cari_berdasarkan_id(self, file_id):
        with self._connect() as conn:
            return conn.execute(
                "SELECT * FROM files WHERE id = ?", (file_id,)
            ).fetchone()

    def perbarui(self, file_id, nama, ukuran, folder):
        with self._connect() as conn:
            cursor = conn.execute("""
                UPDATE files SET nama = ?, ukuran = ?, folder = ?
                WHERE id = ?
            """, (nama, ukuran, folder, file_id))
            return cursor.rowcount > 0

    def perbarui_izin(self, file_id, izin_baca, izin_tulis):
        with self._connect() as conn:
            cursor = conn.execute("""
                UPDATE files SET izin_baca = ?, izin_tulis = ?
                WHERE id = ?
            """, (int(izin_baca), int(izin_tulis), file_id))
            return cursor.rowcount > 0

    def hapus(self, file_id):
        with self._connect() as conn:
            cursor = conn.execute(
                "DELETE FROM files WHERE id = ?", (file_id,)
            )
            return cursor.rowcount > 0


# =========================== SERVICE ===========================

class FileService:
    def __init__(self, repository, pengguna):
        self.repository = repository
        self.pengguna = pengguna

    def buat_file(self, jenis, nama, ukuran, folder, detail):
        try:
            ukuran = float(ukuran)
        except (ValueError, TypeError):
            raise ValidasiDataError("Ukuran harus berupa angka.")

        kwargs = {"folder": folder}
        if jenis == "dokumen":
            kwargs["format"] = detail or "PDF"
        elif jenis == "gambar":
            kwargs["resolusi"] = detail or "1920x1080"
        elif jenis == "video":
            try:
                kwargs["durasi"] = float(detail or 0)
            except (ValueError, TypeError):
                raise ValidasiDataError("Durasi video harus berupa angka.")

        file_obj = self.pengguna.buat_file(
            jenis, nama, ukuran, **kwargs
        )
        return self.repository.tambah(file_obj.data_database())

    def daftar_file(self):
        return self.repository.semua()

    def detail_file(self, file_id):
        row = self.repository.cari_berdasarkan_id(file_id)
        if row is None:
            raise FileTidakDitemukanError(
                f"File dengan ID {file_id} tidak ditemukan."
            )
        return row

    def perbarui_file(self, file_id, nama, ukuran, folder):
        self.detail_file(file_id)
        if not nama.strip() or not folder.strip():
            raise ValidasiDataError(
                "Nama file dan folder tidak boleh kosong."
            )
        try:
            ukuran = float(ukuran)
        except (ValueError, TypeError):
            raise ValidasiDataError("Ukuran harus berupa angka.")
        if ukuran < 0:
            raise ValidasiDataError("Ukuran tidak boleh negatif.")
        self.repository.perbarui(
            file_id, nama.strip(), ukuran, folder.strip()
        )

    def hapus_file(self, file_id):
        if not self.repository.hapus(file_id):
            raise FileTidakDitemukanError(
                f"File dengan ID {file_id} tidak ditemukan."
            )

    def ubah_izin(self, file_id, izin_baca, izin_tulis):
        if not self.repository.perbarui_izin(
            file_id, izin_baca, izin_tulis
        ):
            raise FileTidakDitemukanError(
                f"File dengan ID {file_id} tidak ditemukan."
            )

    def buat_objek_dari_data(self, row):
        umum = {
            "folder": row["folder"],
            "izin_baca": bool(row["izin_baca"]),
            "izin_tulis": bool(row["izin_tulis"]),
            "file_id": row["id"],
        }
        jenis = row["jenis"]
        if jenis == "dokumen":
            return Dokumen(
                row["nama"], row["ukuran"], row["pemilik"],
                format=row["detail"], **umum
            )
        if jenis == "gambar":
            return Gambar(
                row["nama"], row["ukuran"], row["pemilik"],
                resolusi=row["detail"], **umum
            )
        if jenis == "video":
            return Video(
                row["nama"], row["ukuran"], row["pemilik"],
                durasi=float(row["detail"] or 0), **umum
            )
        raise JenisFileError(
            f"Jenis file '{jenis}' tidak dikenali."
        )


# ============================= TUI =============================

class AplikasiTUI:
    def __init__(self, service):
        self.service = service

    @staticmethod
    def garis():
        print("=" * 58)

    @staticmethod
    def jeda():
        input("\nTekan Enter untuk kembali ke menu...")

    @staticmethod
    def input_id():
        try:
            file_id = int(input("Masukkan ID file: "))
            if file_id <= 0:
                raise ValueError
            return file_id
        except ValueError:
            raise ValidasiDataError(
                "ID harus berupa bilangan bulat positif."
            )

    @staticmethod
    def input_ya_tidak(teks, default=True):
        pilihan = input(
            f"{teks} (y/n) [{'y' if default else 'n'}]: "
        ).lower().strip()
        if pilihan == "":
            return default
        if pilihan not in ("y", "n"):
            raise ValidasiDataError("Masukkan y atau n.")
        return pilihan == "y"

    def tampilkan_daftar(self):
        data = self.service.daftar_file()
        self.garis()
        print("DAFTAR FILE")
        self.garis()
        if not data:
            print("Belum ada file yang tersimpan.")
            return
        print(
            f"{'ID':<4} {'NAMA':<20} {'JENIS':<10} "
            f"{'UKURAN':<10} {'FOLDER'}"
        )
        print("-" * 58)
        for row in data:
            print(
                f"{row['id']:<4} {row['nama'][:19]:<20} "
                f"{row['jenis']:<10} {row['ukuran']:<10g} "
                f"{row['folder']}"
            )

    def tambah_file(self):
        print("\n--- TAMBAH FILE ---")
        print("Jenis: dokumen / gambar / video")
        jenis = input("Jenis file: ").lower().strip()
        nama = input("Nama file: ").strip()
        ukuran = input("Ukuran (MB): ").strip()
        folder = input("Nama folder [Umum]: ").strip() or "Umum"

        detail = ""
        if jenis == "dokumen":
            detail = input(
                "Format dokumen [PDF]: "
            ).strip() or "PDF"
        elif jenis == "gambar":
            detail = input(
                "Resolusi [1920x1080]: "
            ).strip() or "1920x1080"
        elif jenis == "video":
            detail = input(
                "Durasi (detik) [0]: "
            ).strip() or "0"

        file_id = self.service.buat_file(
            jenis, nama, ukuran, folder, detail
        )
        print(f"\nFile berhasil ditambahkan dengan ID {file_id}.")

    def lihat_detail(self):
        file_id = self.input_id()
        row = self.service.detail_file(file_id)
        obj = self.service.buat_objek_dari_data(row)
        self.garis()
        print("DETAIL FILE")
        self.garis()
        print(f"ID          : {obj.id}")
        print(f"Nama        : {obj.nama}")
        print(f"Jenis       : {row['jenis'].capitalize()}")
        print(f"Informasi   : {obj.info()}")
        print(f"Pemilik     : {obj.pemilik}")
        print(f"Folder      : {obj.folder}")
        print(
            f"Izin baca   : "
            f"{'Diizinkan' if obj.hak_akses.read else 'Ditolak'}"
        )
        print(
            f"Izin tulis  : "
            f"{'Diizinkan' if obj.hak_akses.write else 'Ditolak'}"
        )
        print("\nSimulasi akses:")
        try:
            print(obj.baca())
        except AksesDitolakError as error:
            print(error)

    def ubah_file(self):
        file_id = self.input_id()
        row = self.service.detail_file(file_id)
        print(f"Nama saat ini   : {row['nama']}")
        print(f"Ukuran saat ini : {row['ukuran']:g} MB")
        print(f"Folder saat ini : {row['folder']}")
        nama = input(
            "Nama baru (kosong = tetap): "
        ).strip() or row["nama"]
        ukuran = input(
            "Ukuran baru (kosong = tetap): "
        ).strip() or str(row["ukuran"])
        folder = input(
            "Folder baru (kosong = tetap): "
        ).strip() or row["folder"]
        self.service.perbarui_file(
            file_id, nama, ukuran, folder
        )
        print("Data file berhasil diperbarui.")

    def hapus_file(self):
        file_id = self.input_id()
        row = self.service.detail_file(file_id)
        konfirmasi = input(
            f"Yakin hapus '{row['nama']}'? (y/n): "
        ).lower().strip()
        if konfirmasi == "y":
            self.service.hapus_file(file_id)
            print("File berhasil dihapus.")
        else:
            print("Penghapusan dibatalkan.")

    def atur_izin(self):
        file_id = self.input_id()
        row = self.service.detail_file(file_id)
        print(f"Mengatur izin untuk: {row['nama']}")
        baca = self.input_ya_tidak(
            "Izinkan membaca?", bool(row["izin_baca"])
        )
        tulis = self.input_ya_tidak(
            "Izinkan menulis?", bool(row["izin_tulis"])
        )
        self.service.ubah_izin(file_id, baca, tulis)
        print("Hak akses berhasil diperbarui.")

    def jalankan(self):
        while True:
            self.garis()
            print("       SISTEM MANAJEMEN FILE")
            print("          APLIKASI TUI PBO")
            self.garis()
            print("1. Tambah file")
            print("2. Tampilkan semua file")
            print("3. Lihat detail / simulasi baca file")
            print("4. Ubah data file")
            print("5. Hapus file")
            print("6. Atur hak akses file")
            print("0. Keluar")
            self.garis()

            pilihan = input("Pilih menu: ").strip()
            try:
                if pilihan == "1":
                    self.tambah_file()
                    self.jeda()
                elif pilihan == "2":
                    self.tampilkan_daftar()
                    self.jeda()
                elif pilihan == "3":
                    self.lihat_detail()
                    self.jeda()
                elif pilihan == "4":
                    self.ubah_file()
                    self.jeda()
                elif pilihan == "5":
                    self.hapus_file()
                    self.jeda()
                elif pilihan == "6":
                    self.atur_izin()
                    self.jeda()
                elif pilihan == "0":
                    print(
                        "\nTerima kasih telah menggunakan "
                        "Sistem Manajemen File."
                    )
                    break
                else:
                    print(
                        "Pilihan tidak tersedia. "
                        "Silakan pilih menu yang benar."
                    )
                    self.jeda()
            except SistemFileError as error:
                print(f"\n[PERINGATAN] {error}")
                self.jeda()
            except sqlite3.Error as error:
                print(
                    f"\n[DATABASE ERROR] "
                    f"Terjadi masalah pada database: {error}"
                )
                self.jeda()
            except (ValueError, TypeError) as error:
                print(f"\n[INPUT ERROR] {error}")
                self.jeda()
            except Exception as error:
                print(
                    f"\n[ERROR] Terjadi kesalahan tidak terduga: {error}"
                )
                self.jeda()


# ============================ MAIN =============================

def main():
    try:
        pengguna = Pengguna("purata")
        repository = FileRepository()
        service = FileService(repository, pengguna)
        aplikasi = AplikasiTUI(service)
        aplikasi.jalankan()
    except KeyboardInterrupt:
        print("\nProgram dihentikan oleh pengguna.")
    except sqlite3.Error as error:
        print(f"Gagal mengakses database: {error}")


if __name__ == "__main__":
    main()
