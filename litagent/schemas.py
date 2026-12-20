"""Agent'lar arasında taşınan veri yapıları (Pydantic şemaları)."""
from typing import Literal, Optional

from pydantic import BaseModel, Field


class Paper(BaseModel):
    paper_id: str
    title: str
    authors: list[str]
    year: Optional[int] = None
    abstract: str
    pdf_url: str
    pdf_path: Optional[str] = None


class VisualElement(BaseModel):
    paper_id: str
    kind: Literal["table", "figure"]
    page: int
    caption: str
    content: str = ""  # vision modelinin çıkardığı yapılandırılmış metin (ör. Markdown tablo)


# ---- LLM structured output şemaları ----

class SearchPlan(BaseModel):
    query: str = Field(description="arXiv API sorgusu, ör: all:\"retrieval augmented generation\" AND all:evaluation")


class RankedPapers(BaseModel):
    paper_ids: list[str] = Field(description="Konuyla en alakalıdan en az alakalıya sıralı paper_id listesi")


class VisualReading(BaseModel):
    kind: Literal["table", "figure"]
    content: str = Field(description="Tablo ise Markdown tablo; şekil ise mimari/grafiğin yapılandırılmış açıklaması ve okunabilen sayısal değerler")
    unclear_values: list[str] = Field(default_factory=list, description="Emin olunamayan değerler")


class TargetReading(VisualReading):
    target: int = Field(description="The target number this reading belongs to (from the target list)")


class VisualReadings(BaseModel):
    """Bir makalenin tüm hedef tablo/şekilleri tek istekte okunur (kota tasarrufu)."""
    readings: list[TargetReading] = Field(description="Exactly one reading per target, in target order")


class PaperExtraction(BaseModel):
    paper_id: str
    title: str
    problem: str
    method: str
    datasets: list[str]
    metrics: list[str]
    key_results: list[str] = Field(description="Sayısal sonuçlar, mümkünse tablodan alınmış değerlerle")
    limitations: list[str]


class Critique(BaseModel):
    approved: bool
    unsupported_claims: list[str] = Field(default_factory=list, description="Kaynaklarda dayanağı olmayan iddialar")
    wrong_citations: list[str] = Field(default_factory=list)
    missing_conflicts: list[str] = Field(default_factory=list, description="Makaleler arası çelişkiler / gözden kaçan karşılaştırmalar")
    feedback: str = ""
