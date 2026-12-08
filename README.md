# 🛒 Dashboard Analisis Data Belanja Ritel

Dashboard Streamlit dari notebook `Analisis_Ritel_revisi.ipynb` (2.393 rumah tangga, Januari–Juni 2017).
Isinya 8 halaman: Ringkasan, Masalah Data, Pola Belanja, Segmen Pelanggan, Kampanye & Kupon,
Siapa Pelanggannya (demografi), Produk Dibeli Bersama, dan Rekomendasi.

---

## 📁 Isi folder

```
dashboard_ritel/
├── app.py                  ← kode dashboard (satu file)
├── requirements.txt        ← daftar library yang perlu dipasang
├── README.md               ← panduan ini
├── jalankan_di_colab.ipynb ← notebook siap pakai untuk mencoba di Google Colab
├── .streamlit/
│   └── config.toml         ← warna tema dasar
└── dashboard_data/         ← 26 file CSV kecil hasil ekspor notebook (bagian 13)
```

> ⚠️ Folder `.streamlit` diawali titik, jadi sering **tersembunyi** di Windows/Mac.
> Pastikan folder ini ikut ter-upload (lihat Langkah B3).

---

## A. Mencoba di Google Colab (paling cepat, ±5 menit)

Cara termudah: buka file **`jalankan_di_colab.ipynb`** di Colab, lalu jalankan selnya satu per satu.
Kalau ingin mengetik sendiri, ikuti langkah ini:

**A1. Upload proyek**
1. Buka [colab.research.google.com](https://colab.research.google.com) → *New notebook*.
2. Klik ikon 📁 (*Files*) di kiri → klik ikon upload → pilih **`dashboard_ritel.zip`**.
3. Jalankan sel:
   ```python
   !unzip -q -o dashboard_ritel.zip
   %cd dashboard_ritel
   ```

**A2. Pasang library**
```python
!pip install -q streamlit==1.45.1 plotly==5.24.1
```
(pandas sudah ada di Colab, jadi tidak perlu dipasang.)

**A3. Jalankan Streamlit di belakang layar**
```python
!streamlit run app.py --server.port 8501 &>/content/log_streamlit.txt &
```

**A4. Buka lewat tunnel (pilih salah satu)**

*Pilihan 1 – Cloudflare (disarankan, tanpa password):*
```python
!wget -q https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 -O cloudflared
!chmod +x cloudflared
!./cloudflared tunnel --url http://localhost:8501 --no-autoupdate
```
Tunggu ±10 detik sampai muncul alamat seperti `https://xxxx-xxxx.trycloudflare.com`, lalu klik.

*Pilihan 2 – localtunnel:*
```python
!curl -s ipv4.icanhazip.com      # salin angka IP ini, ini "password"-nya
!npx --yes localtunnel --port 8501
```
Klik alamat `https://....loca.lt`, tempel IP tadi di kolom *Tunnel Password*, lalu *Submit*.

**Catatan Colab**
- Sel tunnel akan **terus berjalan**; itu normal. Klik ⏹ untuk berhenti.
- Alamat tunnel **berubah** setiap kali dijalankan ulang dan mati jika Colab ditutup.
  Untuk alamat tetap, deploy ke Streamlit Community Cloud (bagian B).
- Kalau halaman kosong/error, lihat log: `!tail -30 /content/log_streamlit.txt`

---

## B. Deploy ke Streamlit Community Cloud (gratis, alamat tetap)

**B1. Buat akun GitHub** di [github.com](https://github.com) (lewati jika sudah punya).

**B2. Buat repository baru**
1. Klik **+** (kanan atas) → **New repository**.
2. Nama: misalnya `dashboard-ritel`. Pilih **Public**. Klik **Create repository**.

**B3. Upload file**
1. Ekstrak `dashboard_ritel.zip` di komputer.
2. Di halaman repository, klik **uploading an existing file**.
3. Seret (drag) **isi** folder `dashboard_ritel` ke browser: `app.py`, `requirements.txt`,
   `README.md`, dan folder `dashboard_data`. Jangan seret folder induknya, supaya `app.py`
   berada di halaman utama repository.
4. Klik **Commit changes**.
5. **Folder `.streamlit`** sering tidak ikut karena tersembunyi. Buat manual:
   - Klik **Add file → Create new file**.
   - Di kolom nama ketik: `.streamlit/config.toml` (garis miring akan otomatis membuat folder).
   - Salin seluruh isi file `config.toml` dari zip, tempel, lalu **Commit changes**.
6. Cek: halaman utama repository harus berisi `app.py`, `requirements.txt`,
   `dashboard_data/`, dan `.streamlit/`.

**B4. Hubungkan ke Streamlit**
1. Buka [share.streamlit.io](https://share.streamlit.io) → **Continue with GitHub** → izinkan akses.
2. Klik **Create app** → pilih **Deploy a public app from GitHub**.
3. Isi:
   - **Repository**: `namaanda/dashboard-ritel`
   - **Branch**: `main`
   - **Main file path**: `app.py`
   - **App URL**: nama alamat yang Anda mau, misalnya `belanja-ritel`
4. Klik **Advanced settings** → **Python version: 3.12** → *Save*.
5. Klik **Deploy**. Tunggu 2–5 menit (memasang library). Selesai, dashboard bisa dibuka
   di `https://belanja-ritel.streamlit.app`.

**B5. Mengubah dashboard setelah deploy**
Edit file di GitHub (ikon ✏️ pada file → *Commit changes*). Streamlit Cloud otomatis
memperbarui aplikasi dalam ±1 menit.

---

## C. Cara mengedit tampilan

| Ingin mengubah | Lokasi |
|---|---|
| Warna grafik, kartu KPI, sorotan | `app.py` → bagian **2. PALET WARNA** (`WARNA = {...}`) |
| Warna dasar halaman & tombol | `.streamlit/config.toml` |
| Font, ukuran judul, gaya kartu, warna sidebar | `app.py` → bagian **3. GAYA TAMPILAN (CSS)** |
| Teks judul/penjelasan grafik | cari judulnya di `app.py` (contoh: `judul_grafik("Kampanye terbesar ...")`) |
| Isi Kamus Istilah | `app.py` → `KAMUS = {...}` |
| Terjemahan departemen/kategori | `app.py` → `NAMA_DEPT` dan `NAMA_KATEGORI` |
| Urutan/isi halaman | `app.py` → daftar `HALAMAN` dan blok `# ===== Halaman ... =====` |

Setiap grafik mengikuti pola 3 lapis: `judul_grafik(...)` (kesimpulan) →
`penjelasan(...)` (untuk orang awam) → `detail_statistik(...)` (untuk orang statistik).

---

## D. Memperbarui data

Jika notebook dijalankan ulang, unduh folder `output/dashboard_data/` dari Colab dan
ganti isi folder `dashboard_data/` di sini (atau upload ulang ke GitHub dengan nama file yang sama).
Dashboard otomatis memakai data baru.

---

## E. Masalah yang sering muncul

| Pesan / gejala | Penyebab & solusi |
|---|---|
| `FileNotFoundError: dashboard_data/...` | Folder `dashboard_data` tidak ada di sebelah `app.py`. Pastikan strukturnya sama dengan bagian 📁 di atas. |
| Warna latar putih biasa, bukan hijau muda | Folder `.streamlit/config.toml` belum ter-upload (Langkah B3 poin 5). |
| `ModuleNotFoundError: plotly` | `requirements.txt` belum ter-upload atau namanya salah ketik. |
| Kartu tidak putih/bergaris | Versi Streamlit terlalu lama. Pakai versi di `requirements.txt` (1.45.1). |
| Deploy gagal saat memasang library | Pastikan Python 3.12 di *Advanced settings*; hapus app lalu deploy ulang. |
| Colab: tunnel tidak muncul alamat | Jalankan ulang sel tunnel; atau coba pilihan tunnel yang lain. |
