from pathlib import Path
from retrieve import RegulatoryRetriever
from generate import generate_answer

QUERIES = [
    "Which RBI circular currently governs digital lending, and what happened to the September 2022 Digital Lending Guidelines and June 2023 DLG Guidelines?",
    "What is the minimum cooling-off period required for digital loans, and are Digital Lending Apps required to be reported to a public RBI directory?",
]

def main():
    ret = RegulatoryRetriever(strategy="B", use_reranker=True)
    lines = ["# Superseded vs. Active Circular Handling Demonstration\n"]

    for q in QUERIES:
        lines.append(f"## Query: {q}\n")

        # 1. Without version filtering (stale 2022/2023 chunks can leak in)
        unfiltered = ret.retrieve(q, mode="hybrid", top_k=5, exclude_superseded=False)
        ans_unfiltered = generate_answer(q, unfiltered)
        lines.append("### 1. Without Superseded Filtering (`exclude_superseded=False`)")
        lines.append(f"- **Retrieved Docs:** `{[c['doc_id'] + ' (' + c['status'] + ')' for c in unfiltered]}`")
        lines.append(f"- **Answer:** {ans_unfiltered['answer']}\n")

        # 2. With version filtering (production default)
        filtered = ret.retrieve(q, mode="hybrid", top_k=5, exclude_superseded=True)
        ans_filtered = generate_answer(q, filtered)
        lines.append("### 2. With Superseded Filtering (`exclude_superseded=True` — Default)")
        lines.append(f"- **Retrieved Docs:** `{[c['doc_id'] + ' (' + c['status'] + ')' for c in filtered]}`")
        lines.append(f"- **Answer:** {ans_filtered['answer']}\n")
        lines.append("---\n")

    out = Path("results/superseded_demo.md")
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Saved superseded circular comparison to {out}")

if __name__ == "__main__":
    main()