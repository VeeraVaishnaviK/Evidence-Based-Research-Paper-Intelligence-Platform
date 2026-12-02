import logging
from datetime import datetime
from typing import List, Optional, Dict, Any
from backend.models.schemas import SearchRequest, SearchResultItem, SearchResponseData
from backend.utils.storage import get_all_papers, append_history_item
from backend.services.embedding_service import get_vector_store

logger = logging.getLogger("evi_re.services.search")

def search_corpus(request: SearchRequest) -> SearchResponseData:
    """
    Execute semantic cosine similarity search over indexed vector chunks.
    Filters by paper_ids, publication year range, and topic keywords.
    """
    query = request.query.strip()
    if not query:
        return SearchResponseData(query="", total_results=0, results=[])

    papers_dict = get_all_papers()
    vector_store = get_vector_store()

    # Determine eligible paper_ids based on filters
    eligible_paper_ids = set()
    for pid, p_record in papers_dict.items():
        if p_record.get("processing_status") != "completed":
            continue

        # Target paper IDs filter
        if request.paper_ids and pid not in request.paper_ids:
            continue

        # Year filter
        yr = p_record.get("publication_year")
        if request.year_from and (yr is None or yr < request.year_from):
            continue
        if request.year_to and (yr is None or yr > request.year_to):
            continue

        # Topic filter
        if request.topic:
            topic_lower = request.topic.lower()
            keywords_str = " ".join(p_record.get("keywords", [])).lower()
            title_str = (p_record.get("title") or "").lower()
            abstract_str = (p_record.get("abstract") or "").lower()
            if topic_lower not in keywords_str and topic_lower not in title_str and topic_lower not in abstract_str:
                continue

        eligible_paper_ids.add(pid)

    if not eligible_paper_ids and (request.paper_ids or request.year_from or request.year_to or request.topic):
        # Filters excluded all papers
        return SearchResponseData(query=query, total_results=0, results=[])

    target_ids = list(eligible_paper_ids) if eligible_paper_ids else None
    raw_results = vector_store.search(query=query, top_k=request.top_k, paper_ids=target_ids)

    results_items: List[SearchResultItem] = []
    for meta, score in raw_results:
        pid = meta.get("paper_id")
        paper = papers_dict.get(pid, {})
        paper_title = paper.get("title") or paper.get("file_name", "Unknown Paper")

        results_items.append(SearchResultItem(
            paper_id=pid,
            paper_title=paper_title,
            chunk_id=meta.get("chunk_id", ""),
            text=meta.get("text", ""),
            page_number=meta.get("page_number", 1),
            section=meta.get("section", "General"),
            score=round(score, 4)
        ))

    append_history_item({
        "type": "search",
        "query": query,
        "timestamp": datetime.utcnow().isoformat(),
        "total_results": len(results_items),
        "top_score": results_items[0].score if results_items else 0.0
    })

    return SearchResponseData(
        query=query,
        total_results=len(results_items),
        results=results_items
    )
