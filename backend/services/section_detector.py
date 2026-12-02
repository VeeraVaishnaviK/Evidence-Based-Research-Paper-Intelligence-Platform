import re
from typing import List, Dict, Any, Tuple
from backend.models.schemas import PaperSection

# Canonical section mappings (ordered by priority)
SECTION_PATTERNS = [
    (r'\b(abstract)\b', "Abstract"),
    (r'\b(?:1\.?\s+|i\.?\s+)?(introduction)\b', "Introduction"),
    (r'\b(?:(?:\d+\.?\s+|[ivx]+\.?\s+)?(?:related\s+work|literature\s+review|background|prior\s+work))\b', "Related Work"),
    (r'\b(?:(?:\d+\.?\s+|[ivx]+\.?\s+)?(?:methodology|proposed\s+method|methods?|system\s+model|proposed\s+approach|architecture))\b', "Methodology"),
    (r'\b(?:(?:\d+\.?\s+|[ivx]+\.?\s+)?(?:limitations?|threats\s+to\s+validity))\b', "Limitations"),
    (r'\b(?:(?:\d+\.?\s+|[ivx]+\.?\s+)?(?:experimental\s+results|experiments?|evaluations?|results?|empirical\s+results))\b', "Results"),
    (r'\b(?:(?:\d+\.?\s+|[ivx]+\.?\s+)?(?:discussion|analysis))\b', "Discussion"),
    (r'\b(?:(?:\d+\.?\s+|[ivx]+\.?\s+)?(?:conclusions?|concluding\s+remarks))\b', "Conclusion"),
    (r'\b(?:(?:\d+\.?\s+|[ivx]+\.?\s+)?(?:future\s+work|future\s+scope|future\s+directions))\b', "Future Scope"),
    (r'\b(?:references?|bibliography)\b', "References"),
]

def classify_heading_text(heading_str: str) -> str:
    """Classify a raw heading string into canonical section name or return Unclassified."""
    h_lower = heading_str.lower().strip()
    for pattern, canonical in SECTION_PATTERNS:
        if re.search(pattern, h_lower):
            return canonical
    return "Unclassified"

def detect_sections_from_pages(pages_data: List[Dict[str, Any]]) -> List[PaperSection]:
    """
    Detect sections across all pages in the PDF document.
    pages_data is a list of dicts: [{"page": 1, "text": "...", "word_count": ...}, ...]
    Returns structured PaperSection objects with start_page, end_page, heading, and text.
    """
    detected_sections: List[Dict[str, Any]] = []
    current_section = {
        "name": "Introduction",
        "heading": "Opening",
        "start_page": 1,
        "end_page": 1,
        "text_parts": []
    }

    for page_info in pages_data:
        p_num = page_info["page"]
        text = page_info.get("text", "")
        lines = text.split("\n")

        for line in lines:
            line_str = line.strip()
            if not line_str:
                continue

            # Check if this line looks like a major section heading (< 80 chars, matches canonical pattern)
            is_heading = False
            canonical_name = None

            if len(line_str) < 85:
                line_lower = line_str.lower()
                for pattern, name in SECTION_PATTERNS:
                    if re.search(pattern, line_lower):
                        is_heading = True
                        canonical_name = name
                        break

            # If recognized heading and distinct from current section
            if is_heading and canonical_name:
                prev_text = "\n".join(current_section["text_parts"]).strip()
                if prev_text:
                    detected_sections.append({
                        "name": current_section["name"],
                        "heading": current_section["heading"],
                        "start_page": current_section["start_page"],
                        "end_page": p_num,
                        "text": prev_text
                    })
                
                # Start new section
                current_section = {
                    "name": canonical_name,
                    "heading": line_str,
                    "start_page": p_num,
                    "end_page": p_num,
                    "text_parts": []
                }
            else:
                current_section["text_parts"].append(line_str)
                current_section["end_page"] = p_num

    # Add last section
    last_text = "\n".join(current_section["text_parts"]).strip()
    if last_text:
        detected_sections.append({
            "name": current_section["name"],
            "heading": current_section["heading"],
            "start_page": current_section["start_page"],
            "end_page": current_section["end_page"],
            "text": last_text
        })

    # Fallback if no sections detected
    if len(detected_sections) <= 1 and pages_data:
        detected_sections = []
        for p in pages_data:
            detected_sections.append({
                "name": f"Page {p['page']} Content",
                "heading": f"Section Page {p['page']}",
                "start_page": p["page"],
                "end_page": p["page"],
                "text": p.get("text", "")
            })

    return [PaperSection(**sec) for sec in detected_sections]
