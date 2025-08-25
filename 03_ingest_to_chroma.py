import json
import chromadb
from chromadb.utils import embedding_functions
from tqdm import tqdm

CHUNKS_FILE = "chunks.jsonl"
PERSIST_DIR = "chroma_db"
COLLECTION_NAME = "cnpg_docs"

def main():
    client = chromadb.PersistentClient(path=PERSIST_DIR)

    # Use a local embedding model (fast, no API key needed)
    embedder = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"  # small & efficient
    )

    # If collection exists, drop it (to avoid duplicate IDs issue)
    try:
        client.delete_collection(COLLECTION_NAME)
        print(f"🗑️ Old collection '{COLLECTION_NAME}' deleted.")
    except Exception:
        pass  # ignore if doesn't exist

    collection = client.create_collection(
        name=COLLECTION_NAME,
        embedding_function=embedder,
        metadata={"source": "CNPG Docs"}
    )

    # Read all lines first
    with open(CHUNKS_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()

    print(f"📄 Found {len(lines)} chunks to ingest.")

    ids, docs, metas = [], [], []
    added = 0

    for line in tqdm(lines, desc="Ingesting"):
        rec = json.loads(line)
        uid = f"{rec['source']}_{rec['chunk_id']}"
        ids.append(uid)
        docs.append(rec["text"])
        metas.append({"source": rec["source"], "chunk": rec["chunk_id"]})

        # flush in batches
        if len(ids) >= 200:
            collection.add(ids=ids, documents=docs, metadatas=metas)
            added += len(ids)
            print(f"✅ Inserted {added} so far...")
            ids, docs, metas = [], [], []

    if ids:
        collection.add(ids=ids, documents=docs, metadatas=metas)
        added += len(ids)
        print(f"✅ Inserted {added} total.")

    print(f"\n🎉 Done. Collection '{COLLECTION_NAME}' now has {collection.count()} chunks.")

    # Quick test query
    res = collection.query(query_texts=["bootstrap cluster"], n_results=2)
    print("\n🔎 Test Query Results:")
    for i, (doc, meta) in enumerate(zip(res["documents"][0], res["metadatas"][0]), start=1):
        print(f"\n#{i} | Source: {meta['source']} (chunk {meta['chunk']})")
        print(doc[:400], "...\n")  # show first 400 chars only


if __name__ == "__main__":
    main()
