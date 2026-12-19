# MAKALAH TUGAS BESAR
# SISTEM TEMU BALIK DOKUMEN TEKS BERBAHASA INDONESIA MENGGUNAKAN ALGORITMA NAZIEF & ADRIANI STEMMER DAN VECTOR SPACE MODEL (VSM)

---

**Mata Kuliah**: Sistem Temu Balik Informasi / Data Mining  
**Dosen Pengampu**: Dr. Jasman Pardede, S.Si., M.T.  

**Disusun Oleh Kelompok [Nomor Kelompok]**:
1. `[Nama Anggota 1]` (`[NIM 1]`)
2. `[Nama Anggota 2]` (`[NIM 2]`)
3. `[Nama Anggota 3]` (`[NIM 3]`)
4. `[Nama Anggota 4]` (`[NIM 4]`)

**Program Studi Teknik Informatika**  
**2026**

---

## DAFTAR ISI
1. **BAB I PENDAHULUAN**
   - 1.1 Latar Belakang
   - 1.2 Rumusan Masalah
   - 1.3 Tujuan
   - 1.4 Batasan Masalah
2. **BAB II LANDASAN TEORI & LIBRARY YANG DIGUNAKAN**
   - 2.1 Sistem Temu Balik Informasi (Information Retrieval)
   - 2.2 Tahapan Preprocessing Teks
   - 2.3 Algoritma Nazief & Adriani Stemmer
   - 2.4 Vector Space Model (VSM) dan Cosine Similarity
   - 2.5 Library Python yang Digunakan
3. **BAB III STUDI KASUS DAN PERHITUNGAN MANUAL**
   - 3.1 Studi Kasus 1: Perhitungan Manual Preprocessing & VSM
   - 3.2 Studi Kasus 2: Pengujian pada 6 Dokumen Multi-Format (PDF, DOC, DOCX, TXT)
4. **BAB IV IMPLEMENTASI DAN PENJELASAN LISTING CODE**
   - 4.1 Arsitektur dan Struktur Proyek
   - 4.2 Penjelasan Listing Code (`document_reader.py`, `nazief_adriani.py`, `preprocessor.py`, `vsm.py`, `app.py`)
   - 4.3 Antarmuka Pengguna (User Interface)
5. **BAB V PENUTUP**
   - 5.1 Kesimpulan
   - 5.2 Saran
6. **DAFTAR PUSTAKA**

---

## BAB I PENDAHULUAN

### 1.1 Latar Belakang
Perkembangan dokumen digital berbahasa Indonesia dalam berbagai format seperti `.pdf`, `.doc`, `.docx`, dan `.txt` menuntut adanya **Sistem Temu Balik Informasi (Information Retrieval System)** yang mampu menemukan kembali dokumen yang paling relevan terhadap kebutuhan informasi pengguna (*query*).

Dalam Bahasa Indonesia, satu kata dasar dapat memiliki banyak variasi morfologis akibat imbuhan awalan (*prefiks*), akhiran (*sufiks*), partikel, dan kata ganti milik (contoh: *kecil* -> *memperkecil*, *hitung* -> *perhitungan*, *ajar* -> *pembelajaran*). Pada tugas besar ini, kelompok kami membangun aplikasi Temu Balik Dokumen teks berbahasa Indonesia berbasis web dengan menggunakan **Algoritma Nazief & Adriani Stemmer** (berbasis kamus kata dasar) pada tahap *stemming* serta **Vector Space Model (VSM)** dengan ukuran kemiripan **Cosine Similarity** pada tahap perangkingan dokumen.

### 1.2 Rumusan Masalah
1. Bagaimana membaca dan mengekstrak teks dari dokumen berbahasa Indonesia ber-ekstensi `.pdf`, `.doc`, `.docx`, dan `.txt` dalam suatu direktori?
2. Bagaimana menerapkan tahapan *preprocessing* (Case Folding, Tokenizing, Filtering/Stopword Removal, dan Stemming Nazief & Adriani) untuk menghasilkan daftar kata dasar beserta jumlah kemunculannya?
3. Bagaimana menghitung tingkat kemiripan antara *query* pengguna dengan setiap dokumen menggunakan Vector Space Model (Cosine Similarity) serta menampilkan peringkat dokumen yang paling relevan?

### 1.3 Tujuan
1. Membangun aplikasi web Temu Balik Dokumen berbahasa Indonesia yang mendukung file `.pdf`, `.doc`, `.docx`, dan `.txt`.
2. Menampilkan proses *preprocessing* secara transparan, termasuk kata dasar, frekuensi kata dasar, dan jejak pemotongan imbuhan Algoritma Nazief & Adriani.
3. Menampilkan matriks pembobotan term dan rincian perhitungan matematis Cosine Similarity pada Vector Space Model.

### 1.4 Batasan Masalah
- Dokumen yang diproses berupa teks berbahasa Indonesia dengan ekstensi `.txt`, `.pdf`, `.doc`, dan `.docx`.
- Algoritma stemming yang digunakan adalah **Algoritma Nazief & Adriani Stemmer** dengan kamus 29.932 kata dasar Bahasa Indonesia.
- Metode temu balik yang digunakan adalah **Vector Space Model (VSM)** dengan ukuran kemiripan **Cosine Similarity**.

---

## BAB II LANDASAN TEORI & LIBRARY YANG DIGUNAKAN

### 2.1 Sistem Temu Balik Informasi (Information Retrieval)
Sistem Temu Balik Informasi (*Information Retrieval / IR*) berfungsi menemukan kembali dokumen yang relevan terhadap kebutuhan informasi pengguna (*query*) dari sekumpulan koleksi dokumen. Alur kerjanya meliputi:
1. **Indexing** (*Text Operations*): Mengubah dokumen mentah menjadi indeks kata dasar (*terms index*) melalui *preprocessing*.
2. **Searching & Matching**: Memproses *query* pengguna dengan operasi teks yang sama dan mencocokkannya terhadap indeks koleksi.
3. **Ranking**: Menghitung nilai kemiripan (*similarity*) antara *query* dan setiap dokumen lalu mengurutkannya dari skor tertinggi.

### 2.2 Tahapan Preprocessing Teks
1. **Case Folding**: Mengubah seluruh huruf kapital menjadi huruf kecil (*lowercase*) serta menghapus tanda baca, angka, dan karakter non-alfabet.
2. **Tokenizing**: Memecah kalimat menjadi potongan kata (*token*) berdasarkan pemisah spasi.
3. **Filtering (Stopword Removal)**: Menghapus kata-kata umum yang tidak deskriptif (*stoplist*), seperti: *yang, di, ke, dari, dan, atau, adalah, tetapi, dengan*.
4. **Stemming**: Mengembalikan kata berimbuhan ke bentuk kata dasarnya (*root word*) menggunakan Algoritma Nazief & Adriani.

### 2.3 Algoritma Nazief & Adriani Stemmer
Algoritma Nazief & Adriani merupakan algoritma stemming Bahasa Indonesia hasil penelitian internal Universitas Indonesia (1996) yang memiliki tingkat presisi lebih tinggi dibanding algoritma tanpa kamus (seperti Porter) karena setiap tahapan pemotongan imbuhan selalu divalidasi terhadap **kamus kata dasar**.

**Langkah-langkah Algoritma Nazief & Adriani (sesuai Slide 26-29 Materi Kuliah):**
1. **Pencarian di Kamus**: Kata dicari di dalam kamus kata dasar (`29.932` kata). Jika ditemukan, kata dianggap sudah berupa kata dasar dan algoritma berhenti.
2. **Penghapusan Partikel (*Inflectional Particle*)**: Jika belum ditemukan, periksa partikel `-lah`, `-kah`, `-tah`, `-pun`. Jika ada, hapus lalu cek kembali ke kamus.
3. **Penghapusan Kata Ganti Milik (*Possessive Pronoun*)**: Periksa akhiran `-ku`, `-mu`, `-nya`. Jika ada, hapus lalu cek ke kamus.
4. **Penghapusan Akhiran (*Derivational Suffix*)**: Periksa akhiran `-i`, `-kan`, `-an`. Jika ada, hapus lalu cek ke kamus (dengan ketelitian khusus pada akhiran `-kan` vs `-an` bila huruf `k` merupakan bagian kata dasar).
5. **Penghapusan Awalan (*Derivational Prefix*)**: Periksa awalan `di-`, `ke-`, `se-`, `me-` (`meng-`, `meny-`, `men-`, `mem-`, `me-`), `pe-` (`peng-`, `peny-`, `pen-`, `pem-`, `per-`, `pel-`, `pe-`), `be-` (`ber-`, `bel-`, `be-`), `te-` (`ter-`, `te-`) secara berulang (*multi-prefix* hingga 3 kali). Tahap ini memperhatikan:
   - **Peluluhan konsonan awal**: `meng-` + V -> `k`, `meny-` + V -> `s`, `men-` + V -> `t`, `mem-` + V -> `p` (demikian pula untuk `peng-`, `peny-`, `pen-`, `pem-`).
   - **Aturan kombinasi prefiks-sufiks terlarang**: `(be-, -i)`, `(di-, -an)`, `(ke-, -i/-kan)`, `(me-, -an)`, `(se-, -i/-kan)`, `(te-, -an)`.
6. **Backtrack & Pengembalian Kata Dasar**: Jika kombinasi hapus sufiks + prefiks belum ditemukan di kamus, sistem mencoba mengembalikan sufiks dan hanya memotong prefiks (misalnya pada *membela* -> *bela*, *memperkecil* -> *kecil*). Jika seluruh langkah selesai namun kata tetap tidak ditemukan di kamus, algoritma mengembalikan kata asalnya.

**Kelebihan & Kelemahan (Slide 25):**
- *Kelebihan*: Memperhatikan partikel dan aturan morfologi Bahasa Indonesia secara rinci; tingkat presisi/keakuratan lebih tinggi dibanding Porter.
- *Kelemahan*: Bergantung pada kelengkapan kamus kata dasar dan membutuhkan pencarian kamus pada setiap langkah (diatasi dalam program menggunakan struktur data `frozenset` berkecepatan $O(1)$).

### 2.4 Vector Space Model (VSM) dan Cosine Similarity
Vector Space Model (VSM) merepresentasikan setiap dokumen ($d_j$) dan *query* ($q$) sebagai vektor dalam ruang berdimensi-$t$ ($t$ = jumlah *term* unik). Kemiripan antara vektor dokumen $\vec{d_j}$ dan vektor *query* $\vec{q}$ dihitung dengan **Cosine Similarity**:

$$\text{CosSim}(\vec{d_j}, \vec{q}) = \frac{\vec{d_j} \cdot \vec{q}}{|\vec{d_j}| \cdot |\vec{q}|} = \frac{\sum_{i=1}^{t} (w_{ij} \cdot w_{iq})}{\sqrt{\sum_{i=1}^{t} w_{ij}^2} \cdot \sqrt{\sum_{i=1}^{t} w_{iq}^2}}$$

Nilai Cosine Similarity berada pada rentang $[0, 1]$; semakin mendekati $1$, dokumen semakin relevan terhadap *query*.

### 2.5 Library Python yang Digunakan
| No | Library | Kategori | Fungsi dalam Aplikasi |
|----|---------|----------|-----------------------|
| 1 | `Flask` | Web Framework | Menjalankan server web dan REST API (`/api/files`, `/api/document`, `/api/search`, `/api/stem-word`, dll.). |
| 2 | `pypdf` | Pembaca PDF | Mengekstrak teks dari seluruh halaman file `.pdf`. |
| 3 | `python-docx` | Pembaca DOCX | Membaca paragraf dan tabel dari file `.docx` (dan menghasilkan laporan `.docx`). |
| 4 | `olefile` & `pywin32` | Pembaca DOC | Mendukung pembacaan dokumen `.doc` (RTF, biner OLE2 Word 97-2003 melalui Word COM Windows maupun fallback). |
| 5 | `re` | Standard Library | Melakukan *case folding* (pembersihan karakter non-alfabet) dan pembersihan tag RTF. |
| 6 | `collections.Counter` | Standard Library | Menghitung frekuensi kemunculan (*Term Frequency*) setiap kata dasar. |
| 7 | `math` | Standard Library | Menghitung akar kuadrat (`math.sqrt`) untuk panjang vektor Euclidean dan `math.log10` untuk IDF. |
| 8 | `pathlib` | Standard Library | Mengelola path direktori, memindai isi folder, dan memuat kamus `kata_dasar.txt`. |
| 9 | `fpdf2` | Generator PDF | Membuat contoh dokumen `.pdf` berbahasa Indonesia untuk dataset pengujian. |

---

## BAB III STUDI KASUS DAN PERHITUNGAN MANUAL

### 3.1 Studi Kasus 1: Perhitungan Manual Preprocessing & VSM
Mengacu pada contoh kasus pada materi kuliah (*Dr. Jasman Pardede, S.Si., M.T.*):
- **D1**: `"Penyebab Kecelakaan itu disebabkan oleh kecelakaan kecelakaan celaka"`
- **D2**: `"Kecelakaan Sukhoi disebabkan oleh kecelakaan antar kecelakaan Sukhoi sukhoi"`
- **Query (Q)**: `"Penyebab Kecelakaan Sukhoi"`

#### A. Tahap Preprocessing
1. **Case Folding & Tokenizing**:
   - D1: `[penyebab, kecelakaan, itu, disebabkan, oleh, kecelakaan, kecelakaan, celaka]`
   - D2: `[kecelakaan, sukhoi, disebabkan, oleh, kecelakaan, antar, kecelakaan, sukhoi, sukhoi]`
   - Q : `[penyebab, kecelakaan, sukhoi]`
2. **Filtering (Stopword Removal)** (menghapus `itu`, `oleh`, `antar`):
   - D1: `[penyebab, kecelakaan, disebabkan, kecelakaan, kecelakaan, celaka]`
   - D2: `[kecelakaan, sukhoi, disebabkan, kecelakaan, kecelakaan, sukhoi, sukhoi]`
   - Q : `[penyebab, kecelakaan, sukhoi]`
3. **Stemming (Algoritma Nazief & Adriani)**:
   - `penyebab` -> tidak di kamus -> hapus awalan `peny- + V -> s` -> `sebab` (ditemukan di kamus!)
   - `kecelakaan` -> tidak di kamus -> hapus akhiran `-an` -> `kecelaka` -> hapus awalan `ke-` -> `celaka` (ditemukan di kamus!)
   - `disebabkan` -> tidak di kamus -> hapus akhiran `-kan` -> `disebab` -> hapus awalan `di-` -> `sebab` (ditemukan di kamus!)
   - `celaka` -> langsung ditemukan di kamus pada Langkah 1 -> `celaka`
   - `sukhoi` -> tidak ditemukan di kamus -> dikembalikan utuh `sukhoi`

#### B. Matriks Bobot Term (TF)
| Dokumen | sebab ($T_1$) | celaka ($T_2$) | sukhoi ($T_3$) | Panjang Vektor $\|d\|$ |
|---------|---------------|----------------|----------------|------------------------|
| **D1**  | 2             | 4              | 0              | $\sqrt{2^2 + 4^2 + 0^2} = \sqrt{20} = 4.4721$ |
| **D2**  | 1             | 3              | 3              | $\sqrt{1^2 + 3^2 + 3^2} = \sqrt{19} = 4.3589$ |
| **Q**   | 1             | 1              | 1              | $\sqrt{1^2 + 1^2 + 1^2} = \sqrt{3} = 1.7321$ |

#### C. Perhitungan Cosine Similarity
- **Dokumen 1 (D1)**:
  $$\text{CosSim}(D_1, Q) = \frac{(2 \times 1) + (4 \times 1) + (0 \times 1)}{\sqrt{20} \cdot \sqrt{3}} = \frac{6}{\sqrt{60}} = 0.7746$$
- **Dokumen 2 (D2)**:
  $$\text{CosSim}(D_2, Q) = \frac{(1 \times 1) + (3 \times 1) + (3 \times 1)}{\sqrt{19} \cdot \sqrt{3}} = \frac{7}{\sqrt{57}} = 0.9272$$

**Hasil Peringkat**: **D2 (0.9272)** menempati peringkat 1 (paling relevan), diikuti **D1 (0.7746)**. Hasil ini identik 100% dengan keluaran program pada `tests/verify_app.py`.

---

### 3.2 Studi Kasus 2: Pengujian Dataset 6 Dokumen Multi-Format
Pada folder `documents/` terdapat 6 dokumen berbahasa Indonesia lintas format:
- **D1**: `doc1_kecerdasan_buatan.txt` (74 kata)
- **D2**: `doc2_pembelajaran_mesin.pdf` (75 kata)
- **D3**: `doc3_temu_balik_informasi.docx` (83 kata)
- **D4**: `doc4_pengolahan_bahasa_alami.doc` (81 kata)
- **D5**: `doc5_penambangan_data.pdf` (72 kata)
- **D6**: `doc6_sistem_rekomendasi.txt` (69 kata)

**Query Uji**: `"algoritma stemming temu balik dokumen"`
- Hasil Preprocessing Query (setelah stopword `balik` dihapus): `[algoritma, stemming, temu, dokumen]`
- Panjang Vektor Query: $|q| = \sqrt{1^2 + 1^2 + 1^2 + 1^2} = \sqrt{4} = 2.0000$

**Hasil Perhitungan VSM (Mode TF) dari Aplikasi**:

| Rank | Doc ID | Nama File | Format | Dot Product ($d \cdot q$) | $\|d_j\|$ | $\|q\|$ | CosSim($d_j, q$) | Status |
|------|--------|-----------|--------|---------------------------|-----------|---------|------------------|--------|
| #1 | **D3** | `doc3_temu_balik_informasi.docx` | DOCX | 10.0000 | 9.9499 | 2.0000 | **0.502519** | Relevan |
| #2 | **D4** | `doc4_pengolahan_bahasa_alami.doc` | DOC | 4.0000 | 11.0000 | 2.0000 | **0.181818** | Relevan |
| #3 | **D6** | `doc6_sistem_rekomendasi.txt` | TXT | 2.0000 | 8.8882 | 2.0000 | **0.112509** | Relevan |
| #4 | **D2** | `doc2_pembelajaran_mesin.pdf` | PDF | 1.0000 | 11.3137 | 2.0000 | **0.044194** | Relevan |
| #5 | **D5** | `doc5_penambangan_data.pdf` | PDF | 1.0000 | 11.3578 | 2.0000 | **0.044023** | Relevan |
| #6 | **D1** | `doc1_kecerdasan_buatan.txt` | TXT | 0.0000 | 9.6954 | 2.0000 | **0.000000** | Tidak Relevan |

Terlihat bahwa **D3** (`doc3_temu_balik_informasi.docx`) memperoleh nilai kemiripan tertinggi (`0.502519`) karena memuat seluruh kata kunci query (`algoritma`, `stemming`, `temu`, `dokumen`), diikuti **D4** (`0.181818`) yang membahas *algoritma stemming* dan *dokumen teks*.

---

## BAB IV IMPLEMENTASI DAN PENJELASAN LISTING CODE

### 4.1 Arsitektur dan Struktur Proyek
Aplikasi memisahkan modul *Information Retrieval* (`ir_engine/`) dari lapisan antarmuka web (`app.py`, `templates/`, `static/`):
- `ir_engine/document_reader.py`: Membaca file `.txt`, `.pdf`, `.doc`, `.docx` dan mendaftar isi direktori.
- `ir_engine/stopwords_id.py`: Menyimpan himpunan stopword Bahasa Indonesia (`frozenset`).
- `ir_engine/nazief_adriani.py` + `ir_engine/data/kata_dasar.txt`: Implementasi 6 langkah Algoritma Nazief & Adriani berbasis kamus 29.932 kata dasar dengan jejak (*trace*) langkah.
- `ir_engine/preprocessor.py`: Menjalankan Case Folding, Tokenizing, Filtering, Stemming, serta menghitung frekuensi kata dasar.
- `ir_engine/vsm.py`: Membangun matriks bobot term dan menghitung Cosine Similarity.
- `app.py`: Server Flask yang menyediakan REST API JSON untuk frontend.

### 4.2 Penjelasan Listing Code

#### 1. Pembacaan Multi-Format Dokumen (`ir_engine/document_reader.py`)
```python
@classmethod
def read_file(cls, filepath: str) -> str:
    ext = Path(filepath).suffix.lower()
    if ext == ".txt":
        return cls._read_txt(filepath)
    if ext == ".pdf":
        return cls._read_pdf(filepath)
    if ext == ".docx":
        return cls._read_docx(filepath)
    if ext == ".doc":
        return cls._read_doc(filepath)
    raise ValueError(f"Format file tidak didukung: {ext}")
```
**Penjelasan**: Method `read_file()` mendeteksi ekstensi file menggunakan `pathlib.Path.suffix.lower()`. File `.pdf` dibaca dengan `pypdf.PdfReader`, `.docx` dengan `python-docx`, dan `.doc` melalui `_read_doc()` yang otomatis mengenali format RTF, OOXML, maupun biner OLE2 Word 97-2003 (via Word COM `pywin32` atau fallback `olefile`).

#### 2. Algoritma Nazief & Adriani Stemmer (`ir_engine/nazief_adriani.py`)
```python
def stem_with_trace(self, word: str) -> StemResult:
    clean_word = re.sub(r"[^a-z]", "", word.lower())
    if self.in_dictionary(clean_word):
        return StemResult(clean_word, clean_word, found_in_dict=True, steps=[])

    # Langkah 2: Hapus Partikel (-lah, -kah, -tah, -pun) -> cek kamus
    # Langkah 3: Hapus Kata Ganti Milik (-ku, -mu, -nya) -> cek kamus
    # Langkah 4: Hapus Akhiran (-kan, -an, -i) -> cek kamus
    # Langkah 5: Hapus Awalan (di-, ke-, se-, me-, pe-, be-, te-) rekursif
    #            dengan aturan peluluhan (k, p, t, s) dan kombinasi prefiks-sufiks
    # Langkah 6: Backtrack prefiks tanpa hapus akhiran; jika gagal -> kembalikan kata asli
```
**Penjelasan**: Kamus `kata_dasar.txt` (29.932 kata) dimuat ke dalam `frozenset` sehingga pengecekan `self.in_dictionary()` berjalan dalam waktu konstan $O(1)$. Setiap tahap pemotongan partikel, kata ganti milik, akhiran, dan awalan (termasuk peluluhan `men- + V -> t`, `mem- + V -> p`, `meng- + V -> k`, `meny- + V -> s`) langsung divalidasi ke kamus dan dicatat ke list `steps` agar dapat dilihat pada antarmuka web.

#### 3. Pipeline Preprocessing & Frekuensi Kata Dasar (`ir_engine/preprocessor.py`)
```python
def process(self, text: str) -> PreprocessingResult:
    case_folded = self.case_folding(text)
    tokens = self.tokenizing(case_folded)
    filtered_tokens, removed_stopwords = self.filtering(tokens)
    stemmed_tokens, stemming_details = self.stemming(filtered_tokens)
    tf_counter = Counter(stemmed_tokens)
```
**Penjelasan**: Method `process()` mengalirkan teks mentah melalui 4 tahap berurutan lalu menghitung frekuensi kemunculan tiap kata dasar menggunakan `collections.Counter`.

#### 4. Perhitungan Vector Space Model & Cosine Similarity (`ir_engine/vsm.py`)
```python
dot_product = sum(weights[t] * query_weights[t] for t in vocabulary)
doc_norm = math.sqrt(sum(w * w for w in weights.values()))
denominator = doc_norm * query_norm
similarity = (dot_product / denominator) if denominator > 0 else 0.0
```
**Penjelasan**: Setelah semua dokumen dan *query* dipreproses, sistem menyusun *vocabulary*, membentuk vektor bobot (TF standar atau TF-IDF), menghitung *dot product*, panjang vektor Euclidean $|\vec{d_j}|$ dan $|\vec{q}|$, serta Cosine Similarity, lalu mengurutkan dokumen dari skor tertinggi.

#### 5. Server Web & Antarmuka Pengguna (`app.py`, `templates/index.html`, `static/`)
Endpoint utama Flask: `GET /`, `GET /api/files`, `GET /api/document`, `POST /api/upload`, `GET /api/all-roots`, `POST /api/stem-word`, dan `POST /api/search`. Antarmuka web dirancang bergaya editorial arsip (*Archival Editorial*) dengan dukungan **Tema Terang / Gelap**, navigasi keyboard penuh, dan 4 tab utama:
1. **01 Direktori & Baca Dokumen**
2. **02 Preprocessing & Kata Dasar**
3. **03 Hasil Stemming (Nazief & Adriani)** beserta penguji kata interaktif
4. **04 Temu Balik Dokumen (VSM)** lengkap dengan matriks term dan rincian rumus

---

## BAB V PENUTUP

### 5.1 Kesimpulan
1. Aplikasi Temu Balik Dokumen teks berbahasa Indonesia berhasil dibangun menggunakan Python (Flask) dan mampu membaca dokumen berformat `.pdf`, `.doc`, `.docx`, serta `.txt` pada suatu direktori.
2. Implementasi **Algoritma Nazief & Adriani Stemmer** berbasis kamus 29.932 kata dasar lulus 100% (26/26) pada seluruh contoh kata berimbuhan dari materi kuliah (termasuk peluluhan konsonan dan *multi-prefix* seperti `memperkecil -> kecil`, `perhitungan -> hitung`, `penambangan -> tambang`, `pembelajaran -> ajar`).
3. Implementasi **Vector Space Model (Cosine Similarity)** menghasilkan skor yang identik 100% dengan studi kasus manual (`D1 = 0.7746`, `D2 = 0.9272`) serta mampu merangking dokumen multi-format secara akurat.

### 5.2 Saran
1. Kamus kata dasar dapat diperluas dengan fitur penambahan istilah domain khusus (misalnya istilah medis atau hukum) langsung dari antarmuka web.
2. Daftar stopword dapat dilengkapi opsi kustomisasi per koleksi dokumen agar pengguna dapat menyesuaikan kata yang disaring.

---

## DAFTAR PUSTAKA
1. Nazief, B., & Adriani, M. (1996). *Confix-Stripping: Approach to Stemming Algorithm for Bahasa Indonesia*. Internal Publication, Fakultas Ilmu Komputer, Universitas Indonesia.
2. Baeza-Yates, R., & Ribeiro-Neto, B. (2011). *Modern Information Retrieval: The Concepts and Technology behind Search* (2nd ed.). Addison-Wesley.
3. Manning, C. D., Raghavan, P., & Schütze, H. (2008). *Introduction to Information Retrieval*. Cambridge University Press.
4. Pardede, J. *Materi Kuliah: Information Retrieval Model, Preprocessing Dokumen Text, dan Temu Balik Dokumen VSM & GVSM*.
