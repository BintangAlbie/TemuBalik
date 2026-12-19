"""
Aplikasi Web Temu Balik Dokumen Bahasa Indonesia
Algoritma Stemming : Nazief & Adriani Stemmer (Berbasis Kamus Kata Dasar)
Metode Temu Balik  : Vector Space Model (VSM - Cosine Similarity)
Framework Web      : Flask (Python)
"""

from __future__ import annotations

import os
from pathlib import Path
from flask import Flask, jsonify, render_template, request
from werkzeug.utils import secure_filename

from ir_engine import (
    CorpusIndex,
    DocumentReader,
    NaziefAdrianiStemmer,
    TextPreprocessor,
    VectorSpaceModel,
)
from ir_engine.document_reader import SUPPORTED_EXTENSIONS

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DOCS_DIR = BASE_DIR / "documents"
DEFAULT_DOCS_DIR.mkdir(exist_ok=True)
CACHE_DIR = BASE_DIR / ".index_cache"

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024 * 1024  # Maksimal 32 MB per upload

preprocessor = TextPreprocessor()
vsm_engine = VectorSpaceModel(preprocessor=preprocessor)
stemmer = NaziefAdrianiStemmer()
corpus_index = CorpusIndex(preprocessor=preprocessor, cache_dir=CACHE_DIR)


def _default_initial_folder() -> Path:
    """Pilih subfolder uji pertama (mis. documents/1) jika tersedia, else documents/."""
    subfolders = DocumentReader.list_subfolders(str(DEFAULT_DOCS_DIR))
    for sub in subfolders:
        if sub["name"].startswith("Folder "):
            return Path(sub["path"])
    return DEFAULT_DOCS_DIR


def _resolve_folder(folder_param: str | None) -> Path:
    """Mengembalikan path folder target (default: folder uji aktif)."""
    if not folder_param or not folder_param.strip():
        return DEFAULT_DOCS_DIR
    candidate = Path(folder_param.strip())
    if not candidate.is_absolute():
        candidate = (BASE_DIR / candidate).resolve()
    return candidate


@app.route("/")
def index():
    """Halaman utama aplikasi web."""
    initial_folder = _default_initial_folder()
    return render_template("index.html", default_folder=str(initial_folder))


@app.route("/api/folders", methods=["GET"])
def api_list_folders():
    """Menampilkan daftar folder uji di dalam direktori documents/."""
    subfolders = DocumentReader.list_subfolders(str(DEFAULT_DOCS_DIR))
    for sub in subfolders:
        sub["index_status"] = corpus_index.get_cache_status(sub["path"])
    return jsonify({
        "ok": True,
        "base_dir": str(DEFAULT_DOCS_DIR),
        "folders": subfolders,
    })


@app.route("/api/files", methods=["GET"])
def api_list_files():
    """
    Menampilkan daftar file (.pdf, .doc, .docx, .txt) pada suatu direktori secara cepat
    tanpa mem-parsing isi ratusan PDF. Jika folder sudah terindeks di cache, jumlah kata
    diambil langsung dari cache.
    """
    folder = _resolve_folder(request.args.get("folder"))
    docs, error = DocumentReader.list_directory(str(folder), read_content=False)
    if error:
        return jsonify({"ok": False, "error": error, "folder": str(folder), "files": []}), 400

    cache_status = corpus_index.get_cache_status(str(folder))
    cached_map = corpus_index._load_cache(folder).get("files", {})

    files_out = []
    for d in docs:
        summary = d.to_summary_dict()
        cached_item = cached_map.get(d.filename)
        if cached_item and cached_item.get("size_bytes") == d.size_bytes:
            summary["word_count"] = cached_item.get("word_count", 0)
            summary["unique_root_count"] = cached_item.get("unique_root_count", 0)
            summary["indexed"] = True
        else:
            summary["word_count"] = None
            summary["unique_root_count"] = None
            summary["indexed"] = False
        files_out.append(summary)

    return jsonify({
        "ok": True,
        "folder": str(folder),
        "count": len(files_out),
        "index_status": cache_status,
        "files": files_out,
    })


@app.route("/api/index-folder", methods=["POST"])
def api_index_folder():
    """Membangun (atau memperbarui) indeks preprocessing seluruh dokumen pada satu folder."""
    payload = request.get_json(silent=True) or {}
    folder = _resolve_folder(payload.get("folder"))
    force = bool(payload.get("force", False))

    indexed_docs, stats, error = corpus_index.get_or_build_index(str(folder), force_rebuild=force)
    if error:
        return jsonify({"ok": False, "error": error}), 400

    return jsonify({
        "ok": True,
        "folder": str(folder),
        "stats": stats,
        "index_status": corpus_index.get_cache_status(str(folder)),
        "document_count": len(indexed_docs),
    })


@app.route("/api/document", methods=["GET"])
def api_read_document():
    """Membaca satu dokumen tertentu beserta seluruh hasil preprocessing & kata dasarnya."""
    folder = _resolve_folder(request.args.get("folder"))
    filename = request.args.get("filename", "").strip()
    filepath_param = request.args.get("filepath", "").strip()

    if filepath_param:
        target = Path(filepath_param).resolve()
    elif filename:
        target = (folder / filename).resolve()
    else:
        return jsonify({"ok": False, "error": "Parameter filename atau filepath wajib diisi."}), 400

    try:
        doc_info = DocumentReader.read_document_info(str(target))
        prep = preprocessor.process(doc_info.content)
        return jsonify({
            "ok": True,
            "document": doc_info.to_full_dict(),
            "preprocessing": prep.to_dict(),
        })
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.route("/api/upload", methods=["POST"])
def api_upload_document():
    """Mengunggah satu atau lebih file (.pdf, .doc, .docx, .txt) ke folder direktori aktif."""
    folder = _resolve_folder(request.form.get("folder"))
    if not folder.exists():
        folder.mkdir(parents=True, exist_ok=True)

    if "file" not in request.files:
        return jsonify({"ok": False, "error": "Tidak ada file yang diunggah."}), 400

    uploaded_files = request.files.getlist("file")
    saved = []
    errors = []

    for f in uploaded_files:
        if not f or not f.filename:
            continue
        safe_name = secure_filename(f.filename)
        ext = Path(safe_name).suffix.lower()
        if ext not in SUPPORTED_EXTENSIONS:
            errors.append(f"{f.filename}: ekstensi '{ext}' tidak didukung.")
            continue
        dest = folder / safe_name
        f.save(str(dest))
        saved.append(safe_name)

    if not saved and errors:
        return jsonify({"ok": False, "error": " ".join(errors)}), 400

    return jsonify({
        "ok": True,
        "saved": saved,
        "errors": errors,
        "folder": str(folder),
    })


@app.route("/api/preprocess-text", methods=["POST"])
def api_preprocess_text():
    """Menjalankan preprocessing dan Nazief & Adriani Stemmer pada teks bebas."""
    payload = request.get_json(silent=True) or {}
    text = str(payload.get("text", "")).strip()
    if not text:
        return jsonify({"ok": False, "error": "Teks input tidak boleh kosong."}), 400

    prep = preprocessor.process(text)
    return jsonify({
        "ok": True,
        "preprocessing": prep.to_dict(),
    })


@app.route("/api/stem-word", methods=["POST"])
def api_stem_word():
    """Menguji algoritma Nazief & Adriani Stemmer pada satu kata atau kalimat singkat."""
    payload = request.get_json(silent=True) or {}
    text = str(payload.get("text", "")).strip()
    if not text:
        return jsonify({"ok": False, "error": "Masukkan kata atau kalimat terlebih dahulu."}), 400

    words = [w for w in text.split() if w.strip()]
    results = [stemmer.stem_with_trace(w).to_dict() for w in words]
    return jsonify({
        "ok": True,
        "results": results,
    })


@app.route("/api/all-roots", methods=["GET"])
def api_all_document_roots():
    """Menampilkan ringkasan kata dasar dan jumlah kata dasar dari setiap dokumen di folder."""
    folder = _resolve_folder(request.args.get("folder"))
    indexed_docs, stats, error = corpus_index.get_or_build_index(str(folder))
    if error:
        return jsonify({"ok": False, "error": error}), 400

    summary = []
    for item in indexed_docs:
        if item.get("error"):
            summary.append({
                "doc_id": item["doc_id"],
                "filename": item["filename"],
                "extension": item["extension"],
                "error": item["error"],
            })
            continue
        summary.append({
            "doc_id": item["doc_id"],
            "filename": item["filename"],
            "extension": item["extension"],
            "total_tokens": item["total_tokens"],
            "filtered_tokens": item["filtered_tokens"],
            "total_root_words": item["total_root_words"],
            "unique_root_count": item["unique_root_count"],
            "top_roots": item["top_roots"],
        })

    return jsonify({
        "ok": True,
        "folder": str(folder),
        "stats": stats,
        "documents": summary,
    })


@app.route("/api/search", methods=["POST"])
def api_search_vsm():
    """Menjalankan Temu Balik Dokumen menggunakan Vector Space Model (Cosine Similarity)."""
    payload = request.get_json(silent=True) or {}
    query = str(payload.get("query", "")).strip()
    weighting = str(payload.get("weighting", "tf")).strip().lower()
    folder = _resolve_folder(payload.get("folder"))

    if not query:
        return jsonify({"ok": False, "error": "Query pencarian tidak boleh kosong."}), 400

    indexed_docs, index_stats, error = corpus_index.get_or_build_index(str(folder))
    if error:
        return jsonify({"ok": False, "error": error}), 400
    if not indexed_docs:
        return jsonify({"ok": False, "error": "Tidak ada dokumen (.pdf, .doc, .docx, .txt) di folder tersebut."}), 400

    result = vsm_engine.search_from_index(indexed_docs, query, weighting=weighting)
    result["index_stats"] = index_stats
    return jsonify({"ok": True, "result": result})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="127.0.0.1", port=port, debug=True)
