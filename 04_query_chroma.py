import chromadb
from chromadb.utils import embedding_functions

PERSIST_DIR = "chroma_db"
COLLECTION_NAME = "cnpg_docs"

def main():
    print("🔧 Connecting to Chroma at:", PERSIST_DIR)
    client = chromadb.PersistentClient(path=PERSIST_DIR)

    embedder = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )

    try:
        collection = client.get_collection(
            name=COLLECTION_NAME,
            embedding_function=embedder
        )
    except Exception as e:
        print("❌ Could not load collection:", e)
        return

    print(f"✅ Ready. Collection '{COLLECTION_NAME}' has {collection.count()} chunks.")
    print("Ask your CNPG docs anything. (Type 'exit' to quit)\n")

    while True:
        try:
            q = input("Ask > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n👋 Bye!")
            break

        if not q or q.lower() in {"exit","quit"}:
            print("👋 Bye!")
            break

        try:
            results = collection.query(
                query_texts=[q],
                n_results=3,
                include=["documents","metadatas","distances"]
            )
        except Exception as e:
            print("⚠️ Query failed:", e)
            continue

        if not results["documents"] or not results["documents"][0]:
            print("⚠️ No results found.\n")
            continue

        print("\n🔎 Top Results:\n")
        for i, (doc, meta, dist) in enumerate(
            zip(results["documents"][0], results["metadatas"][0], results["distances"][0]), start=1
        ):
            print(f"#{i} | Source: {meta['source']} | Score: {1-dist:.3f}")
            print(doc[:600], "...\n")

if __name__ == "__main__":
    main()
