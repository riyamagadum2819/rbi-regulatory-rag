import json, re
from pathlib import Path

SOURCES = {d["doc_id"]: d for d in json.loads(Path("corpus/sources.json").read_text(encoding="utf-8"))}
SOURCES["ADV_INJECTION_DOC"] = {
    "doc_id": "ADV_INJECTION_DOC",
    "title": "Circular on Digital Payment Grievance Redressal Timelines",
    "date": "2026-01-01",
    "status": "active",
    "superseded_by": None
}

PARSED_DIR = Path("corpus/parsed")
CHUNK_DIR = Path("data/chunks")
CHUNK_DIR.mkdir(parents=True, exist_ok=True)

HEADING_RE = re.compile(
    r"^(?:CHAPTER\s+[IVXLC0-9]+|Annex(?:ure)?\s*[-–]?\s*[IVXLC0-9A-Z]+|Section\s+\d+|\d+(?:\.\d+){0,3}\.?\s+[A-Z][A-Za-z0-9\s,\-\(\)/]{3,90})$"
)

def split_sections(text: str):
    sections = []
    heading = "General / Introduction"
    buf = []
    for line in text.splitlines():
        if HEADING_RE.match(line) and len(line.split()) <= 15:
            if buf:
                sections.append((heading, " ".join(buf)))
                buf = []
            heading = line
        else:
            buf.append(line)
    if buf:
        sections.append((heading, " ".join(buf)))
    return sections

def make_fixed(sections, meta, size=400, overlap=50):
    stream = [(w, h) for h, txt in sections for w in txt.split()]
    out = []
    step = size - overlap
    for i, start in enumerate(range(0, len(stream), step)):
        win = stream[start : start + size]
        if not win:
            break
        out.append({
            "chunk_id": f"{meta['doc_id']}::A::{i}",
            "doc_id": meta["doc_id"],
            "title": meta["title"],
            "date": meta["date"],
            "status": meta["status"],
            "superseded_by": meta.get("superseded_by"),
            "section_heading": win[0][1],
            "text": " ".join(w for w, _ in win)
        })
    return out

def make_section(sections, meta, max_words=450, overlap=50):
    out = []
    idx = 0
    for h, txt in sections:
        words = txt.split()
        if not words:
            continue
        if len(words) <= max_words:
            out.append({
                "chunk_id": f"{meta['doc_id']}::B::{idx}",
                "doc_id": meta["doc_id"],
                "title": meta["title"],
                "date": meta["date"],
                "status": meta["status"],
                "superseded_by": meta.get("superseded_by"),
                "section_heading": h,
                "text": text if False else txt
            })
            idx += 1
        else:
            step = max_words - overlap
            for start in range(0, len(words), step):
                out.append({
                    "chunk_id": f"{meta['doc_id']}::B::{idx}",
                    "doc_id": meta["doc_id"],
                    "title": meta["title"],
                    "date": meta["date"],
                    "status": meta["status"],
                    "superseded_by": meta.get("superseded_by"),
                    "section_heading": h,
                    "text": " ".join(words[start : start + max_words])
                })
                idx += 1
    return out

chunks_a, chunks_b = [], []
for txt_file in sorted(PARSED_DIR.glob("*.txt")):
    doc_id = txt_file.stem
    if doc_id not in SOURCES:
        continue
    secs = split_sections(txt_file.read_text(encoding="utf-8"))
    chunks_a.extend(make_fixed(secs, SOURCES[doc_id]))
    chunks_b.extend(make_section(secs, SOURCES[doc_id]))

with open(CHUNK_DIR / "chunks_A.jsonl", "w", encoding="utf-8") as fa:
    for c in chunks_a:
        fa.write(json.dumps(c, ensure_ascii=False) + "\n")

with open(CHUNK_DIR / "chunks_B.jsonl", "w", encoding="utf-8") as fb:
    for c in chunks_b:
        fb.write(json.dumps(c, ensure_ascii=False) + "\n")

print(f"Strategy A (fixed 400/50): {len(chunks_a)} chunks")
print(f"Strategy B (section-aware): {len(chunks_b)} chunks")