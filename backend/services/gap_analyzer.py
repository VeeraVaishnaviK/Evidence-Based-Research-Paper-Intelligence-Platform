import re
import logging
from typing import List, Dict, Any, Optional
from collections import Counter
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from backend.models.schemas import (
    GapAnalysisRequest, GapAnalysisResponseData, ResearchGap, SupportingPaperRef
)
from backend.utils.storage import get_all_papers, get_embeddings
from backend.services.text_preprocessor import (
    split_into_sentences, clean_reference_noise, tokenize_and_lemmatize, get_spacy_model
)

logger = logging.getLogger("evi_re.services.gap_analyzer")

COMMON_LIMITATION_PATTERNS = [
    (r'\b(high\s+computational\s+(?:cost|complexity)|slow\s+inference|memory\s+overhead|expensive\s+to\s+train|computational\s+overhead)\b',
     "Computational Efficiency & Scalability",
     "High computational latency and excessive resource footprint during training or inference.",
     "Explore low-rank adaptation, model pruning, quantization, or knowledge distillation."),

    (r'\b(lack\s+of\s+(?:diverse|large|annotated|real-world)\s+data|dataset\s+size|limited\s+training\s+data|scarcity)\b',
     "Data Scarcity & Domain Diversity",
     "Models trained on limited or domain-specific corpora suffer from domain shift.",
     "Investigate self-supervised pre-training, synthetic data generation, or cross-domain transfer learning."),

    (r'\b(generaliz(?:ation|e)\s+is\s+limited|poor\s+out-of-distribution|distribution\s+shift|overfitting)\b',
     "Out-of-Distribution Generalization & Robustness",
     "Degraded empirical accuracy when evaluated on novel environments or perturbed data.",
     "Design invariant risk minimization objectives or adversarial robustness testing benchmarks."),

    (r'\b(interpretability|explainability|black\s+box|opaque\s+representations)\b',
     "Model Explainability & Diagnostic Transparency",
     "Decisions lack verifiable rationale, limiting critical deployment in high-stakes domains.",
     "Incorporate feature attribution maps, concept bottleneck layers, or symbolic reasoning constraints."),

    (r'\b(evaluation\s+limited\s+to|only\s+tested\s+on|synthetic\s+benchmarks|real-world\s+validation|clinical\s+validation)\b',
     "Real-World Empirical Validation Gap",
     "Evaluation relies heavily on curated or synthetic benchmarks rather than live deployment.",
     "Conduct longitudinal field trials and measure system-level latency under real workloads.")
]


def _build_paper_corpus_text(paper: Dict[str, Any]) -> str:
    """Assemble clean text for a paper from title, abstract, summary, and sections."""
    parts = [paper.get("title") or "", paper.get("abstract") or ""]
    summary = paper.get("summary") or {}
    for k in ["research_problem", "objective", "methodology", "main_findings", "limitations"]:
        val = summary.get(k)
        if val and val != "Not found":
            parts.append(val)
    for sec in paper.get("sections", []):
        if sec.get("name") != "References":
            parts.append(sec.get("text", "")[:2000])
    return clean_reference_noise(" ".join(parts))


def _extract_tfidf_keywords(docs: List[str], top_n: int = 12) -> List[Dict[str, Any]]:
    """Extract top corpus terms using TF-IDF across documents."""
    if not docs:
        return []
    try:
        vec = TfidfVectorizer(
            max_features=200,
            stop_words="english",
            ngram_range=(1, 2),
            min_df=1
        )
        mat = vec.fit_transform(docs)
        scores = np.asarray(mat.mean(axis=0)).ravel()
        terms = vec.get_feature_names_out()
        ranked = sorted(zip(terms, scores), key=lambda x: x[1], reverse=True)
        return [
            {"term": t.title(), "score": round(float(s), 4)}
            for t, s in ranked[:top_n]
            if len(t) > 2
        ]
    except Exception as e:
        logger.warning(f"TF-IDF keyword extraction skipped: {e}")
        return []


def _extract_spacy_entities(docs: List[str], top_n: int = 10) -> List[Dict[str, Any]]:
    """Run spaCy NER across paper summaries/abstracts to surface technical entities."""
    if not docs:
        return []
    try:
        nlp = get_spacy_model()
        entity_counter = Counter()
        for doc_text in docs:
            doc = nlp(doc_text[:8000])
            for ent in doc.ents:
                if ent.label_ in {"ORG", "PRODUCT", "WORK_OF_ART", "GPE", "NORP"}:
                    clean_ent = ent.text.strip()
                    if 2 < len(clean_ent) < 45:
                        entity_counter[(clean_ent, ent.label_)] += 1
        return [
            {"entity": ent, "label": label, "count": cnt}
            for (ent, label), cnt in entity_counter.most_common(top_n)
        ]
    except Exception as e:
        logger.warning(f"spaCy NER extraction skipped: {e}")
        return []


def _extract_lda_topics(docs: List[str], num_topics: int = 3) -> List[Dict[str, Any]]:
    """Run gensim LDA topic modeling over lemmatized paper texts."""
    if len(docs) < 2:
        return []
    try:
        from gensim import corpora
        from gensim.models import LdaModel

        tokenized = [tokenize_and_lemmatize(d, remove_stopwords=True) for d in docs]
        tokenized = [t for t in tokenized if len(t) >= 5]
        if len(tokenized) < 2:
            return []

        dictionary = corpora.Dictionary(tokenized)
        if len(dictionary) < 5:
            return []

        corpus = [dictionary.doc2bow(t) for t in tokenized]
        n_topics = min(num_topics, max(2, len(tokenized)))
        lda = LdaModel(
            corpus=corpus,
            id2word=dictionary,
            num_topics=n_topics,
            passes=8,
            random_state=42
        )

        topics_out = []
        for tid in range(n_topics):
            terms = lda.show_topic(tid, topn=5)
            topics_out.append({
                "topic_id": tid + 1,
                "keywords": [w for w, _ in terms],
                "weights": [round(float(p), 4) for _, p in terms]
            })
        return topics_out
    except Exception as e:
        logger.warning(f"Gensim LDA topic modeling skipped: {e}")
        return []


def _build_topic_relationship_graph(
    papers: List[Dict[str, Any]],
    docs: List[str]
) -> Dict[str, Any]:
    """Build similarity-based paper/topic relationship graph nodes and edges."""
    if not papers:
        return {"nodes": [], "edges": []}

    nodes = []
    vectors = {}
    for p in papers:
        pid = p.get("paper_id")
        title = p.get("title") or p.get("file_name", "Paper")
        nodes.append({
            "id": pid,
            "label": title[:38] + ("..." if len(title) > 38 else ""),
            "year": p.get("publication_year"),
            "keywords": p.get("keywords", [])[:3]
        })
        emb = get_embeddings(pid)
        if emb is not None and len(emb) > 0:
            mean_v = np.mean(emb, axis=0)
            norm = np.linalg.norm(mean_v)
            if norm > 0:
                vectors[pid] = mean_v / norm

    edges = []
    if len(papers) >= 2:
        # Fallback TF-IDF matrix if embeddings missing
        tfidf_sims = None
        if len(vectors) < len(papers):
            try:
                vec = TfidfVectorizer(max_features=300, stop_words="english")
                mat = vec.fit_transform(docs)
                tfidf_sims = cosine_similarity(mat)
            except Exception:
                tfidf_sims = None

        for i in range(len(papers)):
            for j in range(i + 1, len(papers)):
                p1 = papers[i]["paper_id"]
                p2 = papers[j]["paper_id"]
                if p1 in vectors and p2 in vectors:
                    sim = float(np.dot(vectors[p1], vectors[p2]))
                    sim = max(0.0, min(1.0, (sim + 1.0) / 2.0))
                elif tfidf_sims is not None:
                    sim = float(tfidf_sims[i, j])
                else:
                    sim = 0.0

                if sim >= 0.2:
                    edges.append({
                        "source": p1,
                        "target": p2,
                        "weight": round(sim, 3)
                    })

    return {"nodes": nodes, "edges": edges}


def analyze_research_gaps(request: GapAnalysisRequest) -> GapAnalysisResponseData:
    """
    Synthesize corpus-wide research gaps, recurring limitations, TF-IDF keywords,
    spaCy NER entities, gensim LDA latent topics, similarity relationships,
    and unexplored intersections (Algorithm x Dataset x Topic).
    Enforces wording rule: strictly frames discoveries as 'potential gap within the analyzed collection'.
    """
    papers_dict = get_all_papers()
    target_pids = request.paper_ids if request.paper_ids else list(papers_dict.keys())

    analyzed_papers = [
        papers_dict[pid] for pid in target_pids
        if pid in papers_dict and papers_dict[pid].get("processing_status") == "completed"
    ]

    total_count = len(analyzed_papers)
    if total_count == 0:
        return GapAnalysisResponseData(
            total_papers_analyzed=0,
            gaps=[],
            frequent_topics=[],
            underrepresented_topics=[],
            common_algorithms=[],
            repeated_datasets=[],
            frequent_limitations=[],
            unexplored_combinations=[],
            lda_topics=[],
            named_entities=[],
            topic_relationships={"nodes": [], "edges": []}
        )

    # 1. Frequency distributions: Topics, Algorithms, Datasets & Corpus Texts
    topic_counter = Counter()
    algo_counter = Counter()
    dataset_counter = Counter()
    all_limitations_extracted: List[Dict[str, Any]] = []
    corpus_docs: List[str] = []

    for p in analyzed_papers:
        pid = p.get("paper_id")
        title = p.get("title") or p.get("file_name", "Paper")
        summary = p.get("summary") or {}

        corpus_docs.append(_build_paper_corpus_text(p))

        for kw in p.get("keywords", []):
            clean_kw = kw.strip().title()
            if len(clean_kw) > 2:
                topic_counter[clean_kw] += 1

        algos_str = summary.get("algorithms", "")
        if algos_str and algos_str != "Not found":
            for a in algos_str.split(","):
                clean_a = a.strip().title()
                if len(clean_a) > 2:
                    algo_counter[clean_a] += 1

        dataset_str = summary.get("dataset", "")
        if dataset_str and dataset_str != "Not found":
            for d in re.split(r'[,;]|\band\b', dataset_str):
                clean_d = d.strip().title()
                if len(clean_d) > 2 and clean_d.lower() not in {"various", "synthetic", "public"}:
                    dataset_counter[clean_d] += 1

        lim_str = summary.get("limitations", "")
        if lim_str and lim_str != "Not found":
            sentences = split_into_sentences(lim_str)
            for s in sentences:
                all_limitations_extracted.append({
                    "paper_id": pid,
                    "title": title,
                    "text": s.strip()
                })

    # NLP Enrichment: TF-IDF, spaCy NER, gensim LDA, Similarity Graph
    tfidf_terms = _extract_tfidf_keywords(corpus_docs)
    named_entities = _extract_spacy_entities(corpus_docs)
    lda_topics = _extract_lda_topics(corpus_docs)
    topic_relationships = _build_topic_relationship_graph(analyzed_papers, corpus_docs)

    # Supplement topics with TF-IDF if paper keywords were sparse
    if not topic_counter and tfidf_terms:
        for t in tfidf_terms[:8]:
            topic_counter[t["term"]] = 1

    frequent_topics = [{"topic": k, "count": v} for k, v in topic_counter.most_common(8)]
    underrepresented_topics = [
        {"topic": k, "count": v}
        for k, v in topic_counter.items()
        if v == 1
    ][:8]
    common_algorithms = [{"algorithm": k, "count": v} for k, v in algo_counter.most_common(8)]
    repeated_datasets = [{"dataset": k, "count": v} for k, v in dataset_counter.most_common(8)]
    frequent_limitations = [item["text"] for item in all_limitations_extracted[:10]]

    # 2. Synthesize Gaps by matching recurring limitations against patterns
    gaps: List[ResearchGap] = []

    for pattern, gap_title, gap_desc, suggestion in COMMON_LIMITATION_PATTERNS:
        regex = re.compile(pattern, re.IGNORECASE)
        matching_refs = []
        matching_limitations = []

        for item in all_limitations_extracted:
            if regex.search(item["text"]):
                matching_refs.append(SupportingPaperRef(
                    paper_id=item["paper_id"],
                    title=item["title"]
                ))
                matching_limitations.append(item["text"])

        if matching_refs:
            seen_pids = set()
            unique_refs = []
            for r in matching_refs:
                if r.paper_id not in seen_pids:
                    seen_pids.add(r.paper_id)
                    unique_refs.append(r)

            coverage = "High" if len(unique_refs) >= 3 else ("Moderate" if len(unique_refs) >= 2 else "Emerging")

            existing_approaches_sample = [
                f"Methods evaluated in {r.title}" for r in unique_refs[:3]
            ]
            missing_aspects_sample = [
                f"Absence of standardized countermeasures for {gap_title.lower()}.",
                "Evaluation scope omitted edge-case failure mode testing."
            ]

            gaps.append(ResearchGap(
                title=f"{gap_title} (Potential gap within analyzed collection)",
                description=f"{gap_desc} This recurring bottleneck was identified across {len(unique_refs)} paper(s) in the analyzed corpus.",
                supporting_papers=unique_refs,
                relevant_limitations=matching_limitations[:3],
                existing_approaches=existing_approaches_sample,
                missing_aspects=missing_aspects_sample,
                suggested_direction=suggestion,
                evidence_coverage=coverage
            ))

    if not gaps and total_count > 0:
        top_topic = frequent_topics[0]["topic"] if frequent_topics else "General Machine Learning"
        p_refs = [SupportingPaperRef(paper_id=p["paper_id"], title=p.get("title") or p.get("file_name")) for p in analyzed_papers[:3]]
        gaps.append(ResearchGap(
            title=f"Cross-Domain Generalization in {top_topic} (Potential gap within analyzed collection)",
            description=f"Within the current collection of {total_count} papers, existing methodologies focus predominantly on isolated benchmarks without cross-system verification.",
            supporting_papers=p_refs,
            relevant_limitations=["Limited evaluation across heterogeneous production datasets."],
            existing_approaches=["Static supervised training pipelines."],
            missing_aspects=["Lack of robust out-of-domain stress testing."],
            suggested_direction="Design unified benchmark protocols testing generalization under adversarial distribution shifts.",
            evidence_coverage="Moderate"
        ))

    # 3. Unexplored Combinations (Algorithm x Dataset x Topic)
    unexplored_combinations = []
    top_algos = [a["algorithm"] for a in common_algorithms[:4]]
    top_data = [d["dataset"] for d in repeated_datasets[:4]]

    paper_combos = []
    for p in analyzed_papers:
        sum_p = p.get("summary") or {}
        p_algos = (sum_p.get("algorithms") or "").lower()
        p_data = (sum_p.get("dataset") or "").lower()
        paper_combos.append((p_algos, p_data))

    for algo in top_algos:
        for ds in top_data:
            co_occurs = any(algo.lower() in p_algos and ds.lower() in p_data for p_algos, p_data in paper_combos)
            if not co_occurs:
                unexplored_combinations.append({
                    "title": f"{algo} × {ds}",
                    "algorithm": algo,
                    "dataset": ds,
                    "note": f"Potential unexplored pairing within the analyzed collection: {algo} has not been empirically evaluated against benchmark {ds}."
                })
            if len(unexplored_combinations) >= 6:
                break
        if len(unexplored_combinations) >= 6:
            break

    return GapAnalysisResponseData(
        total_papers_analyzed=total_count,
        gaps=gaps,
        frequent_topics=frequent_topics,
        underrepresented_topics=underrepresented_topics,
        common_algorithms=common_algorithms,
        repeated_datasets=repeated_datasets,
        frequent_limitations=frequent_limitations,
        unexplored_combinations=unexplored_combinations,
        lda_topics=lda_topics,
        named_entities=named_entities,
        topic_relationships=topic_relationships
    )
