"""
Script utilitas untuk melakukan pre-indexing seluruh subfolder uji di dalam documents/
(Folder 1 s.d. Folder 5) secara paralel sehingga pengujian VSM di Web App berlangsung instan.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ir_engine import CorpusIndex, DocumentReader, TextPreprocessor


def main() -> None:
    docs_root = ROOT / "documents"
    cache_dir = ROOT / ".index_cache"
    prep = TextPreprocessor()
    index = CorpusIndex(preprocessor=prep, cache_dir=cache_dir)

    subfolders = DocumentReader.list_subfolders(str(docs_root))
    print(f"Ditemukan {len(subfolders)} folder di {docs_root}:")
    for sub in subfolders:
        print(f"\nMengindeks {sub['name']} ({sub['file_count']} file, {sub['size_readable']})...")
        docs, stats, err = index.get_or_build_index(sub["path"])
        if err:
            print(f"  ERROR: {err}")
            continue
        err_count = sum(1 for d in docs if d.get("error"))
        print(
            f"  Selesai: {stats['total_files']} dokumen "
            f"(baru={stats['newly_indexed']}, cache={stats['from_cache']}, error={err_count}) "
            f"dalam {stats['elapsed_seconds']}s"
        )


if __name__ == "__main__":
    main()
