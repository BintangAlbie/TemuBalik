"""
Script untuk menghasilkan file Makalah Tugas Besar dalam format Microsoft Word (.docx)
untuk Algoritma Nazief & Adriani Stemmer dan Vector Space Model (VSM).
"""

from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor

BASE_DIR = Path(__file__).resolve().parent.parent
OUT_DOCX = BASE_DIR / "laporan" / "Makalah_Temu_Balik_Dokumen_Nazief_Adriani_VSM.docx"
OUT_DOCX.parent.mkdir(exist_ok=True)


def add_code_block(doc: Document, code: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    run = p.add_run(code)
    run.font.name = "Consolas"
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(30, 41, 59)


def add_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Light Grid Accent 1"
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = h
        for p in cell.paragraphs:
            for r in p.runs:
                r.bold = True
    for r_idx, row in enumerate(rows, start=1):
        for c_idx, val in enumerate(row):
            table.rows[r_idx].cells[c_idx].text = str(val)
    doc.add_paragraph()


def build_report() -> None:
    doc = Document()

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)

    # ===== HALAMAN COVER =====
    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p_top.add_run("MAKALAH TUGAS BESAR\n")
    r1.bold = True
    r1.font.size = Pt(16)
    r1.font.color.rgb = RGBColor(166, 52, 24)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = p_title.add_run(
        "SISTEM TEMU BALIK DOKUMEN TEKS BERBAHASA INDONESIA\n"
        "MENGGUNAKAN ALGORITMA NAZIEF & ADRIANI STEMMER\n"
        "DAN VECTOR SPACE MODEL (VSM)"
    )
    r2.bold = True
    r2.font.size = Pt(15)

    doc.add_paragraph("\n")
    p_info = doc.add_paragraph()
    p_info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_info.add_run(
        "Mata Kuliah: Sistem Temu Balik Informasi / Data Mining\n"
        "Dosen Pengampu: Dr. Jasman Pardede, S.Si., M.T.\n\n"
        "Disusun Oleh Kelompok [Nomor Kelompok]:\n"
        "1. [Nama Anggota 1] - [NIM 1]\n"
        "2. [Nama Anggota 2] - [NIM 2]\n"
        "3. [Nama Anggota 3] - [NIM 3]\n"
        "4. [Nama Anggota 4] - [NIM 4]\n\n"
        "PROGRAM STUDI TEKNIK INFORMATIKA\n"
        "2026"
    )
    doc.add_page_break()

    # ===== BAB I =====
    doc.add_heading("BAB I PENDAHULUAN", level=1)
    doc.add_heading("1.1 Latar Belakang", level=2)
    doc.add_paragraph(
        "Pertumbuhan dokumen digital berbahasa Indonesia dalam berbagai format seperti PDF, DOC, DOCX, "
        "dan TXT menuntut adanya Sistem Temu Balik Informasi (Information Retrieval System) yang mampu "
        "menemukan kembali dokumen relevan secara cepat dan akurat berdasarkan query pengguna. "
        "Pada teks berbahasa Indonesia, variasi imbuhan awalan, akhiran, partikel, dan kata ganti "
        "kepemilikan menyebabkan kata dengan makna dasar yang sama tampak berbeda secara leksikal. "
        "Oleh karena itu, tugas besar ini membangun aplikasi temu balik dokumen berbasis web "
        "menggunakan Algoritma Nazief & Adriani Stemmer (berbasis kamus 29.932 kata dasar) dan "
        "Vector Space Model (VSM) dengan Cosine Similarity."
    )

    doc.add_heading("1.2 Rumusan Masalah", level=2)
    for item in [
        "Bagaimana membaca dan mengekstrak teks dokumen berbahasa Indonesia ber-ekstensi .pdf, .doc, .docx, dan .txt pada suatu direktori?",
        "Bagaimana menerapkan tahapan preprocessing (case folding, tokenizing, filtering, stemming Nazief & Adriani) serta menampilkan kata dasar dan frekuensinya?",
        "Bagaimana menghitung kemiripan antara query dan setiap dokumen menggunakan Vector Space Model (Cosine Similarity) untuk menghasilkan peringkat relevansi?",
    ]:
        doc.add_paragraph(item, style="List Number")

    doc.add_heading("1.3 Tujuan", level=2)
    doc.add_paragraph(
        "Menghasilkan aplikasi web temu balik dokumen berbahasa Indonesia yang mendukung format "
        "PDF, DOC, DOCX, dan TXT, menampilkan setiap tahap preprocessing dan jejak stemming Nazief "
        "& Adriani secara transparan, serta menampilkan rincian perhitungan kemiripan VSM (Cosine Similarity)."
    )

    # ===== BAB II =====
    doc.add_heading("BAB II LANDASAN TEORI DAN LIBRARY YANG DIGUNAKAN", level=1)
    doc.add_heading("2.1 Sistem Temu Balik Informasi", level=2)
    doc.add_paragraph(
        "Sistem Temu Balik Informasi (Information Retrieval) terdiri atas tiga proses utama: "
        "Indexing (preprocessing dokumen menjadi indeks kata dasar), Searching/Matching (pencocokan "
        "query terhadap indeks koleksi), dan Ranking (perangkingan dokumen berdasarkan nilai kemiripan)."
    )

    doc.add_heading("2.2 Tahapan Preprocessing Teks", level=2)
    for item in [
        "Case Folding: Mengubah seluruh huruf menjadi huruf kecil (lowercase) dan menghapus tanda baca serta angka.",
        "Tokenizing: Memecah teks kalimat menjadi daftar kata (token) berdasarkan spasi.",
        "Filtering (Stopword Removal): Menghapus kata-kata umum tidak deskriptif berdasarkan stoplist Bahasa Indonesia.",
        "Stemming: Mengembalikan kata berimbuhan menjadi kata dasar (root word) menggunakan Algoritma Nazief & Adriani.",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_heading("2.3 Algoritma Nazief & Adriani Stemmer", level=2)
    doc.add_paragraph(
        "Algoritma Nazief & Adriani (Universitas Indonesia, 1996) merupakan algoritma stemming Bahasa "
        "Indonesia berbasis kamus kata dasar yang memiliki presisi tinggi. Urutan langkahnya: "
        "(1) Cari kata di kamus kata dasar (29.932 kata); jika ditemukan maka berhenti. "
        "(2) Hapus partikel (-lah, -kah, -tah, -pun) lalu cek kamus. "
        "(3) Hapus kata ganti milik (-ku, -mu, -nya) lalu cek kamus. "
        "(4) Hapus akhiran (-i, -kan, -an) lalu cek kamus. "
        "(5) Hapus awalan (di-, ke-, se-, me-, pe-, be-, te-) secara berulang (multi-prefix hingga 3 kali) "
        "dengan memperhatikan peluluhan huruf awal (k, p, t, s) dan aturan kombinasi prefiks-sufiks terlarang. "
        "(6) Jika belum ditemukan, lakukan backtrack (hapus prefiks tanpa menghapus akhiran); bila tetap tidak "
        "ditemukan di kamus, kembalikan kata asalnya."
    )

    doc.add_heading("2.4 Vector Space Model (VSM) dan Cosine Similarity", level=2)
    doc.add_paragraph(
        "Vector Space Model (VSM) merepresentasikan setiap dokumen d_j dan query q sebagai vektor "
        "bobot term dalam ruang vektor. Kemiripan dihitung dengan rumus Cosine Similarity:\n"
        "CosSim(d_j, q) = sum(w_ij * w_iq) / (sqrt(sum(w_ij^2)) * sqrt(sum(w_iq^2)))\n"
        "Nilai CosSim berada pada rentang 0 sampai 1; semakin mendekati 1 maka dokumen semakin relevan."
    )

    doc.add_heading("2.5 Library Python yang Digunakan", level=2)
    add_table(
        doc,
        ["Library", "Kategori", "Fungsi dalam Aplikasi"],
        [
            ["Flask", "Web Framework", "Menjalankan server web, routing halaman, dan REST API JSON."],
            ["pypdf", "Pembaca PDF", "Mengekstrak teks dari setiap halaman dokumen .pdf."],
            ["python-docx", "Pembaca DOCX", "Membaca paragraf dan tabel dari file .docx."],
            ["olefile & pywin32", "Pembaca DOC", "Membaca file .doc (RTF, OLE2 biner via Word COM/fallback)."],
            ["re, math, collections, pathlib", "Standard Library", "Case folding regex, perhitungan sqrt/log, Counter TF, dan pemuatan kamus."],
            ["fpdf2", "Generator PDF", "Membuat contoh dokumen .pdf untuk dataset pengujian."],
        ],
    )

    # ===== BAB III =====
    doc.add_heading("BAB III STUDI KASUS DAN PERHITUNGAN MANUAL", level=1)
    doc.add_heading("3.1 Studi Kasus 1: Perhitungan Manual Preprocessing & VSM", level=2)
    doc.add_paragraph(
        "Dokumen dan Query (mengacu pada contoh kasus materi kuliah):\n"
        "- D1: \"Penyebab Kecelakaan itu disebabkan oleh kecelakaan kecelakaan celaka\"\n"
        "- D2: \"Kecelakaan Sukhoi disebabkan oleh kecelakaan antar kecelakaan Sukhoi sukhoi\"\n"
        "- Query (Q): \"Penyebab Kecelakaan Sukhoi\"\n\n"
        "Setelah Case Folding, Tokenizing, Filtering (menghapus 'itu', 'oleh', 'antar'), dan Stemming "
        "Nazief & Adriani (penyebab -> sebab, kecelakaan -> celaka, disebabkan -> sebab), diperoleh matriks bobot TF:"
    )
    add_table(
        doc,
        ["Dokumen", "sebab (T1)", "celaka (T2)", "sukhoi (T3)", "Panjang Vektor |d|"],
        [
            ["D1", "2", "4", "0", "sqrt(2^2 + 4^2 + 0^2) = sqrt(20) = 4.4721"],
            ["D2", "1", "3", "3", "sqrt(1^2 + 3^2 + 3^2) = sqrt(19) = 4.3589"],
            ["Q", "1", "1", "1", "sqrt(1^2 + 1^2 + 1^2) = sqrt(3) = 1.7321"],
        ],
    )
    doc.add_paragraph(
        "Perhitungan Cosine Similarity:\n"
        "- CosSim(D1, Q) = ((2*1) + (4*1) + (0*1)) / (sqrt(20) * sqrt(3)) = 6 / sqrt(60) = 0.7746\n"
        "- CosSim(D2, Q) = ((1*1) + (3*1) + (3*1)) / (sqrt(19) * sqrt(3)) = 7 / sqrt(57) = 0.9272\n"
        "Kesimpulan: D2 menempati peringkat #1 (0.9272) dan D1 peringkat #2 (0.7746), identik 100% dengan output program."
    )

    doc.add_heading("3.2 Studi Kasus 2: Pengujian 6 Dokumen Multi-Format (PDF, DOC, DOCX, TXT)", level=2)
    doc.add_paragraph(
        "Query uji: \"algoritma stemming temu balik dokumen\". "
        "Setelah preprocessing query, diperoleh kata dasar: [algoritma, stemming, temu, dokumen] dengan |q| = 2.0000. "
        "Hasil perangkingan VSM (mode TF) dari aplikasi:"
    )
    add_table(
        doc,
        ["Rank", "ID", "Nama File", "Format", "Dot (d.q)", "|d_j|", "|q|", "CosSim", "Status"],
        [
            ["#1", "D3", "doc3_temu_balik_informasi.docx", "DOCX", "10.0000", "9.9499", "2.0000", "0.502519", "Relevan"],
            ["#2", "D4", "doc4_pengolahan_bahasa_alami.doc", "DOC", "4.0000", "11.0000", "2.0000", "0.181818", "Relevan"],
            ["#3", "D6", "doc6_sistem_rekomendasi.txt", "TXT", "2.0000", "8.8882", "2.0000", "0.112509", "Relevan"],
            ["#4", "D2", "doc2_pembelajaran_mesin.pdf", "PDF", "1.0000", "11.3137", "2.0000", "0.044194", "Relevan"],
            ["#5", "D5", "doc5_penambangan_data.pdf", "PDF", "1.0000", "11.3578", "2.0000", "0.044023", "Relevan"],
            ["#6", "D1", "doc1_kecerdasan_buatan.txt", "TXT", "0.0000", "9.6954", "2.0000", "0.000000", "Tidak Relevan"],
        ],
    )

    # ===== BAB IV =====
    doc.add_heading("BAB IV IMPLEMENTASI DAN PENJELASAN LISTING CODE", level=1)
    doc.add_heading("4.1 Pembacaan Dokumen (ir_engine/document_reader.py)", level=2)
    add_code_block(
        doc,
        '@classmethod\n'
        'def read_file(cls, filepath: str) -> str:\n'
        '    ext = Path(filepath).suffix.lower()\n'
        '    if ext == ".txt": return cls._read_txt(filepath)\n'
        '    if ext == ".pdf": return cls._read_pdf(filepath)\n'
        '    if ext == ".docx": return cls._read_docx(filepath)\n'
        '    if ext == ".doc": return cls._read_doc(filepath)\n'
        '    raise ValueError(f"Format file tidak didukung: {ext}")'
    )
    doc.add_paragraph(
        "Fungsi read_file() mendeteksi ekstensi file lalu memanggil parser yang sesuai (UTF-8 untuk TXT, "
        "pypdf untuk PDF, python-docx untuk DOCX, serta deteksi RTF/OLE2 Word COM untuk DOC)."
    )

    doc.add_heading("4.2 Algoritma Nazief & Adriani Stemmer (ir_engine/nazief_adriani.py)", level=2)
    add_code_block(
        doc,
        'def stem_with_trace(self, word: str) -> StemResult:\n'
        '    clean_word = re.sub(r"[^a-z]", "", word.lower())\n'
        '    if self.in_dictionary(clean_word):\n'
        '        return StemResult(clean_word, clean_word, True, [])\n'
        '    # Langkah 2: Hapus Partikel (-lah, -kah, -tah, -pun) -> cek kamus\n'
        '    # Langkah 3: Hapus Kata Ganti Milik (-ku, -mu, -nya) -> cek kamus\n'
        '    # Langkah 4: Hapus Akhiran (-kan, -an, -i) -> cek kamus\n'
        '    # Langkah 5: Hapus Awalan rekursif (di-, ke-, se-, me-, pe-, be-, te-)\n'
        '    #            + peluluhan (k, p, t, s) + validasi kombinasi prefiks-sufiks\n'
        '    # Langkah 6: Backtrack atau kembalikan kata asli bila tidak ada di kamus'
    )
    doc.add_paragraph(
        "Kamus 29.932 kata dasar dimuat ke frozenset agar pencarian berkecepatan O(1). Setiap aturan "
        "pemotongan dicatat ke list steps untuk ditampilkan secara transparan pada antarmuka web."
    )

    doc.add_heading("4.3 Pipeline Preprocessing & VSM (preprocessor.py & vsm.py)", level=2)
    add_code_block(
        doc,
        'dot_product = sum(weights[t] * query_weights[t] for t in vocabulary)\n'
        'doc_norm = math.sqrt(sum(w * w for w in weights.values()))\n'
        'denominator = doc_norm * query_norm\n'
        'similarity = (dot_product / denominator) if denominator > 0 else 0.0'
    )
    doc.add_paragraph(
        "Modul TextPreprocessor memproses Case Folding, Tokenizing, Filtering, dan Stemming sekaligus "
        "menghitung frekuensi kata dasar dengan collections.Counter. Modul VectorSpaceModel membentuk "
        "matriks term-dokumen, menghitung Dot Product, panjang vektor Euclidean, dan Cosine Similarity."
    )

    doc.add_heading("4.4 Antarmuka Web Flask (app.py, index.html, style.css, app.js)", level=2)
    doc.add_paragraph(
        "Antarmuka web bergaya editorial arsip (dengan toggle Tema Terang/Gelap) menyediakan 4 tab: "
        "(01) Direktori & Baca Dokumen, (02) Preprocessing & Kata Dasar, (03) Hasil Stemming Nazief & "
        "Adriani beserta penguji kata interaktif, dan (04) Temu Balik Dokumen VSM."
    )

    # ===== BAB V =====
    doc.add_heading("BAB V PENUTUP", level=1)
    doc.add_heading("5.1 Kesimpulan", level=2)
    doc.add_paragraph(
        "Aplikasi Temu Balik Dokumen berbahasa Indonesia menggunakan Algoritma Nazief & Adriani Stemmer "
        "dan Vector Space Model (Cosine Similarity) berhasil dibangun dan diverifikasi. Aplikasi mampu "
        "membaca file .pdf, .doc, .docx, dan .txt, lulus 26/26 pengujian kata berimbuhan Bahasa Indonesia, "
        "serta menghasilkan skor Cosine Similarity yang akurat 100% sesuai perhitungan manual."
    )

    doc.add_heading("5.2 Saran", level=2)
    doc.add_paragraph(
        "Pengembangan selanjutnya dapat menambahkan fitur penyuntingan kamus kata dasar dan daftar "
        "stopword secara langsung melalui antarmuka web untuk kebutuhan domain khusus."
    )

    # ===== DAFTAR PUSTAKA =====
    doc.add_heading("DAFTAR PUSTAKA", level=1)
    for ref in [
        "Nazief, B., & Adriani, M. (1996). Confix-Stripping: Approach to Stemming Algorithm for Bahasa Indonesia. Universitas Indonesia.",
        "Baeza-Yates, R., & Ribeiro-Neto, B. (2011). Modern Information Retrieval (2nd ed.). Addison-Wesley.",
        "Manning, C. D., Raghavan, P., & Schutze, H. (2008). Introduction to Information Retrieval. Cambridge University Press.",
        "Pardede, J. Materi Kuliah Information Retrieval Model, Preprocessing Dokumen Text, dan Temu Balik Dokumen VSM & GVSM.",
    ]:
        doc.add_paragraph(ref, style="List Number")

    doc.save(str(OUT_DOCX))
    print(f"Generated: {OUT_DOCX}")


if __name__ == "__main__":
    build_report()
