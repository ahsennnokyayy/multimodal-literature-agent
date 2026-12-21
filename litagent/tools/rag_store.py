"""ChromaDB vektör deposu. Gömme modeli: Chroma'nın varsayılanı all-MiniLM-L6-v2 (Hugging Face)."""
import chromadb

from litagent.config import CHROMA_DIR

_client = chromadb.PersistentClient(path=str(CHROMA_DIR))
_col = _client.get_or_create_collection("papers")


def index_chunks(paper_id: str, chunks: list[tuple[int, str]], kind: str = "text") -> None:
    if not chunks:
        return
    ids = [f"{paper_id}-{kind}-p{p}-{i}" for i, (p, _) in enumerate(chunks)]
    _col.upsert(
        ids=ids,
        documents=[c for _, c in chunks],
        metadatas=[{"paper_id": paper_id, "page": p, "kind": kind} for p, _ in chunks],
    )


def has_paper(paper_id: str, kind: str = "text") -> bool:
    return bool(_col.get(where={"$and": [{"paper_id": paper_id}, {"kind": kind}]}, limit=1, include=[])["ids"])


def retrieve(query: str, paper_id: str | None = None, k: int = 6,
             paper_ids: list[str] | None = None, kind: str | None = None) -> list[dict]:
    """paper_id: tek makale; paper_ids: makale listesi; kind: "text" (PDF metni) veya "visual" (vision çıktısı)."""
    conds = []
    if paper_id:
        conds.append({"paper_id": paper_id})
    elif paper_ids:
        conds.append({"paper_id": {"$in": list(paper_ids)}})
    if kind:
        conds.append({"kind": kind})
    where = None if not conds else conds[0] if len(conds) == 1 else {"$and": conds}
    res = _col.query(query_texts=[query], n_results=k, where=where)
    return [
        {"text": doc, **meta}
        for doc, meta in zip(res["documents"][0], res["metadatas"][0])
    ]


def text_chunks(paper_ids: list[str]) -> list[dict]:
    """Makalelerin tüm PDF metin parçaları (sayıya göre birebir arama için)."""
    r = _col.get(where={"$and": [{"paper_id": {"$in": list(paper_ids)}}, {"kind": "text"}]},
                 include=["documents", "metadatas"])
    return [{"text": d, **m} for d, m in zip(r["documents"], r["metadatas"])]


def format_hits(hits: list[dict]) -> str:
    return "\n\n".join(f"[{h['paper_id']} | s.{h['page']} | {h['kind']}] {h['text']}" for h in hits)
