import os
import re
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

from backend.models.schemas import (
    AskRequest, AskResponseData, CitationItem, ChatHistoryItem
)
from backend.utils.storage import (
    get_all_papers, append_history_item
)
from backend.services.embedding_service import get_vector_store
from backend.services.text_preprocessor import split_into_sentences

logger = logging.getLogger("evi_re.services.qa")

# Calibrated cosine similarity threshold for sufficient evidence
CONFIDENCE_THRESHOLD = 0.28
TOP_K_CHUNKS = 5

def rewrite_query_with_context(current_question: str, history: Optional[List[ChatHistoryItem]]) -> str:
    """
    If this is a follow-up query containing pronouns like 'it', 'they', 'the method',
    rewrite it by enriching with subject keywords from the last conversation turn.
    """
    if not history or len(history) < 2:
        return current_question

    last_user_turn = None
    for msg in reversed(history):
        if msg.role == "user":
            last_user_turn = msg.content
            break

    if not last_user_turn:
        return current_question

    pronoun_pattern = re.compile(r'\b(it|they|this method|the algorithm|the model|the dataset|these|its|their)\b', re.IGNORECASE)
    if pronoun_pattern.search(current_question):
        # Extract meaningful nouns/keywords from previous turn
        words = [w for w in last_user_turn.split() if len(w) > 3 and w.lower() not in {"what", "which", "where", "how", "when", "show", "tell", "explain"}]
        context_keywords = " ".join(words[:4])
        return f"{context_keywords} {current_question}"

    return current_question

def extract_answer_from_retrieved_evidence(
    question: str,
    retrieved_chunks: List[Dict[str, Any]],
    papers_dict: Dict[str, Any]
) -> AskResponseData:
    """
    Pure Extractive QA: Selects and synthesizes the most authoritative sentences
    from the retrieved chunks strictly grounded in citations.
    """
    if not retrieved_chunks:
        return AskResponseData(
            question=question,
            answer="No relevant evidence found in the indexed paper corpus to address this inquiry.",
            citations=[],
            confidence=0.0,
            has_sufficient_evidence=False
        )

    best_score = retrieved_chunks[0]["score"]
    has_sufficient = best_score >= CONFIDENCE_THRESHOLD

    # Prepare citations and candidate answer sentences
    citations: List[CitationItem] = []
    answer_passages: List[str] = []

    # Tokenize question for word overlap scoring
    q_words = set(re.findall(r'\b[a-zA-Z]{3,}\b', question.lower()))

    for chunk in retrieved_chunks:
        pid = chunk["paper_id"]
        paper = papers_dict.get(pid, {})
        paper_title = paper.get("title") or paper.get("file_name", "Research Document")
        text = chunk["text"]
        page_num = chunk.get("page_number", 1)
        section_name = chunk.get("section", "General")
        score = chunk["score"]

        # Sentence-level evidence scoring inside the chunk
        sentences = split_into_sentences(text)
        scored_sentences = []
        for s in sentences:
            s_clean = s.strip()
            s_words = set(re.findall(r'\b[a-zA-Z]{3,}\b', s_clean.lower()))
            overlap = len(q_words.intersection(s_words))
            scored_sentences.append((overlap, s_clean))

        scored_sentences.sort(key=lambda x: x[0], reverse=True)
        # Select best 1-2 sentences as supporting passage
        best_passage = " ".join(s for _, s in scored_sentences[:2]) if scored_sentences else text[:250]

        citations.append(CitationItem(
            paper_id=pid,
            paper_title=paper_title,
            page_number=page_num,
            section=section_name,
            supporting_passage=best_passage,
            relevance_score=round(score, 4)
        ))

        if len(answer_passages) < 3 and scored_sentences:
            top_sent = scored_sentences[0][1]
            if top_sent not in answer_passages:
                answer_passages.append(top_sent)

    if not has_sufficient:
        answer_text = (
            f"Insufficient empirical evidence was located in the corpus for the question: \"{question}\". "
            f"The closest matching passage (relevance {int(best_score*100)}%) is provided below for reference, "
            f"but may not directly or comprehensively answer your inquiry."
        )
    else:
        # Construct synthesised extractive answer
        synthesized_points = "\n\n".join([f"• {p}" for p in answer_passages])
        answer_text = (
            f"Based directly on evidence extracted from the analyzed literature:\n\n"
            f"{synthesized_points}\n\n"
            f"(Refer to citations below for exact page and section context)."
        )

    return AskResponseData(
        question=question,
        answer=answer_text,
        citations=citations,
        confidence=round(best_score, 4),
        has_sufficient_evidence=has_sufficient
    )

def answer_with_optional_gemini(
    question: str,
    retrieved_chunks: List[Dict[str, Any]],
    papers_dict: Dict[str, Any],
    citations: List[CitationItem]
) -> Optional[str]:
    """
    Optional Gemini RAG synthesis strictly bounded to retrieved context.
    Activated only if GEMINI_API_KEY is configured in the environment.
    """
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return None

    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")

        # Build context prompt
        context_blocks = []
        for i, c in enumerate(citations):
            context_blocks.append(
                f"[Source {i+1}: {c.paper_title}, Page {c.page_number}, Section: {c.section}]\n{c.supporting_passage}"
            )
        context_text = "\n\n".join(context_blocks)

        prompt = (
            f"You are a rigorous academic research assistant. Answer the user's question using ONLY the retrieved "
            f"research paper passages below. Do not assume or extrapolate beyond the provided text. Cite sources.\n\n"
            f"RETRIEVED EVIDENCE:\n{context_text}\n\n"
            f"QUESTION: {question}\n\n"
            f"ANSWER:"
        )

        response = model.generate_content(prompt)
        if response and response.text:
            return response.text.strip()
    except Exception as e:
        logger.warning(f"Optional Gemini API generation skipped or failed: {e}")

    return None

def answer_question(request: AskRequest) -> AskResponseData:
    """
    Main QA orchestrator:
    1. Rewrite follow-up query with context
    2. Retrieve top-k chunks from FAISS
    3. Extract evidence sentences and assemble citations
    4. Optional Gemini synthesis if env var present, else pure extractive
    5. Save interaction to local history
    """
    raw_question = request.question.strip()
    rewritten_query = rewrite_query_with_context(raw_question, request.history)
    
    vector_store = get_vector_store()
    raw_results = vector_store.search(
        query=rewritten_query,
        top_k=TOP_K_CHUNKS,
        paper_ids=request.paper_ids
    )

    retrieved = []
    for meta, dist in raw_results:
        retrieved.append({
            "paper_id": meta.get("paper_id"),
            "chunk_id": meta.get("chunk_id"),
            "text": meta.get("text", ""),
            "page_number": meta.get("page_number", 1),
            "section": meta.get("section", "General"),
            "score": float(dist)
        })

    papers_dict = get_all_papers()
    qa_response = extract_answer_from_retrieved_evidence(raw_question, retrieved, papers_dict)

    # Check for optional Gemini generation if sufficient evidence exists
    if qa_response.has_sufficient_evidence:
        gemini_answer = answer_with_optional_gemini(
            raw_question, retrieved, papers_dict, qa_response.citations
        )
        if gemini_answer:
            qa_response.answer = gemini_answer

    # Record in history
    append_history_item({
        "type": "ask",
        "question": raw_question,
        "answer": qa_response.answer,
        "timestamp": datetime.utcnow().isoformat(),
        "confidence": qa_response.confidence,
        "has_sufficient_evidence": qa_response.has_sufficient_evidence,
        "citation_count": len(qa_response.citations),
        "citations": [c.model_dump() for c in qa_response.citations[:3]]
    })

    return qa_response
