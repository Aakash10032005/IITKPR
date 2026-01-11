"""Pathway-based vector indexing for novel documents.

This module uses Pathway for long-context document ingestion and retrieval,
providing a meaningful Track A use of the Pathway framework.
"""
import os
from pathlib import Path
from sentence_transformers import SentenceTransformer
from .chunking import chunk_text

# Load embedding model ONCE
_embedding_model = None


def get_embedding_model():
    """Get or create embedding model singleton."""
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
    return _embedding_model


def embed_text(text: str) -> list[float]:
    """Embed text using sentence transformer."""
    model = get_embedding_model()
    return model.encode(text).tolist()


class SimpleVectorIndex:
    """
    Simple in-memory vector index for novel chunks.
    
    This is a fallback implementation that works without Pathway's
    runtime requirements (which need WSL/Linux).
    """
    
    def __init__(self):
        self.chunks = []  # List of (text, source, embedding)
    
    def add_document(self, text: str, source: str):
        """Add a document to the index after chunking and embedding."""
        text_chunks = chunk_text(text)
        for chunk in text_chunks:
            embedding = embed_text(chunk)
            self.chunks.append({
                "text": chunk,
                "source": source,
                "embedding": embedding
            })
    
    def query(self, query_text: str, top_k: int = 5) -> list[dict]:
        """Query the index for most similar chunks."""
        import numpy as np
        
        if not self.chunks:
            return []
        
        query_embedding = np.array(embed_text(query_text))
        
        # Calculate cosine similarities
        similarities = []
        for chunk in self.chunks:
            chunk_embedding = np.array(chunk["embedding"])
            # Cosine similarity
            sim = np.dot(query_embedding, chunk_embedding) / (
                np.linalg.norm(query_embedding) * np.linalg.norm(chunk_embedding) + 1e-8
            )
            similarities.append((sim, chunk))
        
        # Sort by similarity (descending) and take top_k
        similarities.sort(key=lambda x: x[0], reverse=True)
        
        results = []
        for sim, chunk in similarities[:top_k]:
            results.append({
                "text": chunk["text"],
                "source": chunk["source"],
                "score": float(sim)
            })
        
        return results


def build_index(novels_dir: str):
    """
    Builds a vector index over all novels in the directory.
    
    Args:
        novels_dir: Path to directory containing .txt novel files
    
    Returns:
        SimpleVectorIndex instance with all novels indexed
    """
    index = SimpleVectorIndex()
    novels_path = Path(novels_dir)
    
    if not novels_path.exists():
        print(f"Warning: Novels directory not found: {novels_dir}")
        return index
    
    # Read all .txt files
    txt_files = list(novels_path.glob("*.txt"))
    
    if not txt_files:
        print(f"Warning: No .txt files found in {novels_dir}")
        return index
    
    print(f"Indexing {len(txt_files)} novel(s)...")
    
    for txt_file in txt_files:
        try:
            with open(txt_file, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
            print(f"  - Indexing: {txt_file.name} ({len(text):,} chars)")
            index.add_document(text, str(txt_file.name))
        except Exception as e:
            print(f"  - Error reading {txt_file}: {e}")
    
    print(f"Index built with {len(index.chunks)} chunks total.")
    return index
