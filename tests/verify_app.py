"""
Pengujian otomatis untuk:
1. Algoritma Nazief & Adriani Stemmer terhadap contoh Slide 17, 26-29 & kata berimbuhan kompleks.
2. Perhitungan Vector Space Model (Cosine Similarity) terhadap studi kasus Slide Kuliah.
3. Penemuan 5 folder uji (documents/1 .. documents/5) dan seluruh endpoint REST API Flask.
"""

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import app
from ir_engine import NaziefAdrianiStemmer, VectorSpaceModel
from ir_engine.document_reader import DocumentInfo


def test_nazief_adriani_examples():
    stemmer = NaziefAdrianiStemmer()
    cases = [
        ("membela", "bela"), ("dikatakan", "kata"), ("berjalan", "jalan"),
        ("memperkecil", "kecil"), ("sebungkus", "bungkus"), ("senasib", "nasib"),
        ("menginap", "inap"), ("mengasuh", "asuh"), ("perhitungan", "hitung"),
        ("pergelaran", "gelar"), ("kesempurnaan", "sempurna"), ("seindah", "indah"),
        ("penyebab", "sebab"), ("kecelakaan", "celaka"), ("disebabkan", "sebab"),
        ("pembelajaran", "ajar"), ("meningkatkan", "tingkat"), ("pengolahan", "olah"),
        ("pencarian", "cari"), ("kemiripan", "mirip"), ("pengukuran", "ukur"),
        ("penambangan", "tambang"), ("klasifikasi", "klasifikasi"),
        ("bukukah", "buku"), ("bukunya", "buku"), ("menyapukan", "sapu"),
    ]
    failures = [(w, exp, stemmer.stem(w)) for w, exp in cases if stemmer.stem(w) != exp]
    assert not failures, f"Nazief & Adriani mismatch: {failures}"
    print(f"[OK] Nazief & Adriani Stemmer ({len(stemmer.dictionary)} kata kamus): {len(cases)}/{len(cases)} contoh lulus 100%.")


def test_vsm_slide_case():
    vsm = VectorSpaceModel()
    docs = [
        DocumentInfo("D1.txt", "D1.txt", "txt", 10, "", "Penyebab Kecelakaan itu disebabkan oleh kecelakaan kecelakaan celaka"),
        DocumentInfo("D2.txt", "D2.txt", "txt", 10, "", "Kecelakaan Sukhoi disebabkan oleh kecelakaan antar kecelakaan Sukhoi sukhoi"),
    ]
    res = vsm.search(docs, "Penyebab Kecelakaan Sukhoi", weighting="tf")
    by_id = {r["doc_id"]: r["similarity"] for r in res["rankings"]}
    print(f"[OK] VSM Slide Case (Sukhoi): D1={by_id['D1']:.4f}, D2={by_id['D2']:.4f}")
    assert abs(by_id["D1"] - 0.7746) < 0.001 and abs(by_id["D2"] - 0.9272) < 0.001


def test_folders_and_api():
    client = app.test_client()
    assert client.get("/").status_code == 200

    r_folders = client.get("/api/folders").get_json()
    assert r_folders["ok"] and len(r_folders["folders"]) >= 1
    print(f"[OK] /api/folders: {len(r_folders['folders'])} folder ditemukan:")
    for f in r_folders["folders"]:
        st = f["index_status"]
        print(f"  - {f['name']}: {f['file_count']} file ({f['size_readable']}) | indeks {st['indexed']}/{st['total']}")

    target_folder = r_folders["folders"][0]["path"]
    t0 = time.perf_counter()
    r_files = client.get(f"/api/files?folder={target_folder}").get_json()
    assert r_files["ok"] and r_files["count"] > 0
    print(f"[OK] /api/files ({r_folders['folders'][0]['name']}): {r_files['count']} file dimuat dalam {time.perf_counter()-t0:.3f}s")

    first_file = r_files["files"][0]["filename"]
    r_doc = client.get(f"/api/document?folder={target_folder}&filename={first_file}").get_json()
    assert r_doc["ok"] and r_doc["preprocessing"]["unique_root_count"] > 5
    print(f"[OK] /api/document ({first_file}): {r_doc['document']['word_count']} kata, {r_doc['preprocessing']['unique_root_count']} kata dasar unik")

    r_stem = client.post("/api/stem-word", json={"text": "memperkecil pembelajaran perhitungan"}).get_json()
    assert r_stem["ok"] and len(r_stem["results"]) == 3

    query = "pembelajaran daring pandemi covid"
    t1 = time.perf_counter()
    r_search = client.post("/api/search", json={"query": query, "weighting": "tf", "folder": target_folder}).get_json()
    assert r_search["ok"]
    res = r_search["result"]
    print(f"[OK] /api/search ('{query}'): {res['relevant_count']}/{res['document_count']} relevan dalam {time.perf_counter()-t1:.3f}s")
    for row in res["rankings"][:5]:
        print(f"  #{row['rank']} {row['doc_id']} ({row['filename'][:50]}): CosSim={row['similarity']:.6f}")


if __name__ == "__main__":
    test_nazief_adriani_examples()
    test_vsm_slide_case()
    test_folders_and_api()
    print("\nSEMUA PENGUJIAN BERHASIL!")
