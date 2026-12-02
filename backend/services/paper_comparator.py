import re
import logging
from typing import List, Dict, Any, Tuple
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from backend.models.schemas import (
    CompareRequest, CompareResponseData, PaperComparisonItem
)
from backend.utils.storage import get_paper, get_embeddings

logger = logging.getLogger("evi_re.services.comparator")

def compute_pairwise_similarities(paper_ids: List[str]) -> Dict[str, Dict[str, float]]:
    """
    Compute pairwise similarity matrix between papers combining embedding cosine
    similarity and TF-IDF n-gram overlap.
    """
    matrix: Dict[str, Dict[str, float]] = {pid: {} for pid in paper_ids}
    
    # 1. Collect paper embeddings and texts
    paper_vectors = {}
    paper_texts = {}
    
    for pid in paper_ids:
        p = get_paper(pid)
        if not p:
            continue
        
        # Combine title, abstract, and section text for TF-IDF
        full_text = f"{p.get('title', '')} {p.get('abstract', '')} "
        for sec in p.get("sections", []):
            full_text += sec.get("text", "") + " "
        paper_texts[pid] = full_text.strip() or "empty"

        # Mean pooled chunk embeddings if available
        emb = get_embeddings(pid)
        if emb is not None and len(emb) > 0:
            mean_vec = np.mean(emb, axis=0)
            norm = np.linalg.norm(mean_vec)
            if norm > 0:
                mean_vec = mean_vec / norm
            paper_vectors[pid] = mean_vec

    # 2. Compute TF-IDF similarities
    tfidf_sims = {}
    if len(paper_texts) >= 2:
        try:
            tfidf = TfidfVectorizer(max_features=1000, stop_words="english")
            tfidf_matrix = tfidf.fit_transform([paper_texts[pid] for pid in paper_ids])
            sim_scores = cosine_similarity(tfidf_matrix)
            for i, p1 in enumerate(paper_ids):
                for j, p2 in enumerate(paper_ids):
                    tfidf_sims[(p1, p2)] = float(sim_scores[i, j])
        except Exception as e:
            logger.warning(f"TF-IDF similarity calculation failed: {e}")

    # 3. Combine scores
    for p1 in paper_ids:
        for p2 in paper_ids:
            if p1 == p2:
                matrix[p1][p2] = 1.0
                continue

            # Vector cosine similarity
            vec_sim = 0.5
            if p1 in paper_vectors and p2 in paper_vectors:
                vec_sim = float(np.dot(paper_vectors[p1], paper_vectors[p2]))
                vec_sim = max(0.0, min(1.0, (vec_sim + 1.0) / 2.0)) # normalize to 0-1

            # TF-IDF similarity
            text_sim = tfidf_sims.get((p1, p2), 0.5)

            # Combined weighted score (60% semantic embedding, 40% keyword TF-IDF)
            combined = round(0.6 * vec_sim + 0.4 * text_sim, 4)
            matrix[p1][p2] = combined

    return matrix

def compare_selected_papers(request: CompareRequest) -> CompareResponseData:
    """
    Execute comparative analysis across 2+ selected papers.
    Extracts side-by-side dimensions, computes pairwise similarities,
    identifies common/differing methodologies and datasets,
    and applies metric comparability guardrails.
    """
    paper_ids = request.paper_ids
    if len(paper_ids) < 2:
        raise ValueError("At least 2 papers must be selected for comparison.")

    comparison_items: List[PaperComparisonItem] = []
    all_methods: List[List[str]] = []
    all_datasets: List[List[str]] = []
    metrics_list: List[str] = []

    for pid in paper_ids:
        paper = get_paper(pid)
        if not paper:
            continue

        summary = paper.get("summary") or {}
        title = paper.get("title") or paper.get("file_name", "Paper")

        # Extract algorithms & methods
        algos = summary.get("algorithms", "Not found")
        method = summary.get("methodology", "Not found")
        dataset = summary.get("dataset", "Not found")
        findings = summary.get("main_findings", "Not found")
        problem = summary.get("research_problem", "Not found")
        objective = summary.get("objective", "Not found")
        limitations = summary.get("limitations", "Not found")
        future_scope = summary.get("future_scope", "Not found")

        # Derive strengths from findings and objectives
        strengths = findings if findings != "Not found" else "Comprehensive empirical evaluation presented."
        
        # Extract metrics mentions (e.g. accuracy, F1, BLEU, ROUGE, loss, mAP)
        metrics_found = re.findall(
            r'\b(?:accuracy|f1[\s-]score|precision|recall|bleu|rouge|perplexity|map|rmse|mae|auc|roc)\b',
            f"{findings} {method}".lower()
        )
        metrics_str = ", ".join(set(metrics_found)).upper() if metrics_found else "Not explicitly specified"
        metrics_list.append(metrics_str)

        # Parse methods & datasets into lists for set comparison
        methods_parsed = [m.strip().lower() for m in algos.split(",") if len(m.strip()) > 2]
        all_methods.append(methods_parsed)

        datasets_parsed = [d.strip().lower() for d in re.split(r'[,;]|\band\b', dataset) if len(d.strip()) > 2]
        all_datasets.append(datasets_parsed)

        comparison_items.append(PaperComparisonItem(
            paper_id=pid,
            title=title,
            objective=objective,
            problem=problem,
            methodology=method,
            algorithms=algos,
            datasets=dataset,
            metrics=metrics_str,
            results=findings,
            strengths=strengths,
            limitations=limitations,
            future_directions=future_scope
        ))

    # Common vs Differing Methodologies
    common_methods = []
    differing_methods = []
    if all_methods:
        intersection = set(all_methods[0])
        union = set(all_methods[0])
        for m_list in all_methods[1:]:
            intersection = intersection.intersection(set(m_list))
            union = union.union(set(m_list))
        common_methods = [m.title() for m in intersection if m != "not found"]
        differing_methods = [m.title() for m in union - intersection if m != "not found"]

    # Common vs Differing Datasets
    common_data = []
    differing_data = []
    if all_datasets:
        d_inter = set(all_datasets[0])
        d_union = set(all_datasets[0])
        for d_list in all_datasets[1:]:
            d_inter = d_inter.intersection(set(d_list))
            d_union = d_union.union(set(d_list))
        common_data = [d.title() for d in d_inter if d != "not found"]
        differing_data = [d.title() for d in d_union - d_inter if d != "not found"]

    # Numerical Metrics Comparability Guardrail
    # Only comparable if same dataset AND same metrics detected
    has_common_dataset = len(common_data) > 0
    common_metrics = set(metrics_list[0].split(", "))
    for m in metrics_list[1:]:
        common_metrics = common_metrics.intersection(set(m.split(", ")))
    has_common_metrics = bool([m for m in common_metrics if m != "NOT EXPLICITLY SPECIFIED"])

    metrics_comparable = has_common_dataset and has_common_metrics
    if metrics_comparable:
        metrics_notes = f"Papers evaluate shared benchmarks ({', '.join(common_data)}) reporting common metric ({', '.join(common_metrics)})."
    else:
        if not has_common_dataset:
            metrics_notes = "Not directly comparable: Evaluated on different datasets and experimental setups."
        else:
            metrics_notes = "Not directly comparable: Differing evaluation metrics or measurement definitions."

    # Key differences summary text
    diff_summary = (
        f"Compared across {len(comparison_items)} research papers. "
        f"Shared methodologies include: {', '.join(common_methods) if common_methods else 'None'}. "
        f"Diverging approaches include: {', '.join(differing_methods[:5]) if differing_methods else 'None'}. "
        f"{metrics_notes}"
    )

    similarity_matrix = compute_pairwise_similarities(paper_ids)

    return CompareResponseData(
        papers=comparison_items,
        similarity_matrix=similarity_matrix,
        common_methodologies=common_methods,
        differing_methodologies=differing_methods,
        common_datasets=common_data,
        differing_datasets=differing_data,
        key_differences_summary=diff_summary,
        metrics_comparable=metrics_comparable,
        metrics_comparison_notes=metrics_notes
    )
