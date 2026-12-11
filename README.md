# Regulatory Compliance RAG Pipeline (RBI & MeitY)

End-to-end Retrieval-Augmented Generation (RAG) system for Indian digital payments and lending regulations, featuring superseded circular filtering, fixed vs. section-aware chunking ablation, hybrid FAISS + BM25 retrieval with cross-encoder reranking, inline chunk citations, and a 50-question evaluation harness.

## Repository Structure
```text
rbi-rag/
├── corpus/
│   ├── metadata.csv          # 15 RBI & MeitY documents with active/superseded status
│   ├── sources.json          # Official source URLs and document titles
│   ├── raw/                  # Raw regulatory PDFs
│   └── parsed/               # Cleaned plain-text extracts with [PAGE N] markers
├── data/
│   ├── chunks/               # Strategy A (fixed) & Strategy B (section-aware) JSONL chunks
│   └── index/                # FAISS dense indexes & BM25Okapi indexes
├── eval/
│   ├── build_eval_set.py     # Generates the 50-question benchmark dataset
│   └── eval_set.jsonl        # 35 answerable + 10 unanswerable + 5 adversarial questions
├── results/
│   ├── results_table.md      # Final benchmark comparison table
│   ├── superseded_demo.md    # Active (May 2025) vs. repealed (2022/2023) circular demo
│   └── runs_*.jsonl          # Per-question telemetry & answers across all 4 configs
├── src/
│   ├── download.py           # Corpus acquisition
│   ├── parse.py              # PDF text extraction & normalization
│   ├── chunk.py              # Fixed-size vs. section-heading chunkers
│   ├── index.py              # BGE embeddings (FAISS) & BM25 index builder
│   ├── retrieve.py           # Dense, BM25, Hybrid RRF, Reranker & superseded filtering
│   ├── generate.py           # Grounded LLM generation with inline [chunk_id] citations
│   ├── superseded_demo.py    # Side-by-side superseded circular handling check
│   └── evaluate.py           # Automated 50-question evaluation runner
├── WRITEUP.md                # Architecture, methodology, benchmark results & error analysis
├── requirements.txt          # Pinned Python dependencies
└── .env.example              # Environment variable template

```

## Quickstart & Reproduction

```bash
# 1. Create virtual environment & install dependencies
python -m venv .venv
.venv\Scripts\activate        # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt

# 2. Configure Groq API key
copy .env.example .env        # Add your GROQ_API_KEY inside .env

# 3. Run the end-to-end pipeline
python src\download.py
python src\parse.py
python src\chunk.py
python src\index.py
python src\superseded_demo.py
python eval\build_eval_set.py
python src\evaluate.py
```

For full architectural details, chunking & retrieval ablation results, superseded circular handling, and error analysis, see [`WRITEUP.md`](WRITEUP.md).