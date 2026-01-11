"""LLM #1: Claim extraction.
Extracts atomic claims from hypothetical backstory.
"""
from .llm_utils import chat_completion, is_demo_mode


def extract_claims(backstory: str) -> list[str]:
    """Extract atomic claims from backstory using LLM."""
    
    # Demo mode: Use simple sentence splitting
    if is_demo_mode():
        # Split by periods, filter short segments
        sentences = [s.strip() for s in backstory.replace(';', '.').split('.') if len(s.strip()) > 20]
        return sentences[:5] if sentences else [backstory]
    
    prompt = f"""Extract atomic, verifiable claims from the following hypothetical backstory.
Each claim should be a single, independent fact about the character's life, beliefs, or actions.
Output as a numbered list, one claim per line. Each line should start with a number followed by a period.

Backstory: {backstory}
"""
    try:
        claims_text = chat_completion(prompt, max_tokens=500, temperature=0.1)
        # Parse numbered claims
        claims = []
        for line in claims_text.split('\n'):
            line = line.strip()
            if line and len(line) > 2:
                # Remove numbering (e.g., "1.", "1)", "1:")
                if line[0].isdigit():
                    # Find where the actual claim starts
                    for i, char in enumerate(line):
                        if char in '.):' and i < 5:
                            claims.append(line[i+1:].strip())
                            break
                    else:
                        claims.append(line)
                elif line.startswith('-') or line.startswith('*'):
                    claims.append(line[1:].strip())
        return claims if claims else [backstory]  # Fallback to full backstory as single claim
    except Exception as e:
        print(f"Warning: Claim extraction failed: {e}. Using sentence splitting.")
        sentences = [s.strip() for s in backstory.replace(';', '.').split('.') if len(s.strip()) > 20]
        return sentences[:5] if sentences else [backstory]
