
"""
SISTEM MANAJEMEN FILE - Aplikasi TUI PBO
Database: SQLite (otomatis dibuat sebagai manajemen_file.db)
Jalankan: python sistem_manajemen_file_tui.py
"""

import sqlite3
from abc import ABC, abstractmethod

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, Confirm
from rich.text import Text
from rich import box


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
        self.console = Console()

    def jeda(self):
        self.console.input(
            "\n[dim]Tekan Enter untuk kembali ke menu...[/dim]"
        )

    @staticmethod
    def input_id():
        try:
            file_id = int(Prompt.ask("[cyan]Masukkan ID file[/cyan]"))
            if file_id <= 0:
                raise ValueError
            return file_id
        except ValueError:
            raise ValidasiDataError(
                "ID harus berupa bilangan bulat positif."
            )

    @staticmethod
    def input_ya_tidak(teks, default=True):
        return Confirm.ask(teks, default=default)

    def tampilkan_daftar(self):
        data = self.service.daftar_file()

        table = Table(
            title="DAFTAR FILE",
            box=box.ROUNDED,
            header_style="bold cyan",
            title_style="bold white"
        )

        table.add_column("ID", justify="center", style="yellow")
        table.add_column("Nama File", style="white")
        table.add_column("Jenis", style="magenta")
        table.add_column("Ukuran (MB)", justify="right")
        table.add_column("Folder", style="green")

        if not data:
            self.console.print(
                Panel(
                    "[yellow]Belum ada file yang tersimpan.[/yellow]",
                    title="Informasi"
                )
            )
            return

        for row in data:
            table.add_row(
                str(row["id"]),
                row["nama"],
                row["jenis"].capitalize(),
                f"{row['ukuran']:g}",
                row["folder"]
            )

        self.console.print(table)

    def tambah_file(self):
        self.console.print(
            Panel(
                "[bold green]TAMBAH FILE BARU[/bold green]",
                border_style="green"
            )
        )

        jenis = Prompt.ask(
            "[cyan]Jenis file[/cyan]",
            choices=["dokumen", "gambar", "video"]
        )

        nama = Prompt.ask("[cyan]Nama file[/cyan]")
        ukuran = Prompt.ask("[cyan]Ukuran (MB)[/cyan]")
        folder = Prompt.ask(
            "[cyan]Nama folder[/cyan]",
            default="Umum"
        )

        detail = ""

        if jenis == "dokumen":
            detail = Prompt.ask(
                "[cyan]Format dokumen[/cyan]",
                default="PDF"
            )

        elif jenis == "gambar":
            detail = Prompt.ask(
                "[cyan]Resolusi gambar[/cyan]",
                default="1920x1080"
            )

        elif jenis == "video":
            detail = Prompt.ask(
                "[cyan]Durasi video (detik)[/cyan]",
                default="0"
            )

        file_id = self.service.buat_file(
            jenis, nama, ukuran, folder, detail
        )

        self.console.print(
            Panel(
                f"[bold green]File berhasil ditambahkan![/bold green]\n"
                f"ID File: [yellow]{file_id}[/yellow]",
                border_style="green"
            )
        )

    def lihat_detail(self):
        file_id = self.input_id()
        row = self.service.detail_file(file_id)
        obj = self.service.buat_objek_dari_data(row)

        table = Table(
            title="DETAIL FILE",
            box=box.ROUNDED,
            show_header=False,
            border_style="cyan"
        )

        table.add_column("Atribut", style="bold cyan")
        table.add_column("Informasi", style="white")

        table.add_row("ID", str(obj.id))
        table.add_row("Nama", obj.nama)
        table.add_row("Jenis", row["jenis"].capitalize())
        table.add_row("Informasi", obj.info())
        table.add_row("Pemilik", obj.pemilik)
        table.add_row("Folder", obj.folder)

        table.add_row(
            "Izin Baca",
            "[green]Diizinkan[/green]"
            if obj.hak_akses.read
            else "[red]Ditolak[/red]"
        )

        table.add_row(
            "Izin Tulis",
            "[green]Diizinkan[/green]"
            if obj.hak_akses.write
            else "[red]Ditolak[/red]"
        )

        self.console.print(table)

        self.console.print("\n[bold cyan]Simulasi Akses[/bold cyan]")

        try:
            self.console.print(
                Panel(obj.baca(), border_style="green")
            )
        except AksesDitolakError as error:
            self.console.print(
                Panel(str(error), border_style="red")
            )

    def ubah_file(self):
        file_id = self.input_id()
        row = self.service.detail_file(file_id)

        self.console.print(
            Panel(
                f"Nama saat ini   : {row['nama']}\n"
                f"Ukuran saat ini : {row['ukuran']:g} MB\n"
                f"Folder saat ini : {row['folder']}",
                title="Data Saat Ini",
                border_style="yellow"
            )
        )

        nama = Prompt.ask(
            "[cyan]Nama baru[/cyan]",
            default=row["nama"]
        )

        ukuran = Prompt.ask(
            "[cyan]Ukuran baru (MB)[/cyan]",
            default=str(row["ukuran"])
        )

        folder = Prompt.ask(
            "[cyan]Folder baru[/cyan]",
            default=row["folder"]
        )

        self.service.perbarui_file(
            file_id, nama, ukuran, folder
        )

        self.console.print(
            "[bold green]Data file berhasil diperbarui![/bold green]"
        )

    def hapus_file(self):
        file_id = self.input_id()
        row = self.service.detail_file(file_id)

        konfirmasi = Confirm.ask(
            f"Yakin ingin menghapus [bold red]{row['nama']}[/bold red]?"
        )

        if konfirmasi:
            self.service.hapus_file(file_id)
            self.console.print(
                "[bold green]File berhasil dihapus![/bold green]"
            )
        else:
            self.console.print(
                "[yellow]Penghapusan dibatalkan.[/yellow]"
            )

    def atur_izin(self):
        file_id = self.input_id()
        row = self.service.detail_file(file_id)

        self.console.print(
            Panel(
                f"Mengatur izin untuk: [bold cyan]{row['nama']}[/bold cyan]",
                border_style="yellow"
            )
        )

        baca = self.input_ya_tidak(
            "Izinkan membaca?",
            bool(row["izin_baca"])
        )

        tulis = self.input_ya_tidak(
            "Izinkan menulis?",
            bool(row["izin_tulis"])
        )

        self.service.ubah_izin(file_id, baca, tulis)

        self.console.print(
            "[bold green]Hak akses berhasil diperbarui![/bold green]"
        )

    def tampilkan_menu(self):
        menu = Table(
            title="MENU UTAMA",
            box=box.ROUNDED,
            border_style="cyan",
            show_header=False
        )

        menu.add_column("Pilihan", style="bold yellow", justify="center")
        menu.add_column("Fitur", style="white")

        menu.add_row("1", "Tambah file")
        menu.add_row("2", "Tampilkan semua file")
        menu.add_row("3", "Lihat detail / simulasi baca file")
        menu.add_row("4", "Ubah data file")
        menu.add_row("5", "Hapus file")
        menu.add_row("6", "Atur hak akses file")
        menu.add_row("0", "[bold red]Keluar[/bold red]")

        self.console.print(
            Panel(
                "[bold cyan]SISTEM MANAJEMEN FILE[/bold cyan]\n"
                "[dim]Aplikasi TUI Pemrograman Berorientasi Objek[/dim]",
                border_style="cyan",
                expand=True
            )
        )

        self.console.print(menu)

    def jalankan(self):
        while True:
            self.console.clear()
            self.tampilkan_menu()

            pilihan = Prompt.ask(
                "\n[bold cyan]Pilih menu[/bold cyan]",
                choices=["1", "2", "3", "4", "5", "6", "0"]
            )

            try:
                if pilihan == "1":
                    self.tambah_file()

                elif pilihan == "2":
                    self.tampilkan_daftar()

                elif pilihan == "3":
                    self.lihat_detail()

                elif pilihan == "4":
                    self.ubah_file()

                elif pilihan == "5":
                    self.hapus_file()

                elif pilihan == "6":
                    self.atur_izin()

                elif pilihan == "0":
                    self.console.print(
                        Panel(
                            "[bold green]Terima kasih telah menggunakan "
                            "Sistem Manajemen File![/bold green]",
                            border_style="green"
                        )
                    )
                    break

                self.jeda()

            except SistemFileError as error:
                self.console.print(
                    Panel(
                        str(error),
                        title="[bold red]PERINGATAN[/bold red]",
                        border_style="red"
                    )
                )
                self.jeda()

            except sqlite3.Error as error:
                self.console.print(
                    Panel(
                        f"Terjadi masalah pada database:\n{error}",
                        title="[bold red]DATABASE ERROR[/bold red]",
                        border_style="red"
                    )
                )
                self.jeda()

            except (ValueError, TypeError) as error:
                self.console.print(
                    f"[bold red]INPUT ERROR:[/bold red] {error}"
                )
                self.jeda()

            except Exception as error:
                self.console.print(
                    Panel(
                        str(error),
                        title="[bold red]ERROR TIDAK TERDUGA[/bold red]",
                        border_style="red"
                    )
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
