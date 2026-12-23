# PBO-Project — Sistem Manajemen File

## Deskripsi
PBO-Project merupakan program sederhana untuk simulasi sistem manajemen file menggunakan bahasa pemrograman Python.

Proyek ini dibuat untuk menerapkan konsep Object-Oriented Programming (OOP), seperti class, object, inheritance, encapsulation, composition, serta exception handling.

## Fitur
- Membuat dan mengelola file.
- Membuat dan mengelola folder.
- Mengatur hak akses membaca dan menulis file.
- Menggunakan inheritance untuk berbagai jenis file.
- Melakukan validasi data.
- Mengimplementasikan custom exception.
- Menangani kesalahan menggunakan exception handling.

## Struktur Proyek

```text
PBO-Project/
│
├── main.py
├── test.py
├── pengguna.py
├── hak_akses.py
├── file.py
├── exceptions.py
├── Class Folder.py
└── README.md
```

## Teknologi
- Python 3
- Object-Oriented Programming (OOP)

## Cara Menjalankan

1. Clone repository:

   ```bash
   git clone https://github.com/Anonjpg/PBO-Project.git
   ```

2. Masuk ke direktori proyek:

   ```bash
   cd PBO-Project
   ```

3. Jalankan program utama:

   ```bash
   python3 main.py
   ```

## Anggota Kelompok

| Nama | NIM | Tanggung Jawab |
|---|---|---|
| I Gde Alit Purwantara | 2501020080 | Custom Exception dan File |
| I Putu Arya Januarta | 2501020085 | Pengguna dan Hak Akses |
| I Gede Purata Sundara D | 2501020074 |  dan Integrasi Program |

## Tujuan Proyek

Proyek ini bertujuan untuk memahami penerapan konsep Pemrograman Berorientasi Objek (PBO) melalui pembuatan sistem manajemen file sederhana.


## UML Class Diagram

<p align="center">
  <img src="pbo diagram.drawio.png" alt="UML Class Diagram" width="800">
</p>

# Sistem Manajemen File

## 1. Deskripsi Aplikasi dan Studi Kasus

### Deskripsi Aplikasi

Sistem Manajemen File merupakan aplikasi berbasis **Text User Interface (TUI)** yang dikembangkan menggunakan bahasa pemrograman Python dengan konsep Pemrograman Berorientasi Objek (PBO). Aplikasi ini digunakan untuk mengelola data file secara terstruktur melalui terminal.

Aplikasi menggunakan database SQLite sebagai media penyimpanan data sehingga informasi file tetap tersimpan meskipun aplikasi ditutup.

Pengembangan aplikasi menerapkan beberapa konsep PBO, yaitu:
- **Encapsulation:** Melindungi atribut objek melalui penggunaan atribut private dan property.
- **Inheritance:** Menggunakan class induk `File` yang diturunkan menjadi `Dokumen`, `Gambar`, dan `Video`.
- **Polymorphism:** Setiap jenis file memiliki implementasi metode seperti `info()` dan `baca()` yang berbeda.
- **Abstraction:** Menggunakan abstract class `File` sebagai dasar pembentukan jenis file.

Selain itu, aplikasi menggunakan library Rich untuk meningkatkan tampilan antarmuka terminal agar lebih informatif dan mudah digunakan.

### Studi Kasus

Studi kasus yang diangkat adalah pengelolaan file digital yang membutuhkan pencatatan informasi, pengaturan hak akses, serta pengelompokan file berdasarkan folder.

Dalam pengelolaan file secara manual, pengguna dapat mengalami kesulitan ketika harus mencari, memperbarui, menghapus, atau mengatur hak akses suatu file.

Oleh karena itu, aplikasi ini dibuat untuk menyediakan sistem sederhana yang dapat membantu pengguna melakukan pengelolaan file melalui satu antarmuka terintegrasi.

## 2. Daftar Class, Tanggung Jawab, dan Hubungan Antar-Class

### 2.1 Daftar Class dan Tanggung Jawab

| Class | Tanggung Jawab |
|---|---|
| `SistemFileError` | Menjadi class induk untuk custom exception pada sistem. |
| `ValidasiDataError` | Menangani kesalahan validasi input pengguna. |
| `AksesDitolakError` | Menangani kondisi ketika pengguna tidak memiliki izin akses. |
| `JenisFileError` | Menangani jenis file yang tidak sesuai atau tidak didukung. |
| `StrukturFolderError` | Menangani kesalahan terkait struktur folder. |
| `FileTidakDitemukanError` | Menangani kondisi ketika file yang dicari tidak ditemukan. |
| `HakAkses` | Mengatur izin membaca dan menulis file. |
| `File` | Abstract class yang menjadi dasar untuk seluruh jenis file. |
| `Dokumen` | Merepresentasikan file dokumen beserta formatnya. |
| `Gambar` | Merepresentasikan file gambar beserta resolusinya. |
| `Video` | Merepresentasikan file video beserta durasinya. |
| `Folder` | Mengelola kumpulan objek file dan folder. |
| `Pengguna` | Merepresentasikan pengguna dan membantu proses pembuatan objek file. |
| `FileRepository` | Mengelola komunikasi dengan database SQLite dan operasi CRUD. |
| `FileService` | Mengelola logika bisnis, validasi data, serta penghubung antara antarmuka dan repository. |
| `AplikasiTUI` | Menyediakan antarmuka terminal untuk menerima input dan menampilkan informasi kepada pengguna. |

### 2.2 Hubungan Antar-Class

Hubungan antar-class dalam aplikasi dirancang menggunakan konsep inheritance, association, composition, dan dependency.

1. **Inheritance**
   - `Dokumen`, `Gambar`, dan `Video` merupakan turunan dari abstract class `File`.
   - Class exception seperti `ValidasiDataError`, `AksesDitolakError`, dan lainnya merupakan turunan dari `SistemFileError`.

2. **Association**
   - `Pengguna` berhubungan dengan class `File` karena pengguna dapat membuat objek file.
   - `FileService` menggunakan `FileRepository` untuk mengakses dan mengelola data.
   - `AplikasiTUI` menggunakan `FileService` untuk menjalankan fitur aplikasi.

3. **Composition**
   - `File` memiliki objek `HakAkses` untuk mengatur izin membaca dan menulis.
   - `Folder` menyimpan kumpulan objek file atau folder dalam pengelolaan objeknya.

4. **Dependency**
   - `FileRepository` bergantung pada library `sqlite3` untuk menjalankan operasi database.
   - `AplikasiTUI` menggunakan library Rich untuk menampilkan antarmuka terminal.

### 2.3 Arsitektur Aplikasi

Aplikasi menerapkan pemisahan tanggung jawab menjadi tiga bagian utama:

```text
+----------------------+
|     AplikasiTUI      |
|  Presentation Layer  |
+----------+-----------+
           |
           v
+----------------------+
|     FileService      |
|   Business Logic     |
+----------+-----------+
           |
           v
+----------------------+
|   FileRepository     |
|    Data Access       |
+----------+-----------+
           |
           v
+----------------------+
|     SQLite DB        |
|  manajemen_file.db   |
+----------------------+
```

Penjelasan:
- **Presentation Layer:** Menangani interaksi dengan pengguna melalui terminal.
- **Business Logic Layer:** Menangani aturan bisnis dan validasi data.
- **Data Access Layer:** Menangani proses penyimpanan, pembacaan, pembaruan, dan penghapusan data pada database.

## 3. Struktur Basis Data

Aplikasi menggunakan SQLite sebagai sistem manajemen basis data. Database yang digunakan bernama `manajemen_file.db`.

Database memiliki satu tabel utama bernama `files` yang digunakan untuk menyimpan informasi file.

### 3.1 Struktur Tabel `files`

| Nama Kolom | Tipe Data | Keterangan |
|---|---|---|
| `id` | INTEGER | Primary Key dan bertambah otomatis. |
| `nama` | TEXT | Nama file. |
| `jenis` | TEXT | Jenis file: dokumen, gambar, atau video. |
| `ukuran` | REAL | Ukuran file dalam MB. |
| `pemilik` | TEXT | Nama pemilik file. |
| `folder` | TEXT | Nama folder tempat file dikelompokkan. |
| `izin_baca` | INTEGER | Status izin membaca file. |
| `izin_tulis` | INTEGER | Status izin menulis file. |
| `detail` | TEXT | Informasi tambahan berdasarkan jenis file. |

### 3.2 Primary Key

Kolom `id` digunakan sebagai Primary Key untuk membedakan setiap data file yang tersimpan di dalam database.

### 3.3 Pengaturan Hak Akses

Kolom `izin_baca` dan `izin_tulis` menggunakan nilai integer:
- `1` menunjukkan izin diberikan.
- `0` menunjukkan izin tidak diberikan.

### 3.4 Operasi Database

Aplikasi menerapkan operasi CRUD (Create, Read, Update, Delete):

| Operasi | Implementasi |
|---|---|
| Create | Menambahkan data file menggunakan perintah `INSERT`. |
| Read | Menampilkan dan mencari data menggunakan `SELECT`. |
| Update | Memperbarui informasi file menggunakan `UPDATE`. |
| Delete | Menghapus data file menggunakan `DELETE`. |

Seluruh operasi database dikelola melalui class `FileRepository`.

## 5. Pembagian Tugas Anggota Kelompok

Pengembangan aplikasi dilakukan secara berkelompok dengan pembagian tanggung jawab berdasarkan bagian yang dikerjakan oleh setiap anggota.

| Anggota | Tanggung Jawab |
|---|---|
| **Alit** | Memperbarui dan menyusun dokumentasi proyek pada `README.md`, serta menerapkan library Rich untuk meningkatkan tampilan antarmuka TUI. |
| **Janu** | Mengembangkan integrasi antara Python dan SQLite sehingga aplikasi dapat melakukan komunikasi dengan database untuk penyimpanan dan pengambilan data. |
| **Purata** | Merancang kode awal aplikasi TUI serta merancang struktur awal SQL dan database yang digunakan dalam sistem. |

### Rincian Kontribusi

**Alit**
- Menyusun dan memperbarui dokumentasi proyek.
- Menjelaskan struktur aplikasi, class, dan fitur pada README.
- Menerapkan library Rich pada antarmuka terminal.
- Memperbaiki tampilan menu, tabel, panel, dan interaksi input agar lebih mudah digunakan.

**Janu**
- Mengembangkan hubungan antara program Python dan database SQLite.
- Mengimplementasikan proses komunikasi dan pengelolaan data melalui SQLite.
- Menghubungkan proses penyimpanan dan pengambilan data dengan aplikasi.

**Purata**
- Merancang struktur awal aplikasi TUI.
- Membuat rancangan awal kode program dan alur interaksi pengguna.
- Merancang struktur awal database dan perintah SQL yang digunakan dalam aplikasi.

## 6. Teknologi yang Digunakan

| Teknologi | Kegunaan |
|---|---|
| Python | Bahasa pemrograman utama. |
| SQLite | Sistem penyimpanan data. |
| Rich | Meningkatkan tampilan antarmuka terminal. |
| Git | Mengelola versi dan perubahan kode. |
| GitHub | Menyimpan repository dan mendukung kolaborasi kelompok. |

## 7. Kesimpulan

Sistem Manajemen File merupakan aplikasi sederhana yang menerapkan konsep Pemrograman Berorientasi Objek untuk mengelola informasi file secara terstruktur.

Melalui penerapan inheritance, encapsulation, abstraction, dan polymorphism, aplikasi memiliki struktur kode yang lebih terorganisasi. Penggunaan SQLite membantu proses penyimpanan data, sedangkan Rich meningkatkan kenyamanan pengguna ketika berinteraksi dengan aplikasi melalui terminal.

Dengan adanya pemisahan antara antarmuka, logika bisnis, dan pengelolaan database, aplikasi lebih mudah dikembangkan, diuji, serta dipelihara di kemudian hari.

## Instalasi Rich
<p align="center">
  <img src="Screenshot 2026-12-23 at 11.27.03.png" alt="gambar tui" width="800">
</p>

<p align="center">
  <img src="Screenshot 2026-12-23 at 11.28.41.png" alt="gambar tui" width="800">
</p>

## TUI Main Menu

<p align="center">
  <img src="Screenshot 2026-12-23 at 11.30.58.png" alt="gambar tui" width="800">
</p>

## UI Tambah File dan Melihat File

<p align="center">
  <img src="Screenshot 2026-12-23 at 11.32.39.png" alt="gambar tui" width="800">
</p>

<p align="center">
  <img src="Screenshot 2026-12-23 at 11.32.55.png" alt="gambar tui" width="800">
</p>

## UI Melihat detail file

<p align="center">
  <img src="Screenshot 2026-12-23 at 11.33.25.png" alt="gambar tui" width="800">
</p>

## UI Ubah data file

<p align="center">
  <img src="Screenshot 2026-12-23 at 11.34.07.png" alt="gambar tui" width="800">
</p>

<p align="center">
  <img src="Screenshot 2026-12-23 at 11.34.17.png" alt="gambar tui" width="800">
</p>

## UI Hapus file

<p align="center">
  <img src="Screenshot 2026-12-23 at 11.34.41.png" alt="gambar tui" width="800">
</p>

<p align="center">
  <img src="Screenshot 2026-12-23 at 11.34.50.png" alt="gambar tui" width="800">
</p>

## UI Ubah hak akses

<p align="center">
  <img src="Screenshot 2026-12-23 at 11.36.21.png" alt="gambar tui" width="800">
</p>

<p align="center">
  <img src="Screenshot 2026-12-23 at 11.59.29.png" alt="gambar tui" width="800">
</p>

<p align="center">
  <img src="Screenshot 2026-12-23 at 11.37.41.png" alt="gambar tui" width="800">
</p>






