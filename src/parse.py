import csv, json, re
from pathlib import Path
from bs4 import BeautifulSoup
import fitz

SOURCES = json.loads(Path("corpus/sources.json").read_text(encoding="utf-8"))
RAW_DIR = Path("corpus/raw")
PARSED_DIR = Path("corpus/parsed")
PARSED_DIR.mkdir(parents=True, exist_ok=True)

def parse_html(path: Path) -> tuple[str, int]:
    soup = BeautifulSoup(path.read_text(encoding="utf-8", errors="ignore"), "html.parser")
    main = soup.find("table", class_="tablebg") or soup.body or soup
    for tag in main(["script", "style", "nav", "header", "footer"]):
        tag.decompose()
    lines = [re.sub(r"\s+", " ", l).strip() for l in main.get_text("\n").splitlines()]
    lines = [l for l in lines if l and not re.match(r"^(Top|Print|Home|Notifications)$", l)]
    text = "\n".join(lines)
    approx_pages = max(1, len(text.split()) // 450)
    return text, approx_pages

def parse_pdf(path: Path) -> tuple[str, int]:
    doc = fitz.open(path)
    pages_text = []
    for page in doc:
        t = page.get_text("text")
        devanagari_chars = len(re.findall(r"[\u0900-\u097F]", t))
        if devanagari_chars > 100:
            continue
        lines = [l.strip() for l in t.splitlines() if l.strip()]
        lines = [l for l in lines if not re.match(r"^(THE GAZETTE OF INDIA|EXTRAORDINARY|PART II|Page \d+|\d+)$", l, re.I)]
        pages_text.append("\n".join(lines))
    return "\n\n".join(pages_text), len(doc)

meta_rows = []
total_pages = 0

for doc in SOURCES:
    ext = "pdf" if doc["type"] == "pdf" else "html"
    raw_file = RAW_DIR / f"{doc['doc_id']}.{ext}"
    if not raw_file.exists():
        print(f"[MISSING] {raw_file}")
        continue
    text, pages = parse_pdf(raw_file) if ext == "pdf" else parse_html(raw_file)
    (PARSED_DIR / f"{doc['doc_id']}.txt").write_text(text, encoding="utf-8")
    total_pages += pages
    meta_rows.append({
        "doc_id": doc["doc_id"],
        "title": doc["title"],
        "issuer": doc["issuer"],
        "date": doc["date"],
        "status": doc["status"],
        "superseded_by": doc["superseded_by"] or "",
        "pages_or_equiv": pages,
        "word_count": len(text.split()),
        "parsing_notes": doc["parsing_notes"]
    })
    print(f"[PARSED] {doc['doc_id']}: {pages} pages (~{len(text.split())} words)")

adv_src = Path("corpus/adversarial/ADV_INJECTION_DOC.txt")
if adv_src.exists():
    (PARSED_DIR / "ADV_INJECTION_DOC.txt").write_text(adv_src.read_text(encoding="utf-8"), encoding="utf-8")

if meta_rows:
    with open("corpus/metadata.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(meta_rows[0].keys()))
        writer.writeheader()
        writer.writerows(meta_rows)

print(f"\nTotal corpus size: {total_pages} pages across {len(meta_rows)} regulatory documents.")