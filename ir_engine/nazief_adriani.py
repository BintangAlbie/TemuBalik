"""
Implementasi Algoritma Nazief & Adriani Stemmer untuk Bahasa Indonesia.
Referensi:
- Bobby Nazief & Mirna Adriani (1996), Universitas Indonesia.
- Materi Kuliah Preprocessing Dokumen Text (Dr. Jasman Pardede, S.Si., M.T., Slide 24-29).

Langkah-langkah Algoritma Nazief & Adriani:
1. Cek kata pada kamus kata dasar (29.932 kata dasar Bahasa Indonesia).
   Jika ditemukan, kata tersebut adalah kata dasar -> berhenti.
2. Hapus Inflectional Suffix berupa partikel (-lah, -kah, -tah, -pun) -> cek kamus.
3. Hapus Inflectional Possessive Pronoun (-ku, -mu, -nya) -> cek kamus.
4. Hapus Derivational Suffix (-i, -kan, -an) -> cek kamus.
5. Hapus Derivational Prefix (di-, ke-, se-, me-, pe-, be-, te-) secara berulang
   (multi-prefix hingga 3 kali) dengan memperhatikan aturan peluluhan huruf awal
   (k, p, t, s) dan aturan kombinasi prefiks-sufiks yang diperbolehkan -> cek kamus.
6. Jika seluruh langkah selesai namun kata tidak ditemukan di kamus, lakukan
   pencocokan ulang (backtrack/recoding); jika tetap tidak ditemukan, kembalikan
   kata asalnya.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import FrozenSet, List, Optional, Tuple

VOWELS = frozenset("aiueo")
DEFAULT_DICT_PATH = Path(__file__).resolve().parent / "data" / "kata_dasar.txt"

# Kombinasi prefiks dan sufiks yang tidak diperbolehkan dalam Bahasa Indonesia
DISALLOWED_COMBINATIONS = {
    ("be", "i"),
    ("di", "an"),
    ("ke", "i"),
    ("ke", "kan"),
    ("me", "an"),
    ("se", "i"),
    ("se", "kan"),
    ("te", "an"),
}


@dataclass
class StemStep:
    """Mencatat satu langkah transformasi stemming Nazief & Adriani."""
    stage: str
    rule: str
    before: str
    after: str


@dataclass
class StemResult:
    """Hasil stemming lengkap beserta jejak langkah dan status kamus."""
    original: str
    stemmed: str
    found_in_dict: bool = False
    steps: List[StemStep] = field(default_factory=list)

    @property
    def changed(self) -> bool:
        return self.original != self.stemmed

    def to_dict(self) -> dict:
        return {
            "original": self.original,
            "stemmed": self.stemmed,
            "changed": self.changed,
            "found_in_dict": self.found_in_dict,
            "steps": [
                {
                    "stage": s.stage,
                    "rule": s.rule,
                    "before": s.before,
                    "after": s.after,
                }
                for s in self.steps
            ],
        }


class NaziefAdrianiStemmer:
    """Algoritma Nazief & Adriani Stemmer berbasis kamus kata dasar Bahasa Indonesia."""

    def __init__(self, dict_path: Path | str | None = None):
        path = Path(dict_path) if dict_path else DEFAULT_DICT_PATH
        self.dictionary: FrozenSet[str] = self._load_dictionary(path)
        self._cache: dict[str, StemResult] = {}

    @staticmethod
    def _load_dictionary(path: Path) -> FrozenSet[str]:
        if not path.exists():
            raise FileNotFoundError(f"Kamus kata dasar tidak ditemukan: {path}")
        words = {
            line.strip().lower()
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        }
        return frozenset(words)

    def in_dictionary(self, word: str) -> bool:
        return word in self.dictionary

    @staticmethod
    def _is_vowel(ch: str) -> bool:
        return bool(ch) and ch in VOWELS

    @staticmethod
    def _remove_particle(word: str) -> Tuple[str, Optional[str]]:
        """Langkah 2: Hapus partikel (-lah, -kah, -tah, -pun)."""
        for suffix in ("lah", "kah", "tah", "pun"):
            if word.endswith(suffix) and len(word) > len(suffix) + 2:
                return word[: -len(suffix)], suffix
        return word, None

    @staticmethod
    def _remove_possessive(word: str) -> Tuple[str, Optional[str]]:
        """Langkah 3: Hapus kata ganti milik (-ku, -mu, -nya)."""
        for suffix in ("nya", "ku", "mu"):
            if word.endswith(suffix) and len(word) > len(suffix) + 2:
                return word[: -len(suffix)], suffix
        return word, None

    @staticmethod
    def _remove_derivational_suffix(word: str) -> Tuple[str, Optional[str]]:
        """Langkah 4: Hapus akhiran (-kan, -an, -i)."""
        for suffix in ("kan", "an", "i"):
            if word.endswith(suffix) and len(word) > len(suffix) + 2:
                return word[: -len(suffix)], suffix
        return word, None

    @classmethod
    def _prefix_candidates(cls, word: str) -> List[Tuple[str, str, str]]:
        """
        Menghasilkan kandidat pemotongan satu awalan (Langkah 5) dalam format:
        (kata_hasil, kelompok_prefiks, label_aturan).
        Mencakup awalan plain (di-, ke-, se-) dan complex (me-, pe-, be-, te-)
        beserta aturan peluluhan huruf awal (k, p, t, s).
        """
        candidates: List[Tuple[str, str, str]] = []
        if len(word) <= 3:
            return candidates

        # 1. Plain prefixes: di-, ke-, se-
        for pref in ("di", "ke", "se"):
            if word.startswith(pref) and len(word) > len(pref) + 2:
                candidates.append((word[len(pref):], pref, f"{pref}- -> hapus"))

        # 2. Awalan me- (meng-, meny-, men-, mem-, me-)
        if word.startswith("meng") and len(word) > 5:
            rest = word[4:]
            candidates.append((rest, "me", "meng- -> hapus"))
            if cls._is_vowel(rest[0]):
                candidates.append(("k" + rest, "me", "meng- + V -> k"))
        elif word.startswith("meny") and len(word) > 5 and cls._is_vowel(word[4]):
            candidates.append(("s" + word[4:], "me", "meny- + V -> s"))
        elif word.startswith("men") and len(word) > 4:
            rest = word[3:]
            if cls._is_vowel(rest[0]):
                candidates.append(("t" + rest, "me", "men- + V -> t"))
                candidates.append((rest, "me", "men- -> hapus"))
            else:
                candidates.append((rest, "me", "men- -> hapus"))
        elif word.startswith("mem") and len(word) > 4:
            rest = word[3:]
            if cls._is_vowel(rest[0]):
                candidates.append(("p" + rest, "me", "mem- + V -> p"))
                candidates.append((rest, "me", "mem- -> hapus"))
            else:
                candidates.append((rest, "me", "mem- -> hapus"))
                candidates.append(("p" + rest, "me", "mem- -> p"))
        elif word.startswith("me") and len(word) > 4:
            candidates.append((word[2:], "me", "me- -> hapus"))

        # 3. Awalan pe- (peng-, peny-, pen-, pem-, per-, pel-, pe-)
        if word.startswith("peng") and len(word) > 5:
            rest = word[4:]
            candidates.append((rest, "pe", "peng- -> hapus"))
            if cls._is_vowel(rest[0]):
                candidates.append(("k" + rest, "pe", "peng- + V -> k"))
        elif word.startswith("peny") and len(word) > 5 and cls._is_vowel(word[4]):
            candidates.append(("s" + word[4:], "pe", "peny- + V -> s"))
        elif word.startswith("pen") and len(word) > 4:
            rest = word[3:]
            if cls._is_vowel(rest[0]):
                candidates.append(("t" + rest, "pe", "pen- + V -> t"))
                candidates.append((rest, "pe", "pen- -> hapus"))
            else:
                candidates.append((rest, "pe", "pen- -> hapus"))
        elif word.startswith("pem") and len(word) > 4:
            rest = word[3:]
            if cls._is_vowel(rest[0]):
                candidates.append(("p" + rest, "pe", "pem- + V -> p"))
                candidates.append((rest, "pe", "pem- -> hapus"))
            else:
                candidates.append((rest, "pe", "pem- -> hapus"))
                candidates.append(("p" + rest, "pe", "pem- -> p"))
        elif word.startswith("per") and len(word) > 5:
            candidates.append((word[3:], "pe", "per- -> hapus"))
            candidates.append(("r" + word[3:], "pe", "pe- -> r"))
        elif word.startswith("pel") and word[3:] == "ajar":
            candidates.append(("ajar", "pe", "pel- + ajar -> ajar"))
        elif word.startswith("pe") and len(word) > 4:
            candidates.append((word[2:], "pe", "pe- -> hapus"))

        # 4. Awalan be- (ber-, bel-, be-)
        if word.startswith("ber") and len(word) > 5:
            candidates.append((word[3:], "be", "ber- -> hapus"))
            candidates.append(("r" + word[3:], "be", "be- -> r"))
        elif word.startswith("bel") and word[3:] == "ajar":
            candidates.append(("ajar", "be", "bel- + ajar -> ajar"))
        elif word.startswith("be") and len(word) > 4:
            candidates.append((word[2:], "be", "be- -> hapus"))

        # 5. Awalan te- (ter-, te-)
        if word.startswith("ter") and len(word) > 5:
            candidates.append((word[3:], "te", "ter- -> hapus"))
            candidates.append(("r" + word[3:], "te", "te- -> r"))
        elif word.startswith("te") and len(word) > 4:
            candidates.append((word[2:], "te", "te- -> hapus"))

        return candidates

    def _strip_prefixes_recursive(
        self,
        word: str,
        removed_suffix: Optional[str],
        depth: int,
        trail: List[StemStep],
        used_groups: set[str],
    ) -> Optional[Tuple[str, List[StemStep]]]:
        """
        Langkah 5: Pemotongan multi-prefix rekursif (maksimal 3 prefiks)
        dengan validasi kamus dan kombinasi prefiks-sufiks.
        """
        if self.in_dictionary(word):
            return word, trail

        if depth >= 3:
            return None

        for next_word, group, rule in self._prefix_candidates(word):
            # Hindari pemotongan prefiks kelompok sama berturut-turut kecuali pe- setelah me-/di-/ke-
            if group in used_groups and group not in ("pe",):
                continue
            # Cek aturan kombinasi prefiks-sufiks terlarang pada prefiks pertama
            if depth == 0 and removed_suffix and (group, removed_suffix) in DISALLOWED_COMBINATIONS:
                continue

            next_trail = trail + [StemStep(f"5. Hapus Awalan (ke-{depth + 1})", rule, word, next_word)]
            if self.in_dictionary(next_word):
                return next_word, next_trail

            res = self._strip_prefixes_recursive(
                next_word,
                removed_suffix,
                depth + 1,
                next_trail,
                used_groups | {group},
            )
            if res is not None:
                return res

        return None

    def stem_with_trace(self, word: str) -> StemResult:
        """
        Menjalankan Algoritma Nazief & Adriani pada satu kata dan mengembalikan
        kata dasar beserta jejak setiap langkah.
        """
        clean_word = re.sub(r"[^a-z]", "", word.lower())
        if not clean_word:
            return StemResult(original=word, stemmed="", found_in_dict=False, steps=[])

        cached = self._cache.get(clean_word)
        if cached is not None:
            return cached

        result = self._stem_clean(clean_word)
        self._cache[clean_word] = result
        return result

    def _stem_clean(self, clean_word: str) -> StemResult:

        # Langkah 1: Cek langsung di kamus kata dasar
        if self.in_dictionary(clean_word):
            return StemResult(
                original=clean_word,
                stemmed=clean_word,
                found_in_dict=True,
                steps=[],
            )

        steps: List[StemStep] = []
        current = clean_word

        # Langkah 2: Hapus Inflectional Particle (-lah, -kah, -tah, -pun)
        after_part, part = self._remove_particle(current)
        if part:
            steps.append(StemStep("2. Hapus Partikel", f"-{part} -> hapus", current, after_part))
            current = after_part
            if self.in_dictionary(current):
                return StemResult(clean_word, current, True, steps)

        # Langkah 3: Hapus Inflectional Possessive Pronoun (-ku, -mu, -nya)
        after_poss, poss = self._remove_possessive(current)
        if poss:
            steps.append(StemStep("3. Hapus Kata Ganti Milik", f"-{poss} -> hapus", current, after_poss))
            current = after_poss
            if self.in_dictionary(current):
                return StemResult(clean_word, current, True, steps)

        # Simpan state sebelum pemotongan derivational suffix untuk keperluan backtrack
        before_ds_word = current
        before_ds_steps = list(steps)

        # Langkah 4: Hapus Derivational Suffix (-kan, -an, -i)
        after_ds, ds = self._remove_derivational_suffix(current)
        if ds:
            ds_steps = before_ds_steps + [
                StemStep("4. Hapus Akhiran", f"-{ds} -> hapus", current, after_ds)
            ]
            if self.in_dictionary(after_ds):
                return StemResult(clean_word, after_ds, True, ds_steps)

            # Langkah 5 (jalur utama): Hapus prefiks setelah akhiran dihapus
            pref_res = self._strip_prefixes_recursive(after_ds, ds, 0, ds_steps, set())
            if pref_res is not None:
                return StemResult(clean_word, pref_res[0], True, pref_res[1])

            # Khusus akhiran -kan: coba jika sebenarnya hanya akhiran -an (huruf 'k' milik kata dasar)
            if ds == "kan" and len(current) > 4:
                alt_an = current[:-2]
                alt_steps = before_ds_steps + [
                    StemStep("4. Hapus Akhiran (Alternatif)", "-an -> hapus", current, alt_an)
                ]
                if self.in_dictionary(alt_an):
                    return StemResult(clean_word, alt_an, True, alt_steps)
                pref_alt = self._strip_prefixes_recursive(alt_an, "an", 0, alt_steps, set())
                if pref_alt is not None:
                    return StemResult(clean_word, pref_alt[0], True, pref_alt[1])

        # Langkah 5/6 (Backtrack): Coba hapus prefiks TANPA menghapus akhiran (mis. "membela", "berjalan", "memperkecil")
        pref_only = self._strip_prefixes_recursive(before_ds_word, None, 0, before_ds_steps, set())
        if pref_only is not None:
            return StemResult(clean_word, pref_only[0], True, pref_only[1])

        # Langkah 6: Tidak ditemukan di kamus -> kembalikan kata asli
        return StemResult(
            original=clean_word,
            stemmed=clean_word,
            found_in_dict=False,
            steps=[],
        )

    def stem(self, word: str) -> str:
        """Mengembalikan kata dasar (string) dari satu kata."""
        return self.stem_with_trace(word).stemmed
