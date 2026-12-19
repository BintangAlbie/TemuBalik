"""
Modul Vector Space Model (VSM) - Cosine Similarity
Sesuai materi kuliah "Temu Balik Dokumen VSM, GVSM" (Dr. Jasman Pardede, S.Si., M.T.):

Rumus Cosine Similarity:
    CosSim(d_j, q) = (d_j . q) / (|d_j| * |q|)
                   = sum(w_ij * w_iq) / (sqrt(sum(w_ij^2)) * sqrt(sum(w_iq^2)))

Mendukung dua mode pembobotan:
- 'tf'    (default, sesuai contoh perhitungan VSM pada slide kuliah): w_ij = tf_ij
- 'tfidf' (opsional untuk perbandingan): w_ij = tf_ij * (log10(N / df_i) + 1)

Juga mendukung pencarian cepat pada indeks ter-cache (search_from_index)
untuk korpus besar (100+ dokumen PDF per folder).
"""

from __future__ import annotations

import math
from typing import Dict, List

from .document_reader import DocumentInfo
from .preprocessor import PreprocessingResult, TextPreprocessor


class VectorSpaceModel:
    """Implementasi Vector Space Model (VSM) dengan Cosine Similarity."""

    def __init__(self, preprocessor: TextPreprocessor | None = None):
        self.preprocessor = preprocessor or TextPreprocessor()

    def search(
        self,
        documents: List[DocumentInfo],
        query: str,
        weighting: str = "tf",
    ) -> dict:
        """
        Menghitung kemiripan (Cosine Similarity) langsung dari daftar DocumentInfo.
        """
        indexed_docs: List[dict] = []
        for idx, doc in enumerate(documents, start=1):
            if doc.error:
                continue
            prep = self.preprocessor.process(doc.content)
            indexed_docs.append({
                "doc_id": f"D{idx}",
                "filename": doc.filename,
                "extension": doc.extension,
                "size_readable": doc.to_summary_dict()["size_readable"],
                "content_preview": doc.content[:240] + ("..." if len(doc.content) > 240 else ""),
                "total_root_words": len(prep.stemmed_tokens),
                "unique_root_count": len(prep.term_frequencies),
                "term_frequencies": prep.term_frequencies,
                "error": "",
            })
        return self.search_from_index(indexed_docs, query, weighting=weighting)

    def search_from_index(
        self,
        indexed_docs: List[dict],
        query: str,
        weighting: str = "tf",
        max_matrix_docs: int = 15,
        max_matrix_terms: int = 80,
    ) -> dict:
        """
        Menghitung kemiripan (Cosine Similarity) antara query dan seluruh dokumen
        menggunakan data term_frequencies yang sudah terindeks (cepat untuk 100+ PDF).
        """
        weighting = weighting.lower() if weighting in ("tf", "tfidf") else "tf"
        valid_docs = [d for d in indexed_docs if not d.get("error")]

        # 1. Preprocessing query
        query_prep: PreprocessingResult = self.preprocessor.process(query)
        query_tf = query_prep.term_frequencies

        # 2. Hitung Document Frequency (DF) untuk seluruh term di koleksi & query
        df_map: Dict[str, int] = {}
        for item in valid_docs:
            for term in item["term_frequencies"].keys():
                df_map[term] = df_map.get(term, 0) + 1
        for term in query_tf.keys():
            df_map.setdefault(term, 0)

        n_docs = len(valid_docs)
        vocabulary_size = len(df_map)

        # 3. Hitung IDF hanya jika diperlukan (untuk info & mode tfidf)
        idf_map: Dict[str, float] = {}
        for term, df in df_map.items():
            if n_docs > 0 and df > 0:
                idf_map[term] = math.log10(n_docs / df) + 1.0
            else:
                idf_map[term] = 0.0

        # 4. Hitung bobot vektor Query dan |q|
        query_weights: Dict[str, float] = {}
        for term, tf_q in query_tf.items():
            if weighting == "tfidf":
                query_weights[term] = tf_q * idf_map.get(term, 0.0)
            else:
                query_weights[term] = float(tf_q)

        query_norm = math.sqrt(sum(w * w for w in query_weights.values()))

        # 5. Hitung Cosine Similarity untuk seluruh dokumen secara sparse (sangat cepat!)
        rankings: List[dict] = []
        doc_by_id: Dict[str, dict] = {}

        for item in valid_docs:
            doc_id = item["doc_id"]
            doc_by_id[doc_id] = item
            tf_doc: Dict[str, int] = item["term_frequencies"]

            # Norma dokumen |d_j|
            if weighting == "tfidf":
                sq_sum = 0.0
                for term, tf_d in tf_doc.items():
                    w_d = tf_d * idf_map.get(term, 0.0)
                    sq_sum += w_d * w_d
                doc_norm = math.sqrt(sq_sum)
            else:
                doc_norm = math.sqrt(sum(tf_d * tf_d for tf_d in tf_doc.values()))

            # Dot product hanya perlu loop pada term yang ada di query!
            matched_terms = []
            dot_product = 0.0
            for term, w_q in query_weights.items():
                tf_d = tf_doc.get(term, 0)
                if tf_d > 0 and w_q > 0:
                    w_d = (tf_d * idf_map.get(term, 0.0)) if weighting == "tfidf" else float(tf_d)
                    prod = w_d * w_q
                    dot_product += prod
                    matched_terms.append({
                        "term": term,
                        "w_doc": round(w_d, 4),
                        "w_query": round(w_q, 4),
                        "product": round(prod, 4),
                    })

            denominator = doc_norm * query_norm
            similarity = (dot_product / denominator) if denominator > 0 else 0.0

            rankings.append({
                "doc_id": doc_id,
                "filename": item["filename"],
                "extension": item["extension"],
                "size_readable": item["size_readable"],
                "content_preview": item.get("content_preview", ""),
                "unique_root_count": item.get("unique_root_count", len(tf_doc)),
                "total_root_words": item.get("total_root_words", 0),
                "dot_product": round(dot_product, 6),
                "doc_norm": round(doc_norm, 6),
                "query_norm": round(query_norm, 6),
                "denominator": round(denominator, 6),
                "similarity": round(similarity, 6),
                "similarity_percent": round(similarity * 100, 2),
                "matched_terms": matched_terms,
                "relevant": similarity > 0,
            })

        rankings.sort(key=lambda r: (-r["similarity"], r["doc_id"]))
        for rank_idx, r in enumerate(rankings, start=1):
            r["rank"] = rank_idx

        relevant_count = sum(1 for r in rankings if r["relevant"])

        # 6. Bangun matriks Term-Dokumen yang ringkas dan informatif:
        #    - Jika dokumen <= max_matrix_docs, tampilkan semua dokumen sesuai urutan D1..Dn
        #    - Jika dokumen > max_matrix_docs (mis. 100 PDF), tampilkan Top N dokumen peringkat teratas
        if n_docs <= max_matrix_docs:
            matrix_docs = valid_docs
            matrix_truncated_docs = False
        else:
            top_ids = [r["doc_id"] for r in rankings[:max_matrix_docs]]
            matrix_docs = [doc_by_id[did] for did in top_ids]
            matrix_truncated_docs = True

        query_term_set = set(query_tf.keys())
        # Ambil semua term query + top non-query terms berdasarkan DF tertinggi
        other_terms = sorted(
            [t for t in df_map.keys() if t not in query_term_set],
            key=lambda t: (-df_map[t], t),
        )[: max(0, max_matrix_terms - len(query_term_set))]
        selected_terms = sorted(query_term_set) + other_terms

        term_matrix = []
        for term in selected_terms:
            doc_weights_row = {}
            for d_item in matrix_docs:
                tf_d = d_item["term_frequencies"].get(term, 0)
                if tf_d > 0:
                    w = (tf_d * idf_map.get(term, 0.0)) if weighting == "tfidf" else float(tf_d)
                    doc_weights_row[d_item["doc_id"]] = round(w, 4)
                else:
                    doc_weights_row[d_item["doc_id"]] = 0

            term_matrix.append({
                "term": term,
                "in_query": term in query_term_set,
                "df": df_map.get(term, 0),
                "idf": round(idf_map.get(term, 0.0), 4),
                "query_weight": round(query_weights.get(term, 0.0), 4),
                "doc_weights": doc_weights_row,
            })

        return {
            "query": query,
            "weighting": weighting,
            "query_preprocessing": query_prep.to_dict(),
            "document_count": n_docs,
            "relevant_count": relevant_count,
            "vocabulary_size": vocabulary_size,
            "query_norm": round(query_norm, 6),
            "matrix_truncated_docs": matrix_truncated_docs,
            "doc_headers": [
                {"doc_id": item["doc_id"], "filename": item["filename"]}
                for item in matrix_docs
            ],
            "rankings": rankings,
            "term_matrix": term_matrix,
        }
