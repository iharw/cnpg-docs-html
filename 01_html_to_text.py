import argparse, re, pathlib, sys
from bs4 import BeautifulSoup
from readability import Document
from tqdm import tqdm

def html_to_clean_text(html: str) -> str:
    try:
        doc = Document(html)
        main_html = doc.summary(html_partial=True)
        soup = BeautifulSoup(main_html, "lxml")
    except Exception:
        soup = BeautifulSoup(html, "lxml")

    for t in soup(["script","style","svg","noscript","iframe"]):
        t.decompose()
    for t in soup.find_all(["nav","aside","footer","header"]):
        t.decompose()

    for pre in soup.find_all("pre"):
        pre.string = "\n```\n" + pre.get_text("\n", strip=False) + "\n```\n"

    for level in range(6,0,-1):
        for h in soup.find_all(f"h{level}"):
            txt = h.get_text(" ", strip=True)
            h.string = f"\n{'#'*level} {txt}\n"

    for a in soup.find_all("a"):
        txt = a.get_text(" ", strip=True)
        href = (a.get("href") or "").strip()
        if href and not href.startswith("#") and not href.startswith("javascript:"):
            a.string = f"{txt} ({href})" if txt else href
        else:
            a.string = txt

    text = soup.get_text("\n", strip=True)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text

def write_text_for_html(in_path: pathlib.Path, out_root: pathlib.Path, docs_root: pathlib.Path):
    rel = in_path.relative_to(docs_root)
    out_path = out_root / rel.with_suffix(".txt")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    raw = in_path.read_text(encoding="utf-8", errors="ignore")
    txt = html_to_clean_text(raw)

    header = f"SOURCE: {rel.as_posix()}\n"
    out_path.write_text(header + "\n" + txt, encoding="utf-8")

def main():
    ap = argparse.ArgumentParser(description="Convert HTML docs to clean text.")
    ap.add_argument("--in", dest="in_dir", default="docs", help="Input docs root (HTML).")
    ap.add_argument("--out", dest="out_dir", default="text", help="Output root for .txt.")
    args = ap.parse_args()

    docs_root = pathlib.Path(args.in_dir)
    out_root  = pathlib.Path(args.out_dir)

    html_files = [p for p in docs_root.rglob("*.html")]
    if not html_files:
        print(f"No HTML files under {docs_root}", file=sys.stderr)
        sys.exit(1)

    for p in tqdm(html_files, desc="Converting"):
        write_text_for_html(p, out_root, docs_root)

    print(f"\nDone. Wrote .txt files under {out_root.resolve()}.")

if __name__ == "__main__":
    main()
