"""
Script untuk menghasilkan 6 contoh dokumen teks berbahasa Indonesia
dalam format .txt, .pdf, .docx, dan .doc di folder documents/.
"""

from pathlib import Path
from docx import Document as DocxDocument
from fpdf import FPDF

BASE_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = BASE_DIR / "documents"
DOCS_DIR.mkdir(exist_ok=True)

DOCUMENTS = [
    (
        "doc1_kecerdasan_buatan.txt",
        "Kecerdasan Buatan dan Perkembangannya",
        (
            "Kecerdasan buatan merupakan cabang ilmu komputer yang berfokus pada pengembangan "
            "sistem cerdas yang mampu meniru kemampuan berpikir manusia. Penerapan kecerdasan "
            "buatan telah mengubah berbagai sektor kehidupan, mulai dari kesehatan, pendidikan, "
            "hingga industri manufaktur. Sistem kecerdasan buatan mempelajari pola dari data "
            "berukuran besar untuk mengambil keputusan secara otomatis dan akurat. Melalui "
            "pembelajaran mendalam dan jaringan saraf tiruan, komputer dapat mengenali gambar, "
            "memahami percakapan, serta memprediksi perilaku pengguna dengan tingkat ketepatan tinggi."
        ),
    ),
    (
        "doc2_pembelajaran_mesin.pdf",
        "Pembelajaran Mesin untuk Analisis Data",
        (
            "Pembelajaran mesin adalah bagian penting dari kecerdasan buatan yang memungkinkan "
            "komputer belajar dari data tanpa pemrograman aturan secara eksplisit. Dalam proses "
            "pelatihan model, algoritma pembelajaran mesin menganalisis fitur dan pola tersembunyi "
            "untuk menghasilkan prediksi yang andal. Terdapat tiga pendekatan utama dalam "
            "pembelajaran mesin, yaitu pembelajaran terawasi, pembelajaran tak terawasi, dan "
            "pembelajaran penguatan. Metode klasifikasi dan regresi sering diterapkan untuk "
            "membantu pengambilan keputusan berbasis data di dunia bisnis dan penelitian ilmiah."
        ),
    ),
    (
        "doc3_temu_balik_informasi.docx",
        "Sistem Temu Balik Informasi dan Vector Space Model",
        (
            "Sistem temu balik informasi bertugas menemukan kembali dokumen yang relevan terhadap "
            "kebutuhan informasi pengguna yang dinyatakan dalam bentuk query. Tahapan utama dalam "
            "temu balik dokumen meliputi preprocessing teks seperti case folding, tokenizing, "
            "penghapusan stopword, dan proses stemming menggunakan algoritma Nazief dan Adriani untuk bahasa "
            "Indonesia. Setelah kata dasar diperoleh, setiap dokumen dan query direpresentasikan "
            "sebagai vektor bobot term pada Vector Space Model. Pengukuran kemiripan dilakukan "
            "dengan menghitung nilai Cosine Similarity untuk menghasilkan peringkat relevansi dokumen."
        ),
    ),
    (
        "doc4_pengolahan_bahasa_alami.doc",
        "Pengolahan Bahasa Alami untuk Teks Bahasa Indonesia",
        (
            "Pengolahan bahasa alami atau Natural Language Processing merupakan bidang kecerdasan "
            "buatan yang mengkaji interaksi antara komputer dan bahasa manusia. Pada pengolahan "
            "teks berbahasa Indonesia, tantangan utama terletak pada keragaman imbuhan awalan, "
            "akhiran, dan partikel yang melekat pada kata dasar. Algoritma stemming seperti Nazief "
            "dan Adriani membantu pemotongan imbuhan berbasis kamus sehingga kata berimbuhan kembali ke bentuk "
            "dasarnya. Teknik pemrosesan bahasa alami dimanfaatkan dalam mesin pencarian dokumen, "
            "analisis sentimen, penerjemahan otomatis, serta peringkasan dokumen teks."
        ),
    ),
    (
        "doc5_penambangan_data.pdf",
        "Penambangan Data: Klasifikasi dan Klasterisasi",
        (
            "Penambangan data atau data mining adalah proses penggalian pengetahuan dan pola "
            "bermakna dari kumpulan data yang sangat besar. Tahapan penambangan data mencakup "
            "pembersihan data, integrasi, seleksi fitur, transformasi, pemodelan, dan evaluasi "
            "hasil. Algoritma klasifikasi digunakan untuk mengelompokkan data ke dalam kelas yang "
            "telah ditentukan, sedangkan metode klasterisasi mengelompokkan objek berdasarkan "
            "tingkat kemiripan karakteristiknya. Kombinasi penambangan data dan pembelajaran mesin "
            "mampu meningkatkan kualitas analisis informasi pada organisasi modern."
        ),
    ),
    (
        "doc6_sistem_rekomendasi.txt",
        "Sistem Rekomendasi Berbasis Kemiripan Konten",
        (
            "Sistem rekomendasi membantu pengguna menemukan produk, artikel, atau dokumen yang "
            "sesuai dengan minat mereka di tengah melimpahnya informasi digital. Pendekatan "
            "berbasis konten memanfaatkan representasi vektor fitur teks dari deskripsi item dan "
            "profil pengguna. Perhitungan kemiripan antar vektor menggunakan Cosine Similarity "
            "memungkinkan sistem menyusun daftar rekomendasi yang paling relevan. Dengan dukungan "
            "preprocessing teks dan pembobotan kata dasar yang baik, ketepatan rekomendasi dapat "
            "meningkat secara signifikan."
        ),
    ),
]


def save_txt(path: Path, title: str, body: str) -> None:
    path.write_text(f"{title}\n\n{body}\n", encoding="utf-8")


def save_pdf(path: Path, title: str, body: str) -> None:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 15)
    pdf.multi_cell(0, 9, title)
    pdf.ln(3)
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 7, body)
    pdf.output(str(path))


def save_docx(path: Path, title: str, body: str) -> None:
    doc = DocxDocument()
    doc.add_heading(title, level=1)
    doc.add_paragraph(body)
    doc.save(str(path))


def save_doc_rtf(path: Path, title: str, body: str) -> None:
    """Menyimpan dokumen ber-ekstensi .doc dalam format RTF yang valid dan kompatibel dengan MS Word."""
    def esc(s: str) -> str:
        return s.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")

    rtf = (
        "{\\rtf1\\ansi\\deff0"
        "{\\fonttbl{\\f0 Calibri;}}"
        "\\fs28\\b " + esc(title) + "\\b0\\par\\par"
        "\\fs22 " + esc(body) + "\\par}"
    )
    path.write_text(rtf, encoding="utf-8")


def main() -> None:
    for filename, title, body in DOCUMENTS:
        out_path = DOCS_DIR / filename
        ext = out_path.suffix.lower()
        if ext == ".txt":
            save_txt(out_path, title, body)
        elif ext == ".pdf":
            save_pdf(out_path, title, body)
        elif ext == ".docx":
            save_docx(out_path, title, body)
        elif ext == ".doc":
            save_doc_rtf(out_path, title, body)
        print(f"Created: {out_path.name}")


if __name__ == "__main__":
    main()
