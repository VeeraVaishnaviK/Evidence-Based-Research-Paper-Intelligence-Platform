import re
from typing import List, Dict, Optional
from backend.models.schemas import StructuredSummary, PaperSection
from backend.services.text_preprocessor import split_into_sentences

FIELD_PATTERNS = {
    "research_problem": {
        "sections": ["Introduction", "Abstract"],
        "keywords": [
            r'\b(?:problem|challenge|bottleneck|drawback|issue|limitation\s+of\s+prior|gap|lack\s+of|remains\s+difficult|unsolved)\b',
            r'\b(?:struggles\s+to|vulnerable\s+to|suffers\s+from|suboptimal)\b'
        ]
    },
    "objective": {
        "sections": ["Abstract", "Introduction"],
        "keywords": [
            r'\b(?:we\s+propose|this\s+paper\s+presents|in\s+this\s+work\s+we|our\s+goal\s+is|we\s+introduce|we\s+develop|this\s+study\s+aims|we\s+design)\b',
            r'\b(?:the\s+objective\s+of\s+this|we\s+investigate|we\s+present\s+a\s+novel)\b'
        ]
    },
    "methodology": {
        "sections": ["Methodology", "Proposed Method", "Abstract"],
        "keywords": [
            r'\b(?:architecture|pipeline|framework|formulation|model\s+consists\s+of|the\s+method\s+operates|network\s+structure)\b',
            r'\b(?:layer|module|training\s+procedure|loss\s+function|optimization|algorithm\s+1)\b'
        ]
    },
    "dataset": {
        "sections": ["Results", "Methodology", "Experiments"],
        "keywords": [
            r'\b(?:dataset|benchmark|corpus|evaluated\s+on|experiments\s+conducted\s+on|collected\s+from|data\s+samples)\b',
            r'\b(?:imagenet|cifar|mnist|coco|glue|squad|wikitext|mimic|synthetic\s+data)\b'
        ]
    },
    "algorithms": {
        "sections": ["Methodology", "Abstract", "Introduction"],
        "keywords": [
            r'\b(?:transformer|bert|gpt|roberta|resnet|vgg|cnn|rnn|lstm|gru|svm|random\s+forest|xgboost|gradient\s+boosting)\b',
            r'\b(?:attention\s+mechanism|contrastive\s+learning|reinforcement\s+learning|ppo|dqn|q-learning|autoencoder|vae|gan|diffusion)\b'
        ]
    },
    "main_findings": {
        "sections": ["Results", "Discussion", "Abstract", "Conclusion"],
        "keywords": [
            r'\b(?:results\s+show|outperforms|achieves|state-of-the-art|sota|accuracy\s+of|f1-score|improvement\s+of|demonstrates\s+that)\b',
            r'\b(?:experimental\s+results\s+indicate|statistically\s+significant|surpasses|competitive\s+performance)\b'
        ]
    },
    "limitations": {
        "sections": ["Limitations", "Discussion", "Conclusion"],
        "keywords": [
            r'\b(?:limitation|drawback|weakness|threats\s+to\s+validity|constrained\s+by|computationally\s+expensive)\b',
            r'\b(?:high\s+latency|fails\s+when|requires\s+large\s+amount|not\s+scalable|generalization\s+is\s+limited|risk\s+of)\b'
        ]
    },
    "future_scope": {
        "sections": ["Future Scope", "Conclusion", "Discussion"],
        "keywords": [
            r'\b(?:future\s+work|future\s+research|in\s+the\s+future|we\s+plan\s+to|promising\s+direction|could\s+be\s+extended)\b',
            r'\b(?:left\s+for\s+future|remains\s+an\s+open\s+question|further\s+investigation)\b'
        ]
    }
}

def extract_field_sentences(
    sections: List[PaperSection],
    field: str
) -> str:
    """
    Find relevant sentences for a summary field across sections.
    Returns extracted concise sentences or 'Not found'.
    """
    config = FIELD_PATTERNS.get(field)
    if not config:
        return "Not found"

    target_sections = config["sections"]
    keyword_patterns = [re.compile(p, re.IGNORECASE) for p in config["keywords"]]

    # Score candidate sentences
    candidates = []

    # Priority 1: Check target sections
    for sec in sections:
        sec_name = sec.name
        is_target_sec = any(ts.lower() in sec_name.lower() for ts in target_sections)
        
        sentences = split_into_sentences(sec.text)
        for sent in sentences:
            # Check length to ensure it's informative
            if len(sent.split()) < 7 or len(sent.split()) > 70:
                continue

            matches = 0
            for pattern in keyword_patterns:
                if pattern.search(sent):
                    matches += 1

            if matches > 0:
                score = matches * (2.0 if is_target_sec else 1.0)
                candidates.append((score, sent))

    if not candidates:
        return "Not found"

    # Sort candidates by score descending
    candidates.sort(key=lambda x: x[0], reverse=True)
    
    # Pick top 1-2 distinct sentences
    selected = []
    seen = set()
    for _, sent in candidates:
        clean = sent.strip()
        if clean not in seen:
            seen.add(clean)
            selected.append(clean)
        if len(selected) >= 2:
            break

    return " ".join(selected) if selected else "Not found"

def build_structured_summary(sections: List[PaperSection]) -> StructuredSummary:
    """
    Extract structured summary from actual paper sections without hallucination.
    """
    summary = StructuredSummary(
        research_problem=extract_field_sentences(sections, "research_problem"),
        objective=extract_field_sentences(sections, "objective"),
        methodology=extract_field_sentences(sections, "methodology"),
        dataset=extract_field_sentences(sections, "dataset"),
        algorithms=extract_field_sentences(sections, "algorithms"),
        main_findings=extract_field_sentences(sections, "main_findings"),
        limitations=extract_field_sentences(sections, "limitations"),
        future_scope=extract_field_sentences(sections, "future_scope"),
    )
    return summary
