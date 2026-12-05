# EggMarket - Marketplace Telur

EggMarket adalah katalog online khusus telur. Penjual (peternak, supplier, distributor, pedagang) memajang produknya. Pembeli mencari, membandingkan harga, lalu menghubungi penjual langsung lewat WhatsApp. Tidak ada checkout atau pembayaran di dalam aplikasi.

Dibuat dengan **Python, Streamlit, SQLite, Pandas, dan Pillow**.

## Fitur

**Pembeli (tanpa akun)**
- Beranda dengan produk unggulan
- Marketplace: cari nama produk, filter jenis telur, kota, dan satuan, urutkan harga, 12 produk per halaman
- Detail produk: foto, harga, stok, deskripsi, info toko, tautan Google Maps
- Tombol **Hubungi Penjual** yang membuka WhatsApp dengan pesan berisi nama dan harga produk

**Penjual (wajib daftar dan masuk)**
- Daftar akun sekaligus toko, lalu masuk dan keluar
- Dashboard: ringkasan, tabel produk, unduh CSV
- Tambah, edit, hapus produk, plus unggah atau ganti foto
- Ubah profil toko (nama, WhatsApp, alamat, kota)

---

## 1. Yang perlu disiapkan

| Kebutuhan | Keterangan |
| --- | --- |
| **Python 3.11 atau lebih baru** | Unduh dari [python.org](https://www.python.org/downloads/). Saat instal di Windows, **centang "Add python.exe to PATH"**. |
| **Visual Studio Code** | Unduh dari [code.visualstudio.com](https://code.visualstudio.com/). Pasang ekstensi **Python** dari Microsoft. |

Cek versi Python di terminal:

```bash
python --version
```

Jika muncul `Python 3.11.x` atau lebih tinggi, kamu siap. (Di Mac/Linux, pakai `python3 --version`.)

---

## 2. Menjalankan di VS Code (langkah demi langkah)

### Langkah 1 - Buka folder project

1. Ekstrak file zip, sehingga ada folder `eggmarket`.
2. Buka VS Code, pilih **File > Open Folder...**, lalu pilih folder `eggmarket`.
3. Buka terminal: menu **Terminal > New Terminal** (atau tekan ``Ctrl + ` ``).

Pastikan terminal berada di folder `eggmarket`. Ketik `dir` (Windows) atau `ls` (Mac/Linux); harus terlihat file `app.py`.

### Langkah 2 - Buat virtual environment (cukup sekali)

Virtual environment adalah "ruang khusus" untuk library project ini, supaya tidak bercampur dengan project lain.

**Windows (PowerShell, bawaan terminal VS Code):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Mac / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Jika berhasil, awal baris terminal berubah menjadi `(.venv)`.

> **Error "running scripts is disabled on this system" di Windows?** Jalankan sekali perintah ini, lalu ulangi aktivasi:
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
> ```

### Langkah 3 - Instal library (cukup sekali)

```bash
pip install -r requirements.txt
```

### Langkah 4 - Isi data contoh (disarankan, cukup sekali)

Supaya password akun demo mudah diingat, atur dulu password-nya, lalu jalankan seed:

**Windows (PowerShell):**

```powershell
$env:EGGMARKET_DEMO_PASSWORD = "telur12345"
python -m database.seed
```

**Mac / Linux:**

```bash
EGGMARKET_DEMO_PASSWORD=telur12345 python -m database.seed
```

Terminal akan menampilkan daftar akun demo. Jika langkah ini dilewati, aplikasi tetap mengisi data contoh otomatis saat pertama dijalankan, tetapi password-nya dibuat acak (terlihat sekali di terminal).

### Langkah 5 - Jalankan aplikasi

```bash
streamlit run app.py
```

Browser akan terbuka otomatis di **http://localhost:8501**. Jika tidak, buka alamat itu secara manual.

Untuk menghentikan aplikasi, klik terminal lalu tekan **Ctrl + C**.

### Menjalankan lagi di hari berikutnya

Cukup buka folder di VS Code, lalu:

```powershell
.venv\Scripts\Activate.ps1     # Windows
# source .venv/bin/activate    # Mac/Linux
streamlit run app.py
```

---

## 3. Akun demo

Semua akun demo memakai password yang sama (yang kamu atur di Langkah 4).

| Email | Toko | Kota |
| --- | --- | --- |
| sari@eggmarket.test | Peternakan Sari Rejeki | Blitar |
| darmo@eggmarket.test | Toko Telur Pak Darmo | Surabaya |
| rina@eggmarket.test | Bebek Jaya Farm | Sidoarjo |
| agus@eggmarket.test | Puyuh Mandiri Malang | Malang |

Nomor WhatsApp akun demo memakai awalan `0800` yang bukan nomor WhatsApp sungguhan. Untuk mencoba tombol WhatsApp sampai benar-benar membuka chat, daftarkan akun baru dengan nomormu sendiri, atau ganti nomor di **Dashboard > Profil Toko**.

---

## 4. Daftar uji manual

Centang satu per satu setelah aplikasi berjalan:

- [ ] Beranda tampil dengan 6 produk unggulan
- [ ] Marketplace: cari "bebek", filter kota, urutkan "Harga termurah", pindah ke halaman 2
- [ ] Klik **Lihat Detail**, lalu **Hubungi Penjual via WhatsApp**: pesan berisi nama produk
- [ ] Daftar akun baru, lalu otomatis masuk ke Dashboard
- [ ] Tambah produk dengan foto; produk langsung muncul di Marketplace
- [ ] Edit produk (ubah stok dan ganti foto), lalu hapus produk
- [ ] Ubah nomor WhatsApp di Profil Toko
- [ ] Keluar, tutup terminal (Ctrl + C), jalankan lagi: data masih ada

---

## 5. Menjalankan tes otomatis

```bash
python -m pytest
```

Ada 51 tes untuk validasi, keamanan (hash password, SQL injection, kepemilikan produk, upload foto), dan halaman. Tes memakai database sementara, jadi data aslimu tidak tersentuh.

---

## 6. Struktur folder dan fungsi tiap file

```text
eggmarket/
├── app.py                 Titik masuk: siapkan database, menu, jalankan halaman
├── config.py              Semua pengaturan: lokasi file, kategori, batas validasi
├── requirements.txt       Daftar library
├── .streamlit/config.toml Tema warna dan batas upload
├── database/
│   ├── schema.sql         Definisi 3 tabel: users, stores, products
│   ├── db.py              Membuka koneksi SQLite dan membuat tabel
│   ├── user_repository.py     SQL untuk tabel users
│   ├── store_repository.py    SQL untuk tabel stores
│   ├── product_repository.py  SQL untuk tabel products (cari, filter, CRUD)
│   ├── seed.py            Mengisi data contoh
│   └── demo_images.py     Menggambar foto contoh telur dengan Pillow
├── services/              Logika bisnis (tanpa kode tampilan)
│   ├── auth_service.py    Hash password, daftar, masuk
│   ├── product_service.py Katalog, CRUD produk, ringkasan dengan Pandas
│   └── seller_service.py  Profil toko
├── utils/
│   ├── validators.py      Cek dan rapikan input form
│   ├── formatters.py      Format Rupiah, tanggal WIB, nomor WhatsApp
│   ├── whatsapp.py        Membuat link wa.me dan Google Maps
│   ├── image_utils.py     Validasi, perkecil, simpan, hapus foto
│   └── exceptions.py      Jenis error milik aplikasi
├── components/            Potongan tampilan yang dipakai ulang
│   ├── navbar.py          Logo + menu atas (berubah sesuai status login)
│   ├── product_card.py    Kartu produk dan grid katalog
│   ├── auth_state.py      Status login di st.session_state
│   ├── flash.py           Pesan sukses/error
│   ├── routes.py          Alamat file setiap halaman
│   ├── styles.py          Memuat CSS
│   └── footer.py          Bagian bawah halaman
├── views/                 Satu file = satu halaman
│   ├── home.py, marketplace.py, product_detail.py
│   ├── login.py, register.py, seller_dashboard.py, about.py
├── assets/                Logo, gambar placeholder, ilustrasi, CSS
├── tests/                 Tes otomatis (pytest)
├── data/eggmarket.db      Database (dibuat otomatis)
└── uploads/products/      Foto produk yang diunggah (dibuat otomatis)
```

### Cara kerja: 3 lapisan

Kode dibagi menjadi tiga lapisan, seperti restoran:

1. **Tampilan** (`views/`, `components/`) = pelayan. Menampilkan halaman dan menerima input, tetapi tidak menulis SQL.
2. **Logika bisnis** (`services/`, `utils/`) = koki. Memeriksa data, meng-hash password, mengolah foto, memastikan penjual hanya mengubah produk miliknya.
3. **Akses data** (`database/`) = gudang. Satu-satunya tempat perintah SQL ditulis.

Contoh saat penjual menekan **Simpan produk**:

1. `views/seller_dashboard.py` mengambil isi form dan foto, lalu memanggil `product_service.create_product()`.
2. `product_service` memeriksa data lewat `validators.validate_product()`. Jika ada yang salah, muncul pesan error merah.
3. Foto diperiksa dan disimpan oleh `image_utils.save_product_image()` ke `uploads/products/` dengan nama acak.
4. `product_repository.create_product()` menjalankan `INSERT` ke SQLite.
5. Halaman dimuat ulang dan produk langsung tampil di Marketplace.

### Keamanan yang sudah diterapkan

- Password disimpan sebagai hash PBKDF2-SHA256 (600.000 iterasi, salt acak), bukan teks asli.
- Semua SQL memakai parameter `?`, jadi aman dari SQL injection.
- Edit dan hapus produk selalu memakai `WHERE id = ? AND store_id = ?`, dengan `store_id` dari sesi login.
- Foto dicek ekstensi, ukuran (maks 2 MB), dan isinya, lalu disimpan ulang sebagai JPEG dengan nama acak.
- Teks dari pengguna di-escape sebelum ditampilkan sebagai HTML.
- Setelah 5 kali salah login, form dikunci 60 detik.
- Tidak ada password yang ditulis di kode.

---

## 7. Di mana data disimpan?

| Data | Lokasi |
| --- | --- |
| Database | `data/eggmarket.db` |
| Foto produk | `uploads/products/` |

Data tetap ada walaupun aplikasi ditutup atau komputer dimatikan. Untuk **menghapus semua data dan mulai dari awal**:

```bash
python -m database.seed --reset
```

Untuk melihat isi database secara langsung, pasang ekstensi VS Code **SQLite Viewer**, lalu klik file `data/eggmarket.db`.

---

## 8. Masalah yang sering muncul

| Pesan / gejala | Solusi |
| --- | --- |
| `'python' is not recognized` | Python belum masuk PATH. Instal ulang Python dan centang **Add python.exe to PATH**, lalu buka ulang VS Code. |
| `running scripts is disabled on this system` | Jalankan `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`, lalu aktifkan `.venv` lagi. |
| `ModuleNotFoundError: No module named 'streamlit'` | Virtual environment belum aktif. Jalankan perintah aktivasi (Langkah 2), lalu `pip install -r requirements.txt`. |
| `ERROR: No matching distribution found for streamlit` | Versi Python terlalu lama. Pasang Python 3.11 atau lebih baru. |
| `ModuleNotFoundError: No module named 'config'` | Terminal tidak berada di folder `eggmarket`. Pindah dulu dengan `cd eggmarket`. |
| Tema warna tidak berubah (masih default) | `streamlit run app.py` harus dijalankan dari dalam folder `eggmarket`, supaya `.streamlit/config.toml` terbaca. |
| `Port 8501 is already in use` | Aplikasi masih berjalan di terminal lain. Tutup terminal itu, atau jalankan `streamlit run app.py --server.port 8502`. |
| Lupa password akun demo | Jalankan Langkah 4 lagi dengan `python -m database.seed --reset`. |
| Setelah refresh browser, keluar sendiri | Normal untuk versi ini: status login disimpan per tab browser. Masuk lagi saja. |

---

## 9. Pengaturan lewat environment variable (opsional)

| Variabel | Fungsi | Bawaan |
| --- | --- | --- |
| `EGGMARKET_DEMO_PASSWORD` | Password akun demo saat seed | acak |
| `EGGMARKET_SEED_DEMO` | Isi `0` untuk mematikan data contoh otomatis | `1` |
| `EGGMARKET_DATA_DIR` | Folder lain untuk menyimpan `data/` dan `uploads/` | folder project |

## 10. Catatan deployment

Aplikasi ini dirancang untuk berjalan di komputer lokal. Jika nanti di-deploy ke **Streamlit Community Cloud**, database SQLite dan foto unggahan akan **hilang setiap kali aplikasi di-restart atau di-deploy ulang**, karena penyimpanan di sana tidak permanen. Untuk online yang datanya awet, jalankan di VPS atau layanan yang menyediakan disk permanen, lalu arahkan `EGGMARKET_DATA_DIR` ke disk tersebut.
