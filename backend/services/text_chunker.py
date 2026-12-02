import uuid
from typing import List, Dict, Any
from backend.models.schemas import ChunkMetadata, PaperSection
from backend.services.text_preprocessor import split_into_sentences

TARGET_CHUNK_WORDS = 450
MIN_CHUNK_WORDS = 100
MAX_CHUNK_WORDS = 650
OVERLAP_SENTENCES = 2

def chunk_paper_sections(
    paper_id: str,
    sections: List[PaperSection]
) -> List[ChunkMetadata]:
    """
    Split paper sections into sentence-boundary aware chunks (~400-600 words)
    with overlap. Preserves paper_id, page_number, section name, and embedding index.
    """
    chunks: List[ChunkMetadata] = []
    global_index = 0

    for sec in sections:
        sec_text = sec.text.strip()
        if not sec_text:
            continue

        sentences = split_into_sentences(sec_text)
        if not sentences:
            continue

        current_sentences: List[str] = []
        current_word_count = 0

        i = 0
        while i < len(sentences):
            sent = sentences[i]
            words = sent.split()
            word_len = len(words)

            current_sentences.append(sent)
            current_word_count += word_len

            # Check if target word count reached or at the end of section
            is_end = (i == len(sentences) - 1)
            if current_word_count >= TARGET_CHUNK_WORDS or is_end:
                # If it's too small and not the only chunk in section, combine with prev if possible
                chunk_text = " ".join(current_sentences).strip()
                if len(chunk_text.split()) >= 30 or not chunks:
                    chunk = ChunkMetadata(
                        chunk_id=f"{paper_id}_c{global_index}",
                        paper_id=paper_id,
                        text=chunk_text,
                        page_number=sec.start_page,
                        section=sec.name,
                        embedding_index=global_index
                    )
                    chunks.append(chunk)
                    global_index += 1

                # If we're not at the end, slide forward with overlap
                if not is_end:
                    # Keep the last OVERLAP_SENTENCES for overlap
                    overlap = current_sentences[-OVERLAP_SENTENCES:]
                    current_sentences = list(overlap)
                    current_word_count = sum(len(s.split()) for s in current_sentences)
                else:
                    current_sentences = []
                    current_word_count = 0

            i += 1

    return chunks
