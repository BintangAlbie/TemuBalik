# Aplikasi Temu Balik Dokumen Bahasa Indonesia

**Algoritma Stemming**: Algoritma Nazief & Adriani Stemmer (berbasis kamus 29.932 kata dasar Bahasa Indonesia)  
**Metode Temu Balik**: Vector Space Model (VSM) dengan Cosine Similarity  
**Antarmuka**: Web Application berbasis Python (Flask) + HTML/CSS/JavaScript (desain Archival Editorial dengan mode Terang/Gelap)

---

## Fitur Utama (Sesuai Ketentuan Tugas Besar)

1. **Membaca Satu Dokumen Tertentu**: Mendukung format `.pdf`, `.doc`, `.docx`, dan `.txt` berbahasa Indonesia.
2. **Menampilkan Daftar File dalam Direktori/Folder**: Menampilkan seluruh file yang didukung beserta format, ukuran, jumlah kata, serta fitur unggah file baru.
3. **Preprocessing Teks Lengkap**:
   - **Case Folding** (huruf kecil & pembersihan tanda baca/angka)
   - **Tokenizing** (pemecahan kalimat menjadi token)
   - **Filtering / Stopword Removal** (penghapusan kata tidak penting berdasarkan stoplist Bahasa Indonesia)
   - **Stemming** (Algoritma Nazief & Adriani berbasis kamus kata dasar)
4. **Kata Dasar & Jumlah Kata Dasar**: Menampilkan daftar kata dasar dan frekuensi kemunculannya (TF) per dokumen maupun ringkasan seluruh dokumen di folder.
5. **Detail Hasil Stemming**: Menampilkan tabel kata sebelum stemming -> kata dasar beserta jejak langkah Nazief & Adriani, ditambah fitur uji stemming interaktif.
6. **Perhitungan Kemiripan Query dengan Dokumen (VSM)**: Menampilkan hasil preprocessing query, peringkat relevansi (Cosine Similarity), rincian matematis (Dot Product, $|d_j|$, $|q|$), dan matriks bobot term-dokumen & query (mendukung bobot TF standar maupun pembanding TF-IDF).

---

## Struktur Proyek

```text
Datming/
├── app.py                              # Server Web Flask & REST API
├── requirements.txt                    # Dependensi Python
├── DESIGN.md                           # Arah desain antarmuka (anti-slop)
├── README.md                           # Dokumentasi ini
├── ir_engine/
│   ├── __init__.py
│   ├── data/kata_dasar.txt             # Kamus 29.932 kata dasar Bahasa Indonesia
│   ├── document_reader.py              # Pembaca .txt, .pdf, .doc, .docx & list direktori
│   ├── stopwords_id.py                 # Daftar stopword Bahasa Indonesia
│   ├── nazief_adriani.py               # Algoritma Nazief & Adriani Stemmer
│   ├── preprocessor.py                 # Pipeline Case Folding, Tokenizing, Filtering, Stemming
│   └── vsm.py                          # Vector Space Model (Cosine Similarity)
├── templates/
│   └── index.html                      # Halaman Web App
├── static/
│   ├── css/style.css                   # Styling antarmuka (Terang/Gelap)
│   └── js/app.js                       # Logika interaktif frontend
├── documents/                          # 6 contoh dokumen (.txt, .pdf, .docx, .doc)
├── scripts/
│   ├── generate_sample_docs.py         # Pembuat contoh dataset dokumen
│   └── generate_report_docx.py         # Pembuat makalah format .docx
├── tests/
│   └── verify_app.py                   # Pengujian otomatis Nazief & Adriani, VSM, & API
└── laporan/
    ├── Makalah_Temu_Balik_Dokumen_Nazief_Adriani_VSM.md
    └── Makalah_Temu_Balik_Dokumen_Nazief_Adriani_VSM.docx
```

---

## Cara Menjalankan Aplikasi

1. **Instalasi Dependensi**:
   ```bash
   pip install -r requirements.txt
   ```
2. **Jalankan Server Aplikasi**:
   ```bash
   python app.py
   ```
3. **Buka di Browser**:
   Akses `http://127.0.0.1:5000`

4. **Menjalankan Pengujian Otomatis** (opsional):
   ```bash
   python tests/verify_app.py
   ```
