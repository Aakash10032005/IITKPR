"""Main control flow for the TEAMNAME_KDSH_2026 pipeline.

This module wires ingestion, retrieval, LLM judges, and aggregation.
"""
from pathlib import Path
import yaml
import pandas as pd
from dotenv import load_dotenv
from . import pathway_index, retrieval, claims, contradiction, temporal, aggregation

# Load environment variables
load_dotenv()


def run_pipeline(dataset_path: str, novels_dir: str, output_path: str):
    """
    Run the full pipeline for narrative consistency detection.
    
    Args:
        dataset_path: Path to test.csv with backstories
        novels_dir: Path to directory containing novel .txt files
        output_path: Path for output results.csv
    """
    # Load config
    cfg = yaml.safe_load(open("config/config.yaml"))
    
    print("=" * 60)
    print("KDSH 2026 - Track A: Long-Context Narrative Consistency")
    print("=" * 60)
    
    # Build Pathway index
    print("\n[1/4] Building vector index over novels...")
    index = pathway_index.build_index(novels_dir)
    
    # Load test data
    print(f"\n[2/4] Loading test data from {dataset_path}...")
    df = pd.read_csv(dataset_path)
    print(f"      Found {len(df)} examples to process.")
    
    results = []
    
    print("\n[3/4] Processing examples...")
    for idx, row in df.iterrows():
        example_id = row['id']
        backstory = row['content']
        book_name = row.get('book_name', 'Unknown')
        char_name = row.get('char', 'Unknown')
        
        print(f"\n  [{idx+1}/{len(df)}] ID {example_id}: {char_name} ({book_name})")
        
        # Extract claims
        print("        - Extracting claims...")
        claim_list = claims.extract_claims(backstory)
        print(f"        - Found {len(claim_list)} claims")
        
        if not claim_list:
            print("        - No claims extracted, defaulting to consistent")
            results.append({'id': example_id, 'prediction': 1})
            continue
        
        # Retrieve evidence for each claim
        print("        - Retrieving evidence...")
        evidence_list = []
        for claim in claim_list:
            evidence = retrieval.retrieve_evidence(
                index, claim, 
                top_k=cfg['defaults']['k_retrieval']
            )
            evidence_list.append(evidence)
        
        # Prepare evidence texts for judges
        evidence_texts = []
        for evidence in evidence_list:
            if evidence and len(evidence) > 0 and evidence[0].get('text'):
                # Combine top evidence passages
                combined = " ".join([e.get('text', '') for e in evidence[:3]])
                evidence_texts.append(combined)
            else:
                evidence_texts.append("")
        
        # Judge contradiction and temporal consistency
        print("        - Judging contradiction...")
        contra_scores = contradiction.judge_contradiction(claim_list, evidence_texts)
        
        print("        - Judging temporal consistency...")
        temp_scores = temporal.judge_temporal(claim_list, evidence_texts)
        
        # Aggregate decisions
        print("        - Aggregating...")
        claim_decisions = []
        for c_score, t_score in zip(contra_scores, temp_scores):
            is_contradiction = c_score > cfg['defaults']['contradiction_threshold']
            is_temporal_issue = t_score < cfg['defaults']['temporal_threshold']
            
            decision = aggregation.aggregate_claim(
                {'contradicts': is_contradiction},
                {'late_override': is_temporal_issue}
            )
            claim_decisions.append(decision)
        
        # Final global decision
        final_decision = aggregation.aggregate_global(claim_decisions)
        
        label = "CONSISTENT" if final_decision == 1 else "CONTRADICT"
        print(f"        -> Result: {label} ({final_decision})")
        
        results.append({'id': example_id, 'prediction': final_decision})
    
    # Write results
    print(f"\n[4/4] Writing results to {output_path}...")
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    
    results_df = pd.DataFrame(results)
    results_df.to_csv(output_path, index=False)
    
    # Summary
    consistent_count = sum(1 for r in results if r['prediction'] == 1)
    contradict_count = len(results) - consistent_count
    
    print("\n" + "=" * 60)
    print("COMPLETE!")
    print(f"  Total examples: {len(results)}")
    print(f"  Consistent: {consistent_count}")
    print(f"  Contradict: {contradict_count}")
    print(f"  Results saved to: {output_path}")
    print("=" * 60)
