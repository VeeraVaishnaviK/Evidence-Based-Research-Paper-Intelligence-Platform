from typing import List, Optional, Dict, Any, Generic, TypeVar
from pydantic import BaseModel, Field

T = TypeVar("T")

class APIResponse(BaseModel, Generic[T]):
    success: bool
    data: Optional[T] = None
    error: Optional[str] = None

class PaperMetadata(BaseModel):
    title: Optional[str] = None
    authors: List[str] = []
    publication_year: Optional[int] = None
    abstract: Optional[str] = None
    keywords: List[str] = []
    doi: Optional[str] = None

class PaperSection(BaseModel):
    name: str
    heading: str
    start_page: int
    end_page: int
    text: str

class ChunkMetadata(BaseModel):
    chunk_id: str
    paper_id: str
    text: str
    page_number: int
    section: str
    embedding_index: int

class StructuredSummary(BaseModel):
    research_problem: str = "Not found"
    objective: str = "Not found"
    methodology: str = "Not found"
    dataset: str = "Not found"
    algorithms: str = "Not found"
    main_findings: str = "Not found"
    limitations: str = "Not found"
    future_scope: str = "Not found"

class PaperRecord(BaseModel):
    paper_id: str
    title: Optional[str] = None
    authors: List[str] = []
    publication_year: Optional[int] = None
    abstract: Optional[str] = None
    keywords: List[str] = []
    doi: Optional[str] = None
    file_path: str
    file_name: str
    file_size: int
    sha256: str
    processing_status: str = "queued" # queued, processing, completed, failed
    processing_error: Optional[str] = None
    progress: int = 0
    sections: List[PaperSection] = []
    summary: Optional[StructuredSummary] = None
    chunk_count: int = 0
    chunks: List[ChunkMetadata] = []
    uploaded_at: str

# Search Schemas
class SearchRequest(BaseModel):
    query: str
    top_k: int = 5
    paper_ids: Optional[List[str]] = None
    year_from: Optional[int] = None
    year_to: Optional[int] = None
    topic: Optional[str] = None

class SearchResultItem(BaseModel):
    paper_id: str
    paper_title: str
    chunk_id: str
    text: str
    page_number: int
    section: str
    score: float

class SearchResponseData(BaseModel):
    query: str
    total_results: int
    results: List[SearchResultItem]

# QA Schemas
class ChatHistoryItem(BaseModel):
    role: str # user, assistant
    content: str

class AskRequest(BaseModel):
    question: str
    paper_ids: Optional[List[str]] = None
    history: Optional[List[ChatHistoryItem]] = None

class CitationItem(BaseModel):
    paper_id: str
    paper_title: str
    page_number: int
    section: str
    supporting_passage: str
    relevance_score: float

class AskResponseData(BaseModel):
    question: str
    answer: str
    citations: List[CitationItem]
    confidence: float
    has_sufficient_evidence: bool

# Compare Schemas
class CompareRequest(BaseModel):
    paper_ids: List[str]

class PaperComparisonItem(BaseModel):
    paper_id: str
    title: str
    objective: str
    problem: str
    methodology: str
    algorithms: str
    datasets: str
    metrics: str
    results: str
    strengths: str
    limitations: str
    future_directions: str

class CompareResponseData(BaseModel):
    papers: List[PaperComparisonItem]
    similarity_matrix: Dict[str, Dict[str, float]]
    common_methodologies: List[str]
    differing_methodologies: List[str]
    common_datasets: List[str]
    differing_datasets: List[str]
    key_differences_summary: str
    metrics_comparable: bool
    metrics_comparison_notes: str

# Gap Analysis Schemas
class GapAnalysisRequest(BaseModel):
    paper_ids: Optional[List[str]] = None

class SupportingPaperRef(BaseModel):
    paper_id: str
    title: str
    page: Optional[int] = None

class ResearchGap(BaseModel):
    title: str
    description: str
    supporting_papers: List[SupportingPaperRef]
    relevant_limitations: List[str]
    existing_approaches: List[str]
    missing_aspects: List[str]
    suggested_direction: str
    evidence_coverage: str # e.g. "High", "Moderate", "Emerging"

class GapAnalysisResponseData(BaseModel):
    total_papers_analyzed: int
    gaps: List[ResearchGap]
    frequent_topics: List[Dict[str, Any]]
    underrepresented_topics: List[Dict[str, Any]] = []
    common_algorithms: List[Dict[str, Any]]
    repeated_datasets: List[Dict[str, Any]]
    frequent_limitations: List[str]
    unexplored_combinations: List[Dict[str, Any]]
    lda_topics: List[Dict[str, Any]] = []
    named_entities: List[Dict[str, Any]] = []
    topic_relationships: Dict[str, Any] = {"nodes": [], "edges": []}

# Reports Schemas
class GenerateReportRequest(BaseModel):
    title: Optional[str] = "Literature Review Report"
    paper_ids: Optional[List[str]] = None
    include_comparisons: bool = True
    include_gaps: bool = True

class ReportRecord(BaseModel):
    report_id: str
    title: str
    created_at: str
    paper_count: int
    file_path: str
    file_name: str
    file_size: int

# Dashboard Stats Schema
class DashboardStats(BaseModel):
    total_papers: int
    processed_papers: int
    failed_papers: int
    total_chunks: int
    total_questions_asked: int
    top_topics: List[Dict[str, Any]]
    top_algorithms: List[Dict[str, Any]]
    papers_by_year: List[Dict[str, Any]]
    recent_papers: List[Dict[str, Any]]
    recent_searches: List[Dict[str, Any]]
