"""Retrieval module for querying the vector index."""


def retrieve_evidence(index, claim: str, top_k: int = 5) -> list[dict]:
    """
    Query the vector index using a claim.
    
    Args:
        index: Vector index instance
        claim: The claim to search for
        top_k: Number of top results to return
    
    Returns:
        List of evidence dictionaries with 'text' and 'source' keys
    """
    try:
        results = index.query(claim, top_k=top_k)
        
        evidence = []
        for r in results:
            evidence.append({
                "text": r.get("text", ""),
                "source": r.get("source", "unknown"),
                "score": r.get("score", 0.0)
            })
        
        return evidence if evidence else [{"text": "", "source": "none", "score": 0.0}]
        
    except Exception as e:
        print(f"Warning: Retrieval failed for claim: {e}")
        return [{"text": "", "source": "none", "score": 0.0}]
