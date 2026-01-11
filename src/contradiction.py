"""LLM #2: Contradiction judge.
Evaluates whether claims contradict evidence from the novel.
"""
import re
from .llm_utils import chat_completion, is_demo_mode


def _heuristic_contradiction_score(claim: str, evidence: str) -> float:
    """
    Heuristic contradiction detection based on keyword analysis.
    Used when no LLM API key is available.
    """
    if not evidence or not evidence.strip():
        return 0.3
    
    claim_lower = claim.lower()
    evidence_lower = evidence.lower()
    
    # Check for negation patterns
    negation_words = ['not', 'never', 'no', 'none', 'nothing', 'nobody', 'nowhere', 
                      'neither', 'hardly', 'barely', 'scarcely', "didn't", "wasn't",
                      "couldn't", "wouldn't", "shouldn't", "haven't", "hasn't"]
    
    score = 0.3  # Base uncertainty
    
    # Check for opposite assertions
    claim_has_neg = any(neg in claim_lower for neg in negation_words)
    evidence_has_neg = any(neg in evidence_lower for neg in negation_words)
    
    # If one has negation and other doesn't, slight contradiction signal
    if claim_has_neg != evidence_has_neg:
        score += 0.2
    
    # Check for common entity overlap (names, places)
    claim_words = set(claim_lower.split())
    evidence_words = set(evidence_lower.split())
    overlap = claim_words.intersection(evidence_words)
    
    # More overlap with different context = higher chance of contradiction
    if len(overlap) > 5:
        score += 0.1
    
    # Look for temporal conflicts
    temporal_words = ['before', 'after', 'during', 'when', 'while', 'until', 'since']
    if any(t in claim_lower for t in temporal_words) and any(t in evidence_lower for t in temporal_words):
        score += 0.1
    
    return min(score, 0.7)  # Cap at 0.7 for heuristic scoring


def judge_contradiction(claims: list[str], evidence_texts: list[str]) -> list[float]:
    """
    Judge contradiction between each claim and its corresponding evidence.
    
    Args:
        claims: List of claims to evaluate
        evidence_texts: List of evidence texts (one per claim)
    
    Returns:
        List of contradiction scores (0.0 = no contradiction, 1.0 = clear contradiction)
    """
    scores = []
    
    for claim, evidence in zip(claims, evidence_texts):
        if not evidence or not evidence.strip():
            scores.append(0.3)
            continue
        
        # Demo mode: Use heuristic scoring
        if is_demo_mode():
            score = _heuristic_contradiction_score(claim, evidence)
            scores.append(score)
            continue
            
        prompt = f"""You are an expert literary analyst. Determine if the following CLAIM about a character contradicts the EVIDENCE from the novel.

CLAIM: {claim}

EVIDENCE FROM NOVEL: {evidence}

Analyze carefully:
1. Does the claim directly contradict facts stated in the evidence?
2. Are there logical inconsistencies between the claim and evidence?
3. Does the claim describe events that could not have happened given the evidence?

Respond with ONLY a number between 0.0 and 1.0:
- 0.0 = No contradiction at all, claim is consistent with or unrelated to evidence
- 0.3 = Minor tension but not a clear contradiction
- 0.5 = Possible contradiction, uncertain
- 0.7 = Likely contradiction
- 1.0 = Clear, definite contradiction

Score:"""

        try:
            response = chat_completion(prompt, max_tokens=10, temperature=0.0)
            score_text = response.strip()
            matches = re.findall(r'[0-9]*\.?[0-9]+', score_text)
            if matches:
                score = float(matches[0])
                score = max(0.0, min(1.0, score))
            else:
                score = 0.3
            scores.append(score)
        except Exception as e:
            print(f"Warning: Contradiction judge failed: {e}. Using heuristic.")
            score = _heuristic_contradiction_score(claim, evidence)
            scores.append(score)
    
    return scores
