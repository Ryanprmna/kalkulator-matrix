# Kalkulator Matriks Berbasis Python: Determinan, Invers, dan Aturan Cramer dengan Penerapan pada Hill Cipher

Aplikasi web interaktif berbasis **Python** dan **Streamlit** yang dirancang untuk memenuhi tugas **Proyek 2 (Project Based Learning)** mata kuliah **Aljabar Linear**, Program Studi Teknik Informatika, Fakultas Ilmu Komputer, Universitas Kuningan.

Aplikasi ini mengimplementasikan perhitungan aljabar linear secara mandiri (*pure Python*) tanpa bergantung pada fungsi instan seperti `numpy.linalg.det` atau `numpy.linalg.inv`, sehingga mampu menampilkan langkah-langkah penyelesaian secara detail dalam notasi matematika LaTeX.

---

## Fitur Utama

1. **Determinan & Invers Matriks ($2\times2$ dan $3\times3$)**
   - Menghitung determinan menggunakan rumus $ad - bc$ (ordo $2\times2$) dan metode **Ekspansi Kofaktor** baris pertama (ordo $3\times3$).
   - Menghitung invers matriks menggunakan metode **Adjoin** ($A^{-1} = \frac{1}{\det(A)} \cdot \text{Adj}(A)$) dalam bentuk desimal maupun pecahan.
   - Deteksi otomatis matriks singular ($\det(A) = 0$).

2. **Penyelesaian Sistem Persamaan Linear — Aturan Cramer ($2\times2$ dan $3\times3$)**
   - Membentuk matriks pengganti $A_1, A_2, (A_3)$ secara otomatis dari matriks koefisien $A$ dan vektor konstanta $b$.
   - Menghitung solusi variabel $x_i = \frac{\det(A_i)}{\det(A)}$ lengkap dengan rincian langkah perhitungannya.

3. **Studi Kasus: Kriptografi Hill Cipher (Modulo 26)**
   - Enkripsi ($c = K \cdot p \bmod 26$) dan dekripsi ($p = K^{-1} \cdot c \bmod 26$) teks alfabet A–Z dengan pemetaan $A=0, B=1, \dots, Z=25$.
   - Validasi matriks kunci otomatis berdasarkan syarat keterbalikan modular $\gcd(\det(K), 26) = 1$.
   - Prapemrosesan teks otomatis (huruf kapital, penghapusan spasi/simbol, dan penambahan karakter *padding* `'X'` jika panjang teks bukan kelipatan ordo kunci).

---

## Teknologi yang Digunakan

- **Bahasa Pemrograman:** Python 3.x
- **Framework Antarmuka Web:** [Streamlit](https://streamlit.io/)
- **Pustaka Standar Python:** `math`, `fractions`, `unittest` / `pytest`

---

## Struktur Direktori

```text
kalkulator-matriks-hill-cipher/
├── app.py                 # Antarmuka web Streamlit (UI & navigasi tab)
├── matrix_ops.py          # Modul perhitungan matriks murni (Determinan, Adjoin, Invers, Cramer)
├── hill_cipher.py         # Modul enkripsi & dekripsi Hill Cipher (Modulo 26)
├── tests/                 # Unit test otomatis untuk verifikasi perhitungan
├── requirements.txt       # Daftar dependensi Python
└── README.md              # Dokumentasi proyek
```

*(Catatan: Sesuaikan nama file jika pada repositori Anda `matrix_ops.py` bernama `matrix_math.py`.)*

---

## Panduan Instalasi dan Menjalankan Aplikasi

### 1. Prasyarat
- **Python 3** sudah terpasang di perangkat (pastikan opsi *"Add Python to PATH"* dicentang saat instalasi di Windows).
- **Git** (opsional, untuk *clone* repositori).

### 2. Unduh Kode Sumber
Clone repositori ini melalui terminal:
```bash
git clone https://github.com/Ryanprmna/kalkulator-matrix.git
cd kalkulator-matrix
```
*(Atau unduh melalui tombol **Code → Download ZIP** di GitHub lalu ekstrak foldernya.)*

### 3. Buat dan Aktifkan *Virtual Environment* (`venv`)
```bash
python -m venv venv
```
Aktifkan `venv`:
- **Windows (Command Prompt):**
  ```bash
  venv\Scripts\activate
  ```
- **Windows (PowerShell):**
  ```powershell
  .\venv\Scripts\Activate.ps1
  ```
- **macOS / Linux:**
  ```bash
  source venv/bin/activate
  ```
Pastikan tanda `(venv)` muncul di awal baris terminal.

### 4. Pasang Dependensi
```bash
pip install -r requirements.txt
```
*(Atau pasang langsung dengan `pip install streamlit`.)*

### 5. Jalankan Aplikasi
```bash
streamlit run app.py
```
Aplikasi akan terbuka secara otomatis di peramban (*browser*), atau dapat diakses secara manual melalui alamat `http://localhost:8501`. Untuk menghentikan aplikasi, tekan `Ctrl + C` di terminal.

### 6. Menjalankan Pengujian Otomatis (*Opsional*)
```bash
pytest
```
*(Atau `python -m unittest discover`.)*

---

## Tim Penyusun

**Mata Kuliah:** Aljabar Linear  
**Dosen Pengampu:** Heri Herwanto, S.Pd., M.Pd.  
**Program Studi:** Teknik Informatika, Fakultas Ilmu Komputer, Universitas Kuningan (2026)

| Nama Anggota | NPM |
| :--- | :--- |
| Ryan Permana | 20250810033 |
| Syahrul Ahkam | 20250810043 |
| Mochamad Zakky Nurrohman | 20250810092 |
| Fathir Al-Fath Insandi | 20250810084 |