import json, pickle
from pathlib import Path
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer, CrossEncoder

CHUNK_DIR = Path("data/chunks")
INDEX_DIR = Path("data/index")

class RegulatoryRetriever:
    def __init__(self, strategy: str = "B", use_reranker: bool = False):
        self.strategy = strategy
        self.chunks = [
            json.loads(line)
            for line in (CHUNK_DIR / f"chunks_{strategy}.jsonl").read_text(encoding="utf-8").splitlines()
        ]
        self.index = faiss.read_index(str(INDEX_DIR / f"faiss_{strategy}.index"))
        with open(INDEX_DIR / f"bm25_{strategy}.pkl", "rb") as f:
            self.bm25 = pickle.load(f)

        self.embedder = SentenceTransformer("BAAI/bge-base-en-v1.5", cache_folder=".cache")
        self.reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-12-v2", cache_folder=".cache") if use_reranker else None

    def _dense_search(self, query: str, top_n: int = 30) -> list[tuple[int, float]]:
        q_emb = self.embedder.encode([query], normalize_embeddings=True)
        scores, idxs = self.index.search(np.asarray(q_emb, dtype="float32"), top_n)
        return [(int(i), float(s)) for i, s in zip(idxs[0], scores[0]) if i >= 0]

    def _bm25_search(self, query: str, top_n: int = 30) -> list[tuple[int, float]]:
        scores = self.bm25.get_scores(query.lower().split())
        top_idxs = np.argsort(scores)[::-1][:top_n]
        return [(int(i), float(scores[i])) for i in top_idxs if scores[i] > 0]

    def retrieve(
        self,
        query: str,
        mode: str = "hybrid",
        top_k: int = 5,
        exclude_superseded: bool = True
    ) -> list[dict]:
        pool_n = 30
        if mode == "dense":
            ranked = self._dense_search(query, pool_n)
        elif mode == "bm25":
            ranked = self._bm25_search(query, pool_n)
        elif mode == "hybrid":
            dense_res = self._dense_search(query, pool_n)
            bm25_res = self._bm25_search(query, pool_n)
            rrf_k = 60
            scores = {}
            for rank, (idx, _) in enumerate(dense_res):
                scores[idx] = scores.get(idx, 0.0) + 1.0 / (rrf_k + rank + 1)
            for rank, (idx, _) in enumerate(bm25_res):
                scores[idx] = scores.get(idx, 0.0) + 1.0 / (rrf_k + rank + 1)
            ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        else:
            raise ValueError(f"Unknown mode: {mode}")

        candidates = []
        for idx, score in ranked:
            c = dict(self.chunks[idx])
            if exclude_superseded and c.get("status") == "superseded":
                continue
            c["retrieval_score"] = round(score, 5)
            candidates.append(c)
            if len(candidates) >= (20 if self.reranker else top_k):
                break

        if self.reranker and candidates:
            pairs = [(query, f"{c['title']} | {c['section_heading']}\n{c['text']}") for c in candidates]
            r_scores = self.reranker.predict(pairs)
            for c, rs in zip(candidates, r_scores):
                c["rerank_score"] = float(rs)
            candidates.sort(key=lambda x: x["rerank_score"], reverse=True)

        return candidates[:top_k]