import os
import json
import logging
import threading
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import numpy as np

from backend.models.schemas import ChunkMetadata
from backend.utils.storage import (
    DATA_DIR, INDEXES_DIR, EMBEDDINGS_DIR,
    save_embeddings, get_embeddings, get_all_papers, atomic_write_json, read_json
)

logger = logging.getLogger("evi_re.services.embedding")

FAISS_INDEX_PATH = INDEXES_DIR / "faiss.index"
INDEX_MAP_PATH = INDEXES_DIR / "index_map.json"
VECTOR_DIM = 384
LOCAL_MODEL_DIR = Path(__file__).resolve().parent.parent / "models_cache" / "all-MiniLM-L6-v2"

def get_model_path() -> str:
    if LOCAL_MODEL_DIR.exists() and (LOCAL_MODEL_DIR / "model.safetensors").exists() and (LOCAL_MODEL_DIR / "model.safetensors").stat().st_size > 50000000:
        return str(LOCAL_MODEL_DIR)
    return "all-MiniLM-L6-v2"

_MODEL_LOCK = threading.Lock()
_INDEX_LOCK = threading.RLock()
_EMBEDDING_MODEL = None
_VECTOR_STORE = None

def get_embedding_model():
    """Singleton getter for SentenceTransformer embedding model."""
    global _EMBEDDING_MODEL
    with _MODEL_LOCK:
        if _EMBEDDING_MODEL is None:
            try:
                from sentence_transformers import SentenceTransformer
                model_path = get_model_path()
                logger.info(f"Loading SentenceTransformer singleton from {model_path}...")
                _EMBEDDING_MODEL = SentenceTransformer(model_path)
                logger.info("SentenceTransformer loaded successfully.")
            except Exception as e:
                logger.error(f"Failed to load SentenceTransformer: {e}")
                raise e
    return _EMBEDDING_MODEL

class VectorStore:
    """
    Local FAISS Vector Index Manager with persistence and vector mapping.
    Uses IndexFlatIP with normalized vectors for exact Cosine Similarity.
    """
    def __init__(self):
        self.index = None
        self.metadata_map: List[Dict[str, Any]] = [] # index i corresponds to vector i
        self._initialize_index()

    def _initialize_index(self):
        with _INDEX_LOCK:
            import faiss
            if FAISS_INDEX_PATH.exists() and INDEX_MAP_PATH.exists():
                try:
                    self.index = faiss.read_index(str(FAISS_INDEX_PATH))
                    self.metadata_map = read_json(INDEX_MAP_PATH, default=[])
                    logger.info(f"Loaded existing FAISS index with {self.index.ntotal} vectors.")
                    return
                except Exception as e:
                    logger.warning(f"Corrupt or incompatible FAISS index file: {e}. Rebuilding...")

            # Initialize new empty index
            self.index = faiss.IndexFlatIP(VECTOR_DIM)
            self.metadata_map = []
            self.save_to_disk()
            # Try to rebuild if any stored embeddings exist
            self.rebuild_from_storage()

    def save_to_disk(self):
        with _INDEX_LOCK:
            import faiss
            INDEXES_DIR.mkdir(parents=True, exist_ok=True)
            if self.index is not None:
                faiss.write_index(self.index, str(FAISS_INDEX_PATH))
            atomic_write_json(INDEX_MAP_PATH, self.metadata_map)

    def index_paper_chunks(self, paper_id: str, chunks: List[ChunkMetadata]) -> np.ndarray:
        """
        Embed chunks for a paper, persist the numpy array, and add vectors into FAISS.
        """
        if not chunks:
            return np.empty((0, VECTOR_DIM), dtype=np.float32)

        model = get_embedding_model()
        texts = [c.text for c in chunks]

        # Generate normalized 384-d vectors for inner product (cosine similarity)
        embeddings = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
        embeddings = np.array(embeddings, dtype=np.float32)

        # Save paper embeddings array on disk
        save_embeddings(paper_id, embeddings)

        with _INDEX_LOCK:
            # First remove any stale vectors for this paper if re-indexing
            self._remove_paper_vectors_internal(paper_id)

            start_idx = self.index.ntotal
            self.index.add(embeddings)

            for i, chunk in enumerate(chunks):
                self.metadata_map.append({
                    "vector_id": start_idx + i,
                    "chunk_id": chunk.chunk_id,
                    "paper_id": chunk.paper_id,
                    "text": chunk.text,
                    "page_number": chunk.page_number,
                    "section": chunk.section,
                    "embedding_index": chunk.embedding_index
                })

            self.save_to_disk()
            logger.info(f"Indexed {len(chunks)} chunks for {paper_id}. Total vectors: {self.index.ntotal}")

        return embeddings

    def _remove_paper_vectors_internal(self, paper_id: str) -> bool:
        """Helper to remove vectors for a paper and rebuild index."""
        existing_indices = [
            i for i, meta in enumerate(self.metadata_map)
            if meta.get("paper_id") == paper_id
        ]
        if not existing_indices:
            return False

        # Keep only metadata not belonging to this paper
        new_map = [meta for meta in self.metadata_map if meta.get("paper_id") != paper_id]

        # Rebuild index from remaining stored embeddings
        import faiss
        new_index = faiss.IndexFlatIP(VECTOR_DIM)
        updated_map = []

        papers_dict = get_all_papers()
        for p_id in papers_dict:
            if p_id == paper_id:
                continue
            emb = get_embeddings(p_id)
            if emb is not None and len(emb) > 0:
                p_chunks = [m for m in new_map if m.get("paper_id") == p_id]
                if len(p_chunks) == len(emb):
                    start = new_index.ntotal
                    new_index.add(np.array(emb, dtype=np.float32))
                    for idx, chunk_meta in enumerate(p_chunks):
                        chunk_meta["vector_id"] = start + idx
                        updated_map.append(chunk_meta)

        self.index = new_index
        self.metadata_map = updated_map
        return True

    def remove_paper_vectors(self, paper_id: str) -> bool:
        """Public thread-safe vector removal on paper deletion."""
        with _INDEX_LOCK:
            removed = self._remove_paper_vectors_internal(paper_id)
            if removed:
                self.save_to_disk()
                logger.info(f"Removed vectors for {paper_id}. Remaining vectors: {self.index.ntotal}")
            return removed

    def rebuild_from_storage(self) -> int:
        """Auto-rebuild FAISS index from stored chunk embeddings (re-embeds if .npy missing)."""
        with _INDEX_LOCK:
            papers = get_all_papers()
            import faiss
            new_index = faiss.IndexFlatIP(VECTOR_DIM)
            new_map = []

            for paper_id, p_record in papers.items():
                if p_record.get("processing_status") != "completed":
                    continue
                chunks = p_record.get("chunks", [])
                if not chunks:
                    continue

                emb = get_embeddings(paper_id)
                if emb is None or len(emb) != len(chunks):
                    logger.info(f"Re-embedding {len(chunks)} chunks for {paper_id} during index rebuild...")
                    model = get_embedding_model()
                    texts = [c.get("text", "") for c in chunks]
                    emb = np.array(
                        model.encode(texts, normalize_embeddings=True, show_progress_bar=False),
                        dtype=np.float32
                    )
                    save_embeddings(paper_id, emb)

                start = new_index.ntotal
                new_index.add(np.array(emb, dtype=np.float32))
                for i, c in enumerate(chunks):
                    new_map.append({
                        "vector_id": start + i,
                        "chunk_id": c.get("chunk_id"),
                        "paper_id": paper_id,
                        "text": c.get("text"),
                        "page_number": c.get("page_number"),
                        "section": c.get("section"),
                        "embedding_index": c.get("embedding_index")
                    })

            self.index = new_index
            self.metadata_map = new_map
            self.save_to_disk()
            logger.info(f"Rebuilt index from storage. Total vectors: {self.index.ntotal}")
            return int(self.index.ntotal)

    def search(
        self,
        query: str,
        top_k: int = 5,
        paper_ids: Optional[List[str]] = None
    ) -> List[Tuple[Dict[str, Any], float]]:
        """
        Perform cosine similarity search against indexed vector chunks.
        Applies paper_ids filtering if provided.
        """
        with _INDEX_LOCK:
            if self.index is None or self.index.ntotal == 0 or not self.metadata_map:
                return []

            model = get_embedding_model()
            q_emb = model.encode([query], normalize_embeddings=True, show_progress_bar=False)
            q_emb = np.array(q_emb, dtype=np.float32)

            # Search more vectors if filtering by paper_ids
            search_k = min(self.index.ntotal, max(top_k * 4, 30)) if paper_ids else min(self.index.ntotal, top_k)
            distances, indices = self.index.search(q_emb, search_k)

            results = []
            for dist, idx in zip(distances[0], indices[0]):
                if idx < 0 or idx >= len(self.metadata_map):
                    continue
                meta = self.metadata_map[idx]
                if paper_ids and meta.get("paper_id") not in paper_ids:
                    continue

                results.append((meta, float(dist)))
                if len(results) >= top_k:
                    break

            return results

def get_vector_store() -> VectorStore:
    """Singleton getter for the VectorStore."""
    global _VECTOR_STORE
    with _INDEX_LOCK:
        if _VECTOR_STORE is None:
            _VECTOR_STORE = VectorStore()
    return _VECTOR_STORE
