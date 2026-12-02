import re
import logging
import threading
from typing import List

logger = logging.getLogger("evi_re.services.preprocessor")

# Pre-compiled regex patterns for text cleaning
HYPHENATION_REGEX = re.compile(r'(\b[a-zA-Z]+)-\s*\n\s*([a-zA-Z]+\b)')
PAGE_NUMBER_REGEX = re.compile(r'^\s*(?:page\s+)?\d+(?:\s*(?:of|/)\s*\d+)?\s*$', re.IGNORECASE)
RUNNING_HEADER_REGEX = re.compile(
    r'^\s*(?:ieee|acm|elsevier|springer|proceedings of|arxiv|transactions on|journal of).*$',
    re.IGNORECASE
)
MULTI_SPACE_REGEX = re.compile(r'[ \t]+')
MULTI_NEWLINE_REGEX = re.compile(r'\n{3,}')
CIT_BRACKET_REGEX = re.compile(r'\[\s*\d+(?:\s*[-,]\s*\d+)*\s*\]')

COMMON_ABBREVIATIONS = [
    "e.g.", "i.e.", "et al.", "Fig.", "Eq.", "Dr.", "Prof.", "vs.", "vol.",
    "no.", "pp.", "ref.", "dept.", "univ.", "inc.", "corp."
]

_SPACY_LOCK = threading.Lock()
_SPACY_NLP = None


def get_spacy_model():
    """Singleton getter for spaCy en_core_web_sm model."""
    global _SPACY_NLP
    with _SPACY_LOCK:
        if _SPACY_NLP is None:
            import spacy
            logger.info("Loading spaCy singleton (en_core_web_sm)...")
            _SPACY_NLP = spacy.load("en_core_web_sm")
            logger.info("spaCy en_core_web_sm loaded successfully.")
    return _SPACY_NLP


def clean_reference_noise(text: str) -> str:
    """
    Strip inline numeric citation brackets (e.g., [1], [2, 3], [1-4]) for
    downstream keyword extraction and topic modeling.
    Not used on embedding/QA chunks so citations remain visible if needed.
    """
    if not text:
        return ""
    cleaned = CIT_BRACKET_REGEX.sub(" ", text)
    return MULTI_SPACE_REGEX.sub(" ", cleaned).strip()


def clean_extracted_text(text: str) -> str:
    """
    Clean raw PDF text by:
    - Joining hyphenated words across lines
    - Removing common running headers/footers and solitary page numbers
    - Normalizing spaces and consecutive newlines
    - Preserving stop words (critical for embeddings and QA)
    """
    if not text:
        return ""

    # Fix hyphenation across lines (e.g., 'trans-\nformer' -> 'transformer')
    cleaned = HYPHENATION_REGEX.sub(r'\1\2', text)

    # Process line by line for headers/footers
    lines = cleaned.split("\n")
    filtered_lines = []
    for line in lines:
        stripped = line.strip()
        # Drop standalone page numbers or journal running headers
        if PAGE_NUMBER_REGEX.match(stripped):
            continue
        if len(stripped) < 80 and RUNNING_HEADER_REGEX.match(stripped):
            continue
        filtered_lines.append(line)

    cleaned = "\n".join(filtered_lines)

    # Normalize whitespace
    cleaned = MULTI_SPACE_REGEX.sub(" ", cleaned)
    cleaned = MULTI_NEWLINE_REGEX.sub("\n\n", cleaned)
    return cleaned.strip()


def split_into_sentences(text: str) -> List[str]:
    """
    Split text into clean sentences respecting abbreviations and acronyms.
    Masks abbreviation periods before splitting on sentence boundaries.
    """
    if not text:
        return []

    # Replace newlines with spaces for sentence segmentation
    normalized = text.replace("\n", " ").strip()

    # Mask dots in common abbreviations to avoid false splits
    for abbr in COMMON_ABBREVIATIONS:
        pattern = re.compile(re.escape(abbr), re.IGNORECASE)
        replacement = abbr.replace(".", "§DOT§")
        normalized = pattern.sub(replacement, normalized)

    # Split on period, exclamation, or question mark followed by whitespace and capital/digit
    raw_sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z0-9])', normalized)

    cleaned_sentences = []
    for s in raw_sentences:
        s_restored = s.replace("§DOT§", ".").strip()
        if len(s_restored) > 10:  # Ignore trivial fragments
            cleaned_sentences.append(s_restored)

    return cleaned_sentences


def tokenize_and_lemmatize(text: str, remove_stopwords: bool = False) -> List[str]:
    """
    Tokenize and lemmatize text using spaCy en_core_web_sm.
    Stop words are preserved by default; only stripped when explicitly requested
    for topic modeling / keyword extraction.
    """
    if not text:
        return []

    nlp = get_spacy_model()
    # Cap length for single pass safety
    doc = nlp(text[:100000])
    tokens: List[str] = []
    for token in doc:
        if token.is_space or token.is_punct:
            continue
        if remove_stopwords and token.is_stop:
            continue
        lemma = token.lemma_.lower().strip()
        if len(lemma) > 1 and not lemma.isdigit():
            tokens.append(lemma)
    return tokens
