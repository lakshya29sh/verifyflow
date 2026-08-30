"""Optional brand-voice memory.

Feed this a handful of your own past posts and the writer agent will pull
the most relevant ones as style examples before drafting. If you never call
add_reference_posts, get_style_examples just returns an empty list and the
writer agent falls back to a neutral voice — nothing breaks.
"""
import chromadb
from chromadb.utils import embedding_functions

_client: chromadb.ClientAPI | None = None
_collection = None


def _get_collection():
    global _client, _collection
    if _collection is None:
        _client = chromadb.PersistentClient(path="./chroma_db")
        ef = embedding_functions.DefaultEmbeddingFunction()
        _collection = _client.get_or_create_collection(
            "brand_voice", embedding_function=ef
        )
    return _collection


def add_reference_posts(posts: list[dict]) -> None:
    """posts: list of {"id": str, "title": str, "content": str}"""
    collection = _get_collection()
    collection.add(
        documents=[p["content"] for p in posts],
        ids=[p["id"] for p in posts],
        metadatas=[{"title": p.get("title", "")} for p in posts],
    )


def get_style_examples(query: str, k: int = 3) -> list[str]:
    collection = _get_collection()
    if collection.count() == 0:
        return []
    n = min(k, collection.count())
    results = collection.query(query_texts=[query], n_results=n)
    docs = results.get("documents") or []
    return docs[0] if docs else []
