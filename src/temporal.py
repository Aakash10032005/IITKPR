"""LLM #3: Temporal consistency judge.
Judges temporal consistency of claims against novel evidence.
"""
import re
from .llm_utils import chat_completion, is_demo_mode


def _heuristic_temporal_score(claim: str, evidence: str) -> float:
    """
    Heuristic temporal consistency scoring based on keyword analysis.
    Used when no LLM API key is available.
    """
    if not evidence or not evidence.strip():
        return 0.7  # Assume consistent if no evidence
    
    claim_lower = claim.lower()
    evidence_lower = evidence.lower()
    
    score = 0.7  # Default to probably consistent
    
    # Look for year/date mentions
    claim_years = re.findall(r'\b(1[789]\d{2}|20[0-2]\d)\b', claim)
    evidence_years = re.findall(r'\b(1[789]\d{2}|20[0-2]\d)\b', evidence)
    
    if claim_years and evidence_years:
        claim_year = int(claim_years[0])
        evidence_year = int(evidence_years[0])
        # Large year difference might indicate temporal issue
        if abs(claim_year - evidence_year) > 50:
            score -= 0.2
        elif abs(claim_year - evidence_year) > 20:
            score -= 0.1
    
    # Check for age-related conflicts
    age_pattern = r'at (\d+)|(\d+) years? old|age (\d+)'
    claim_ages = re.findall(age_pattern, claim_lower)
    evidence_ages = re.findall(age_pattern, evidence_lower)
    
    if claim_ages and evidence_ages:
        score -= 0.1  # Potential age-related conflict
    
    # Temporal sequence words
    before_after_claim = 'before' in claim_lower or 'after' in claim_lower
    before_after_evidence = 'before' in evidence_lower or 'after' in evidence_lower
    
    if before_after_claim and before_after_evidence:
        score -= 0.1  # Potential sequence conflict
    
    return max(0.3, min(1.0, score))


def judge_temporal(claims: list[str], evidence: list[str]) -> list[float]:
    """
    Judge temporal consistency for each claim.
    
    Args:
        claims: List of claims to evaluate
        evidence: List of evidence texts (one per claim)
    
    Returns:
        List of temporal consistency scores (0.0 = inconsistent, 1.0 = consistent)
    """
    scores = []
    
    for claim, ev in zip(claims, evidence):
        if not ev or not ev.strip():
            scores.append(0.7)
            continue
        
        # Demo mode: Use heuristic scoring
        if is_demo_mode():
            score = _heuristic_temporal_score(claim, ev)
            scores.append(score)
            continue
            
        prompt = f"""You are an expert at analyzing narrative timelines. Determine if the following CLAIM fits temporally with the EVIDENCE from the novel.

CLAIM: {claim}

EVIDENCE FROM NOVEL: {ev}

Consider:
1. Do the events in the claim fit within the timeline suggested by the evidence?
2. Are there any anachronisms or impossible temporal sequences?
3. Could this claim have happened given the temporal context in the evidence?

Respond with ONLY a number between 0.0 and 1.0:
- 0.0 = Completely inconsistent with timeline
- 0.3 = Likely temporal conflict
- 0.5 = Uncertain temporal fit
- 0.7 = Probably consistent
- 1.0 = Fully consistent with timeline

Score:"""

        try:
            response = chat_completion(prompt, max_tokens=10, temperature=0.0)
            score_text = response.strip()
            matches = re.findall(r'[0-9]*\.?[0-9]+', score_text)
            if matches:
                score = float(matches[0])
                score = max(0.0, min(1.0, score))
            else:
                score = 0.7
            scores.append(score)
        except Exception as e:
            print(f"Warning: Temporal judge failed: {e}. Using heuristic.")
            score = _heuristic_temporal_score(claim, ev)
            scores.append(score)
    
    return scores
