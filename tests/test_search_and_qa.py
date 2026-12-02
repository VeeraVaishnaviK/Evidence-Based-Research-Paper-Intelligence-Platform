import pytest
from backend.models.schemas import (
    PaperRecord, ChunkMetadata, SearchRequest, AskRequest, ChatHistoryItem
)
from backend.utils.storage import save_paper, delete_paper_record, get_history, clear_history
from backend.services.embedding_service import get_vector_store
from backend.services.semantic_search import search_corpus
from backend.services.question_answering import answer_question, rewrite_query_with_context


@pytest.fixture(autouse=True)
def indexed_test_paper(tmp_path):
    dummy_pdf = tmp_path / "qa_paper.pdf"
    dummy_pdf.write_bytes(b"%PDF-1.4 dummy")

    pid = "paper_qa_test_01"
    chunks = [
        ChunkMetadata(
            chunk_id=f"{pid}_c0",
            paper_id=pid,
            text="Evi-Former is a dual-encoder transformer model evaluated on the SQuAD 2.0 and MS-MARCO benchmarks, achieving 88.4% retrieval accuracy.",
            page_number=2,
            section="Results",
            embedding_index=0
        ),
        ChunkMetadata(
            chunk_id=f"{pid}_c1",
            paper_id=pid,
            text="A major limitation of Evi-Former is its high computational complexity during vector quantization on low-resource devices.",
            page_number=4,
            section="Limitations",
            embedding_index=1
        ),
    ]

    paper = PaperRecord(
        paper_id=pid,
        title="Evi-Former Dense Passage Retrieval",
        authors=["Veera Vaishnavi"],
        publication_year=2024,
        abstract="Dense retrieval study using dual-encoder transformers.",
        keywords=["Transformer", "Dense Retrieval"],
        file_path=str(dummy_pdf),
        file_name="qa_paper.pdf",
        file_size=1024,
        sha256="qa_test_hash_123",
        processing_status="completed",
        chunk_count=len(chunks),
        chunks=chunks,
        uploaded_at="2026-12-03T01:00:00"
    )
    save_paper(pid, paper.model_dump())

    vector_store = get_vector_store()
    vector_store.index_paper_chunks(pid, chunks)

    yield pid

    vector_store.remove_paper_vectors(pid)
    delete_paper_record(pid)
    clear_history()


def test_semantic_search_and_filters(indexed_test_paper):
    pid = indexed_test_paper

    res = search_corpus(SearchRequest(query="What benchmarks were used to evaluate Evi-Former?", top_k=3))
    assert res.total_results >= 1
    assert res.results[0].paper_id == pid
    assert res.results[0].page_number == 2
    assert res.results[0].score > 0.3

    # Year filter excluding 2024
    res_filtered = search_corpus(SearchRequest(query="Evi-Former", year_from=2025))
    assert res_filtered.total_results == 0

    # Topic filter matching Transformer
    res_topic = search_corpus(SearchRequest(query="Evi-Former", topic="Transformer"))
    assert res_topic.total_results >= 1


def test_faiss_persistence_and_delete_isolation(indexed_test_paper):
    pid = indexed_test_paper
    vs = get_vector_store()
    assert vs.index.ntotal >= 2

    # Remove vectors and ensure chunks are unreturnable
    removed = vs.remove_paper_vectors(pid)
    assert removed is True
    hits = vs.search("Evi-Former SQuAD", top_k=5, paper_ids=[pid])
    assert len(hits) == 0

    # Rebuild from stored embeddings
    rebuilt_count = vs.rebuild_from_storage()
    assert rebuilt_count >= 2
    hits_after = vs.search("Evi-Former SQuAD", top_k=5, paper_ids=[pid])
    assert len(hits_after) >= 1


def test_extractive_qa_and_insufficient_evidence(indexed_test_paper):
    pid = indexed_test_paper

    # Sufficient evidence query
    qa_ok = answer_question(AskRequest(
        question="What is the major limitation of Evi-Former?",
        paper_ids=[pid]
    ))
    assert qa_ok.has_sufficient_evidence is True
    assert len(qa_ok.citations) >= 1
    assert qa_ok.citations[0].page_number == 4
    assert qa_ok.citations[0].section == "Limitations"
    assert "computational complexity" in qa_ok.answer.lower()

    # Unrelated query -> insufficient evidence calibrated threshold
    qa_low = answer_question(AskRequest(
        question="How does photosynthesis convert chlorophyll photons in tropical rainforests?",
        paper_ids=[pid]
    ))
    assert qa_low.has_sufficient_evidence is False
    assert "insufficient" in qa_low.answer.lower()

    # History recorded
    history = get_history()
    assert len(history) >= 2


def test_followup_query_rewriting():
    history = [
        ChatHistoryItem(role="user", content="Tell me about Evi-Former transformer retrieval."),
        ChatHistoryItem(role="assistant", content="Evi-Former is a dual-encoder model.")
    ]
    rewritten = rewrite_query_with_context("What are its limitations?", history)
    assert "Evi-Former" in rewritten
    assert "limitations" in rewritten
