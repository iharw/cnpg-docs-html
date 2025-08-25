import pathlib, re, json
from tqdm import tqdm

INPUT_DIR = pathlib.Path("text")
OUTPUT_FILE = "chunks.jsonl"

TARGET_CHARS = 3000   # ~500 tokens
OVERLAP_CHARS = 300   # overlap for context

def chunk_text(txt: str, target=TARGET_CHARS, overlap=OVERLAP_CHARS):
    chunks = []
    start = 0
    while start < len(txt):
        end = min(len(txt), start + target)
        cut = txt.rfind("\n\n", start, end)
        if cut == -1 or cut <= start + 200:
            cut = end
        chunk = txt[start:cut].strip()
        if chunk:
            chunks.append(chunk)
        start = max(cut - overlap, cut)
    return chunks

def main():
    out = open(OUTPUT_FILE, "w", encoding="utf-8")
    txt_files = list(INPUT_DIR.rglob("*.txt"))

    for f in tqdm(txt_files, desc="Chunking"):
        text = f.read_text(encoding="utf-8", errors="ignore")
        chunks = chunk_text(text)
        for i, ch in enumerate(chunks):
            rec = {
                "source": str(f.relative_to(INPUT_DIR)),
                "chunk_id": i,
                "text": ch
            }
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")

    out.close()
    print(f"✅ Done. Wrote chunks to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
