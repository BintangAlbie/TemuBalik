"""
Modul CorpusIndex: Indeks Persisten per Folder untuk Skala Ratusan Dokumen PDF/DOC/TXT.
Menyimpan hasil ekstraksi teks dan preprocessing (frekuensi kata dasar, statistik token,
preview isi) ke file JSON di folder `.index_cache/` berdasarkan signature (ukuran + mtime)
sehingga pencarian VSM dan ringkasan kata dasar pada 100+ PDF berjalan sangat cepat.

Menggunakan ProcessPoolExecutor secara otomatis saat mengindeks >= 8 dokumen baru
agar ekstraksi ratusan PDF memanfaatkan seluruh core CPU.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple

from .document_reader import DocumentInfo, DocumentReader, SUPPORTED_EXTENSIONS
from .preprocessor import TextPreprocessor

_WORKER_PREPROCESSOR: TextPreprocessor | None = None


def _init_worker() -> None:
    global _WORKER_PREPROCESSOR
    _WORKER_PREPROCESSOR = TextPreprocessor()


def _process_single_entry(filepath_str: str) -> dict:
    """Worker top-level untuk memproses satu file (picklable untuk Windows multiprocessing)."""
    global _WORKER_PREPROCESSOR
    if _WORKER_PREPROCESSOR is None:
        _WORKER_PREPROCESSOR = TextPreprocessor()

    entry = Path(filepath_str)
    st = entry.stat()
    modified = datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M")
    record = {
        "filename": entry.name,
        "filepath": str(entry),
        "extension": entry.suffix.lower().lstrip("."),
        "size_bytes": st.st_size,
        "size_readable": DocumentInfo._format_size(st.st_size),
        "mtime_ns": st.st_mtime_ns,
        "modified_at": modified,
        "word_count": 0,
        "char_count": 0,
        "content_preview": "",
        "total_tokens": 0,
        "filtered_tokens": 0,
        "total_root_words": 0,
        "unique_root_count": 0,
        "top_roots": [],
        "term_frequencies": {},
        "error": "",
    }
    try:
        content = DocumentReader.read_file(str(entry))
        prep = _WORKER_PREPROCESSOR.process(content)
        record["word_count"] = len(content.split())
        record["char_count"] = len(content)
        record["content_preview"] = (
            content[:240].replace("\n", " ").strip()
            + ("..." if len(content) > 240 else "")
        )
        record["total_tokens"] = len(prep.tokens)
        record["filtered_tokens"] = len(prep.filtered_tokens)
        record["total_root_words"] = len(prep.stemmed_tokens)
        record["unique_root_count"] = len(prep.term_frequencies)
        record["top_roots"] = prep.root_word_counts[:12]
        record["term_frequencies"] = prep.term_frequencies
    except Exception as exc:
        record["error"] = str(exc)

    return record


class CorpusIndex:
    """Mengelola indeks dokumen ter-cache per direktori."""

    def __init__(self, preprocessor: TextPreprocessor, cache_dir: Path | str):
        self.preprocessor = preprocessor
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._mem_cache: Dict[str, dict] = {}

    @staticmethod
    def _folder_cache_key(folder: Path) -> str:
        norm = str(folder.resolve()).lower()
        return hashlib.sha1(norm.encode("utf-8")).hexdigest()[:16]

    def _cache_file(self, folder: Path) -> Path:
        return self.cache_dir / f"index_{self._folder_cache_key(folder)}.json"

    def _load_cache(self, folder: Path) -> dict:
        key = str(folder.resolve()).lower()
        if key in self._mem_cache:
            return self._mem_cache[key]

        cfile = self._cache_file(folder)
        if cfile.exists():
            try:
                data = json.loads(cfile.read_text(encoding="utf-8"))
                if isinstance(data, dict) and "files" in data:
                    self._mem_cache[key] = data
                    return data
            except Exception:
                pass
        return {"folder": str(folder.resolve()), "files": {}}

    def _save_cache(self, folder: Path, cache_data: dict) -> None:
        key = str(folder.resolve()).lower()
        self._mem_cache[key] = cache_data
        cfile = self._cache_file(folder)
        cfile.write_text(json.dumps(cache_data, ensure_ascii=False), encoding="utf-8")

    def get_cache_status(self, folder_path: str) -> dict:
        """Memeriksa berapa file di folder yang sudah terindeks di cache."""
        folder = Path(folder_path).resolve()
        if not folder.exists() or not folder.is_dir():
            return {"total": 0, "indexed": 0, "ready": False}

        cache_data = self._load_cache(folder)
        cached_files = cache_data.get("files", {})
        entries = [
            p for p in folder.iterdir()
            if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
        ]
        indexed = 0
        for p in entries:
            st = p.stat()
            item = cached_files.get(p.name)
            if item and item.get("size_bytes") == st.st_size and item.get("mtime_ns") == st.st_mtime_ns:
                indexed += 1
        return {
            "total": len(entries),
            "indexed": indexed,
            "ready": len(entries) > 0 and indexed == len(entries),
        }

    def get_or_build_index(self, folder_path: str, force_rebuild: bool = False) -> Tuple[List[dict], dict, str]:
        """
        Mengembalikan daftar dokumen terindeks pada folder tersebut.
        File yang belum ada di cache atau telah berubah akan dibaca dan dipreproses
        (secara paralel bila >= 8 file baru), lalu disimpan kembali ke disk cache.
        """
        folder = Path(folder_path).resolve()
        if not folder.exists() or not folder.is_dir():
            return [], {}, f"Direktori tidak ditemukan: {folder_path}"

        t0 = time.perf_counter()
        cache_data = {"folder": str(folder), "files": {}} if force_rebuild else self._load_cache(folder)
        cached_files: Dict[str, dict] = cache_data.get("files", {})

        entries = sorted(
            [p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS],
            key=lambda p: p.name.lower(),
        )

        to_process: List[Path] = []
        new_files_map: Dict[str, dict] = {}

        for entry in entries:
            st = entry.stat()
            existing = cached_files.get(entry.name)
            if (
                not force_rebuild
                and existing is not None
                and existing.get("size_bytes") == st.st_size
                and existing.get("mtime_ns") == st.st_mtime_ns
            ):
                new_files_map[entry.name] = existing
            else:
                to_process.append(entry)

        newly_indexed = len(to_process)
        if to_process:
            if len(to_process) >= 8:
                max_workers = min(os.cpu_count() or 4, 6)
                with ProcessPoolExecutor(max_workers=max_workers, initializer=_init_worker) as executor:
                    future_map = {
                        executor.submit(_process_single_entry, str(p)): p
                        for p in to_process
                    }
                    for fut, p in future_map.items():
                        try:
                            rec = fut.result(timeout=45)
                        except Exception as exc:
                            st = p.stat()
                            rec = {
                                "filename": p.name,
                                "filepath": str(p),
                                "extension": p.suffix.lower().lstrip("."),
                                "size_bytes": st.st_size,
                                "size_readable": DocumentInfo._format_size(st.st_size),
                                "mtime_ns": st.st_mtime_ns,
                                "modified_at": datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M"),
                                "word_count": 0,
                                "char_count": 0,
                                "content_preview": "",
                                "total_tokens": 0,
                                "filtered_tokens": 0,
                                "total_root_words": 0,
                                "unique_root_count": 0,
                                "top_roots": [],
                                "term_frequencies": {},
                                "error": f"Timeout/gagal membaca PDF: {exc}",
                            }
                        new_files_map[rec["filename"]] = rec
            else:
                for p in to_process:
                    rec = _process_single_entry(str(p))
                    new_files_map[rec["filename"]] = rec

        if newly_indexed > 0 or len(new_files_map) != len(cached_files):
            cache_data = {
                "folder": str(folder),
                "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "files": new_files_map,
            }
            self._save_cache(folder, cache_data)

        indexed_docs: List[dict] = []
        for idx, entry in enumerate(entries, start=1):
            rec = dict(new_files_map[entry.name])
            rec["doc_id"] = f"D{idx}"
            indexed_docs.append(rec)

        elapsed = round(time.perf_counter() - t0, 3)
        stats = {
            "total_files": len(indexed_docs),
            "newly_indexed": newly_indexed,
            "from_cache": len(indexed_docs) - newly_indexed,
            "elapsed_seconds": elapsed,
        }
        return indexed_docs, stats, ""
