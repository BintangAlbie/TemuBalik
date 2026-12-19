"""
Modul Preprocessing Teks Bahasa Indonesia (TextPreprocessor)
Tahapan sesuai materi kuliah:
1. Case Folding   : Mengubah seluruh huruf menjadi huruf kecil (lowercase) dan membersihkan tanda baca/angka.
2. Tokenizing     : Memecah teks menjadi daftar kata (token).
3. Filtering      : Menghapus kata-kata tidak penting (Stopword Removal).
4. Stemming       : Mengubah kata berimbuhan menjadi kata dasar menggunakan Algoritma Nazief & Adriani Stemmer.

Menghasilkan:
- Output setiap tahap preprocessing
- Daftar kata dasar dan frekuensi kemunculannya
- Jejak (trace) hasil stemming untuk setiap kata
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from typing import Dict, List

from .nazief_adriani import NaziefAdrianiStemmer, StemResult
from .stopwords_id import INDONESIAN_STOPWORDS


@dataclass
class PreprocessingResult:
    """Menyimpan seluruh output tahapan preprocessing dari satu teks."""
    original_text: str
    case_folded: str
    tokens: List[str]
    removed_stopwords: List[str]
    filtered_tokens: List[str]
    stemmed_tokens: List[str]
    stemming_details: List[StemResult]
    unique_stemming_map: List[dict]
    root_word_counts: List[dict]
    term_frequencies: Dict[str, int]

    def to_dict(self) -> dict:
        return {
            "original_text": self.original_text,
            "case_folded": self.case_folded,
            "tokens": self.tokens,
            "token_count": len(self.tokens),
            "removed_stopwords": self.removed_stopwords,
            "removed_stopword_count": len(self.removed_stopwords),
            "filtered_tokens": self.filtered_tokens,
            "filtered_count": len(self.filtered_tokens),
            "stemmed_tokens": self.stemmed_tokens,
            "stemmed_count": len(self.stemmed_tokens),
            "unique_root_count": len(self.term_frequencies),
            "stemming_details": [s.to_dict() for s in self.stemming_details],
            "unique_stemming_map": self.unique_stemming_map,
            "root_word_counts": self.root_word_counts,
            "term_frequencies": self.term_frequencies,
        }


class TextPreprocessor:
    """Pipeline preprocessing dokumen & query berbahasa Indonesia."""

    def __init__(self, custom_stopwords: frozenset | None = None):
        self.stopwords = custom_stopwords if custom_stopwords is not None else INDONESIAN_STOPWORDS
        self.stemmer = NaziefAdrianiStemmer()

    @staticmethod
    def case_folding(text: str) -> str:
        """
        Mengubah semua karakter menjadi huruf kecil (lowercase)
        serta menghapus angka, tanda baca, dan karakter non-alfabet.
        """
        lowered = text.lower()
        # Ganti karakter non-alfabet dengan spasi agar kata tidak menyatu
        cleaned = re.sub(r"[^a-z\s]", " ", lowered)
        # Rapikan spasi ganda
        return re.sub(r"\s+", " ", cleaned).strip()

    @staticmethod
    def tokenizing(text: str) -> List[str]:
        """Memecah kalimat hasil case folding menjadi list token berdasarkan spasi."""
        if not text:
            return []
        return [tok for tok in text.split() if len(tok) > 1]

    def filtering(self, tokens: List[str]) -> tuple[List[str], List[str]]:
        """
        Menghapus kata yang termasuk dalam daftar stopword (stoplist).
        Mengembalikan (filtered_tokens, removed_stopwords).
        """
        filtered: List[str] = []
        removed: List[str] = []
        for token in tokens:
            if token in self.stopwords:
                removed.append(token)
            else:
                filtered.append(token)
        return filtered, removed

    def stemming(self, tokens: List[str]) -> tuple[List[str], List[StemResult]]:
        """
        Melakukan stemming Nazief & Adriani pada setiap token hasil filtering.
        """
        stemmed_tokens: List[str] = []
        details: List[StemResult] = []
        for token in tokens:
            res = self.stemmer.stem_with_trace(token)
            if res.stemmed:
                stemmed_tokens.append(res.stemmed)
                details.append(res)
        return stemmed_tokens, details

    def process(self, text: str) -> PreprocessingResult:
        """Menjalankan seluruh pipeline preprocessing secara berurutan."""
        case_folded = self.case_folding(text)
        tokens = self.tokenizing(case_folded)
        filtered_tokens, removed_stopwords = self.filtering(tokens)
        stemmed_tokens, stemming_details = self.stemming(filtered_tokens)

        # Pemetaan unik kata sebelum stemming -> kata dasar + jumlah kemunculan
        pair_counter = Counter((d.original, d.stemmed) for d in stemming_details)
        seen_orig: Dict[str, StemResult] = {}
        for d in stemming_details:
            if d.original not in seen_orig:
                seen_orig[d.original] = d

        unique_stemming_map = []
        for (orig, stem), freq in sorted(
            pair_counter.items(), key=lambda x: (-x[1], x[0][0])
        ):
            detail = seen_orig[orig]
            unique_stemming_map.append({
                "original": orig,
                "stemmed": stem,
                "changed": orig != stem,
                "count": freq,
                "steps": [
                    {
                        "stage": s.stage,
                        "rule": s.rule,
                        "before": s.before,
                        "after": s.after,
                    }
                    for s in detail.steps
                ],
            })

        # Frekuensi kata dasar (urut dari terbanyak lalu alfabetis)
        tf_counter = Counter(stemmed_tokens)
        root_word_counts = [
            {"term": term, "count": count}
            for term, count in sorted(tf_counter.items(), key=lambda x: (-x[1], x[0]))
        ]

        return PreprocessingResult(
            original_text=text,
            case_folded=case_folded,
            tokens=tokens,
            removed_stopwords=removed_stopwords,
            filtered_tokens=filtered_tokens,
            stemmed_tokens=stemmed_tokens,
            stemming_details=stemming_details,
            unique_stemming_map=unique_stemming_map,
            root_word_counts=root_word_counts,
            term_frequencies=dict(tf_counter),
        )
