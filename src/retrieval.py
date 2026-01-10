def retrieve_evidence(index, claim: str, top_k: int = 5):
    """
    Query Pathway vector index using a claim.
    Returns evidence passages with metadata.
    """

    results = index.query(claim, top_k=top_k)

    evidence = []
    for r in results:
        evidence.append({
            "text": r["text"],
            "source": r["source"]
        })

    return evidence
