import json, pickle
from pathlib import Path
import numpy as np
import faiss
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

CHUNK_DIR = Path("data/chunks")
INDEX_DIR = Path("data/index")
INDEX_DIR.mkdir(parents=True, exist_ok=True)

model = SentenceTransformer("BAAI/bge-base-en-v1.5", cache_folder=".cache")

for strat in ["A", "B"]:
    chunks = [json.loads(l) for l in (CHUNK_DIR / f"chunks_{strat}.jsonl").read_text(encoding="utf-8").splitlines()]
    passages = [f"{c['title']} | {c['section_heading']}\n{c['text']}" for c in chunks]
    
    embs = model.encode(passages, normalize_embeddings=True, show_progress_bar=True, batch_size=32)
    embs = np.asarray(embs, dtype="float32")
    index = faiss.IndexFlatIP(embs.shape[1])
    index.add(embs)
    faiss.write_index(index, str(INDEX_DIR / f"faiss_{strat}.index"))

    tokenized = [p.lower().split() for p in passages]
    bm25 = BM25Okapi(tokenized)
    with open(INDEX_DIR / f"bm25_{strat}.pkl", "wb") as f:
        pickle.dump(bm25, f)

    print(f"[INDEXED] Strategy {strat}: {len(chunks)} chunks")