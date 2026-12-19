"""
Modul Pembaca Dokumen (DocumentReader)
Mendukung pembacaan dokumen teks berbahasa Indonesia ber-ekstensi:
- .txt  (UTF-8 / Latin-1)
- .pdf  (pypdf)
- .docx (python-docx)
- .doc  (RTF / Word COM pywin32 / OLE2 binary fallback / zip-docx)

Juga menyediakan fungsi untuk menampilkan daftar file pada suatu direktori/folder.
"""

from __future__ import annotations

import os
import re
import zipfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import List, Tuple

from docx import Document as DocxDocument
from pypdf import PdfReader

SUPPORTED_EXTENSIONS = (".txt", ".pdf", ".doc", ".docx")


@dataclass
class DocumentInfo:
    """Metadata dan konten satu dokumen."""
    filename: str
    filepath: str
    extension: str
    size_bytes: int
    modified_at: str
    content: str = ""
    char_count: int = 0
    word_count: int = 0
    error: str = ""

    def to_summary_dict(self) -> dict:
        return {
            "filename": self.filename,
            "filepath": self.filepath,
            "extension": self.extension,
            "size_bytes": self.size_bytes,
            "size_readable": self._format_size(self.size_bytes),
            "modified_at": self.modified_at,
            "char_count": self.char_count,
            "word_count": self.word_count,
            "error": self.error,
        }

    def to_full_dict(self) -> dict:
        data = self.to_summary_dict()
        data["content"] = self.content
        return data

    @staticmethod
    def _format_size(num_bytes: int) -> str:
        if num_bytes < 1024:
            return f"{num_bytes} B"
        if num_bytes < 1024 * 1024:
            return f"{num_bytes / 1024:.1f} KB"
        return f"{num_bytes / (1024 * 1024):.2f} MB"


class DocumentReader:
    """Kelas utilitas untuk membaca satu dokumen maupun seluruh folder dokumen."""

    @classmethod
    def list_subfolders(cls, base_dir: str) -> List[dict]:
        """
        Menemukan subfolder yang berisi dokumen didukung (.pdf, .doc, .docx, .txt)
        di dalam direktori induk (misal documents/1, documents/2, ..., documents/5).
        """
        root = Path(base_dir).resolve()
        if not root.exists() or not root.is_dir():
            return []

        result: List[dict] = []

        # Cek apakah root sendiri punya file
        root_files = [
            p for p in root.iterdir()
            if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
        ]
        if root_files:
            total_bytes = sum(p.stat().st_size for p in root_files)
            result.append({
                "name": "Root (documents)",
                "path": str(root),
                "file_count": len(root_files),
                "size_readable": DocumentInfo._format_size(total_bytes),
            })

        def _sort_key(p: Path):
            return (0, int(p.name)) if p.name.isdigit() else (1, p.name.lower())

        for sub in sorted([d for d in root.iterdir() if d.is_dir()], key=_sort_key):
            sub_files = [
                p for p in sub.iterdir()
                if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
            ]
            if sub_files:
                total_bytes = sum(p.stat().st_size for p in sub_files)
                result.append({
                    "name": f"Folder {sub.name}",
                    "path": str(sub.resolve()),
                    "file_count": len(sub_files),
                    "size_readable": DocumentInfo._format_size(total_bytes),
                })

        return result

    @classmethod
    def list_directory(
        cls,
        folder_path: str,
        read_content: bool = True,
    ) -> Tuple[List[DocumentInfo], str]:
        """
        Menampilkan list file yang didukung (.pdf, .doc, .docx, .txt)
        pada suatu direktori atau folder.
        Jika read_content=False, hanya membaca metadata file agar cepat untuk ratusan PDF.
        """
        path = Path(folder_path).resolve()
        if not path.exists() or not path.is_dir():
            return [], f"Direktori tidak ditemukan: {folder_path}"

        files: List[DocumentInfo] = []
        for entry in sorted(path.iterdir(), key=lambda p: p.name.lower()):
            if entry.is_file() and entry.suffix.lower() in SUPPORTED_EXTENSIONS:
                stat = entry.stat()
                modified = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M")
                doc_info = DocumentInfo(
                    filename=entry.name,
                    filepath=str(entry),
                    extension=entry.suffix.lower().lstrip("."),
                    size_bytes=stat.st_size,
                    modified_at=modified,
                )
                if read_content:
                    try:
                        content = cls.read_file(str(entry))
                        doc_info.content = content
                        doc_info.char_count = len(content)
                        doc_info.word_count = len(content.split())
                    except Exception as exc:
                        doc_info.error = str(exc)
                files.append(doc_info)

        return files, ""

    @classmethod
    def read_document_info(cls, filepath: str) -> DocumentInfo:
        """Membaca satu file dokumen beserta metadatanya."""
        path = Path(filepath).resolve()
        if not path.exists() or not path.is_file():
            raise FileNotFoundError(f"File tidak ditemukan: {filepath}")

        ext = path.suffix.lower()
        if ext not in SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Ekstensi '{ext}' tidak didukung. Gunakan: {', '.join(SUPPORTED_EXTENSIONS)}"
            )

        stat = path.stat()
        modified = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M")
        content = cls.read_file(str(path))
        return DocumentInfo(
            filename=path.name,
            filepath=str(path),
            extension=ext.lstrip("."),
            size_bytes=stat.st_size,
            modified_at=modified,
            content=content,
            char_count=len(content),
            word_count=len(content.split()),
        )

    @classmethod
    def read_file(cls, filepath: str) -> str:
        """Mengekstrak teks mentah dari file .txt, .pdf, .docx, atau .doc."""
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

    @staticmethod
    def _read_txt(filepath: str) -> str:
        for encoding in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
            try:
                with open(filepath, "r", encoding=encoding) as f:
                    return f.read().strip()
            except UnicodeDecodeError:
                continue
        raise ValueError("Gagal mendekode file TXT.")

    @staticmethod
    def _read_pdf(filepath: str) -> str:
        """
        Mengekstrak teks PDF menggunakan PyMuPDF (fitz) jika tersedia (jauh lebih cepat
        untuk ratusan jurnal/buku PDF), dengan fallback ke pypdf.
        """
        try:
            import fitz  # PyMuPDF

            pages_text = []
            with fitz.open(filepath) as doc:
                for page in doc:
                    text = page.get_text("text") or ""
                    if text.strip():
                        pages_text.append(text.strip())
            if pages_text:
                return "\n\n".join(pages_text).strip()
        except Exception:
            pass

        reader = PdfReader(filepath)
        pages_text = []
        for page in reader.pages:
            text = page.extract_text() or ""
            if text.strip():
                pages_text.append(text.strip())
        return "\n\n".join(pages_text).strip()

    @staticmethod
    def _read_docx(filepath: str) -> str:
        doc = DocxDocument(filepath)
        parts = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                row_text = " ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    parts.append(row_text)
        return "\n".join(parts).strip()

    @classmethod
    def _read_doc(cls, filepath: str) -> str:
        """
        Membaca file .doc dengan beberapa strategi kompatibilitas:
        1. Jika sebenarnya format ZIP/OOXML (.docx berekstensi .doc) -> baca dengan python-docx.
        2. Jika format RTF berekstensi .doc (umum diekspor Word) -> bersihkan control words RTF.
        3. Jika format biner OLE2 Word 97-2003 -> gunakan Word COM (win32com) jika tersedia,
           atau fallback ekstraksi teks dari stream OLE2 (olefile).
        4. Fallback teks biasa UTF-8.
        """
        with open(filepath, "rb") as f:
            header = f.read(16)

        # 1. ZIP / DOCX yang dinamai .doc
        if zipfile.is_zipfile(filepath):
            return cls._read_docx(filepath)

        # 2. RTF (.doc berbasis Rich Text Format)
        if header.startswith(b"{\\rtf"):
            raw = cls._read_txt(filepath)
            return cls._strip_rtf(raw)

        # 3. OLE2 Compound Document (Word 97-2003 binary .doc)
        if header.startswith(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"):
            text = cls._read_doc_via_com(filepath)
            if text:
                return text
            text = cls._read_doc_via_olefile(filepath)
            if text:
                return text

        # 4. Fallback plain text
        return cls._read_txt(filepath)

    @staticmethod
    def _strip_rtf(rtf_text: str) -> str:
        """Menghapus tag kontrol RTF untuk mengambil isi teks murni."""
        # Hapus grup header fonttbl/colortbl/stylesheet
        text = re.sub(r"\{\\(?:fonttbl|colortbl|stylesheet|info)[^{}]*(?:\{[^{}]*\}[^{}]*)*\}", "", rtf_text)
        # Ganti \par atau \line dengan baris baru
        text = re.sub(r"\\(?:par|line)\b\s?", "\n", text)
        # Dekode karakter hex \'xx
        text = re.sub(r"\\'([0-9a-fA-F]{2})", lambda m: bytes.fromhex(m.group(1)).decode("cp1252", errors="ignore"), text)
        # Hapus control words lainnya
        text = re.sub(r"\\[a-zA-Z]+-?\d*\s?", "", text)
        # Hapus kurung kurawal dan backslash sisa
        text = text.replace("{", "").replace("}", "").replace("\\", "")
        # Rapikan spasi dan baris kosong berlebih
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        return "\n".join(lines).strip()

    @staticmethod
    def _read_doc_via_com(filepath: str) -> str:
        """Membaca file .doc biner menggunakan Microsoft Word COM (khusus Windows)."""
        if os.name != "nt":
            return ""
        try:
            import pythoncom
            import win32com.client

            pythoncom.CoInitialize()
            word = win32com.client.Dispatch("Word.Application")
            word.Visible = False
            try:
                doc = word.Documents.Open(os.path.abspath(filepath), ReadOnly=True)
                content = doc.Content.Text
                doc.Close(False)
                return content.replace("\r", "\n").strip()
            finally:
                word.Quit()
                pythoncom.CoUninitialize()
        except Exception:
            return ""

    @staticmethod
    def _read_doc_via_olefile(filepath: str) -> str:
        """Fallback pure-Python untuk mengekstrak teks terbaca dari stream WordDocument OLE2."""
        try:
            import olefile

            if not olefile.isOleFile(filepath):
                return ""
            with olefile.OleFileIO(filepath) as ole:
                if not ole.exists("WordDocument"):
                    return ""
                data = ole.openstream("WordDocument").read()
                # Ekstrak potongan teks ASCII/Latin terbaca
                chunks = re.findall(rb"[A-Za-z0-9,.;:!?()\-/\s]{10,}", data)
                decoded = " ".join(c.decode("latin-1", errors="ignore").strip() for c in chunks)
                return re.sub(r"\s+", " ", decoded).strip()
        except Exception:
            return ""
