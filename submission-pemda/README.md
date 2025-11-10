# ETL Pipeline - Fashion Studio Data

Proyek ETL Pipeline sederhana untuk mengambil, membersihkan, dan menyimpan data produk fashion dari website https://fashion-studio.dicoding.dev/.

## Struktur Proyek

```
submission-pemda/
├── tests/
│   ├── test_extract.py
│   ├── test_transform.py
│   └── test_load.py
├── utils/
│   ├── extract.py
│   ├── transform.py
│   └── load.py
├── main.py
├── requirements.txt
├── google-sheets-api.json
├── products.csv (generated)
└── README.md
```

## Instalasi

1. Clone atau download proyek ini
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Cara Menjalankan

### Menjalankan ETL Pipeline Lengkap
```bash
python main.py
```

### Menjalankan Unit Tests
```bash
# Menjalankan semua tests
python -m pytest tests/ -v

# Menjalankan dengan coverage
python -m pytest tests/ --cov=utils --cov-report=html
```

## Fitur ETL Pipeline

### 1. Extract (Ekstraksi Data)
- Mengambil data dari semua halaman website (1-50)
- Mengekstrak informasi produk:
  - Title (judul produk)
  - Price (harga dalam USD)
  - Rating (nilai rating)
  - Colors (jumlah warna)
  - Size (ukuran)
  - Gender (jenis kelamin)
  - Timestamp (waktu ekstraksi)

### 2. Transform (Transformasi Data)
- Menghapus data duplikat
- Menghapus data dengan nilai null
- Menghapus data invalid (Unknown Product, Price Unavailable)
- Konversi harga USD ke Rupiah (rate: Rp16.000)
- Membersihkan kolom rating menjadi float
- Membersihkan kolom colors menjadi integer
- Mengatur tipe data yang benar

### 3. Load (Penyimpanan Data)
- Menyimpan ke file CSV lokal
- Menyimpan ke Google Sheets (opsional)

## Output Data

Data yang dihasilkan memiliki struktur:
- `title`: string - Nama produk
- `price`: int64 - Harga dalam Rupiah
- `rating`: float64 - Rating produk
- `colors`: int64 - Jumlah pilihan warna
- `size`: string - Ukuran produk
- `gender`: string - Target gender
- `timestamp`: string - Waktu ekstraksi

## Error Handling

Setiap modul dilengkapi dengan penanganan error:
- Logging untuk tracking proses
- Exception handling untuk request errors
- Validasi data input/output
- Graceful failure handling

## Testing

Unit tests mencakup:
- Test coverage minimal 80%
- Testing untuk semua fungsi utama
- Mock testing untuk external dependencies
- Edge case testing

## Konfigurasi Google Sheets

Untuk menggunakan fitur Google Sheets:
1. Pastikan file `google-sheets-api.json` ada
2. Sheet URL sudah diset dengan akses "Anyone with the link" sebagai Editor
3. Service account memiliki permission yang tepat

## Logging

Pipeline menggunakan Python logging untuk monitoring:
- Level INFO untuk progress tracking
- Level ERROR untuk error handling
- Level WARNING untuk situasi yang perlu perhatian

## Persyaratan Sistem

- Python 3.8+
- Internet connection untuk web scraping
- Google Sheets API credentials (opsional)