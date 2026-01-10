def aggregate_claim(contradiction, temporal):
    if contradiction["contradicts"] and temporal["late_override"]:
        return "CLAIM_INVALID"
    if contradiction["contradicts"]:
        return "CLAIM_SUSPECT"
    return "CLAIM_VALID"


def aggregate_global(claim_states):
    if "CLAIM_INVALID" in claim_states:
        return 0  # CONTRADICT
    if claim_states.count("CLAIM_SUSPECT") >= 2:
        return 0
    return 1  # CONSISTENT
