"""Main control flow for the TEAMNAME_KDSH_2026 pipeline.

This module wires ingestion, retrieval, LLM judges, and aggregation.
Functions are minimal stubs to be expanded during development.
"""
from pathlib import Path
import yaml
from . import pathway_index, retrieval, aggregation


def run(config_path: str, input_path: str, output_path: str):
    cfg = yaml.safe_load(open(config_path))
    # Ingest/build index (stub)
    pathway_index.build_index(Path("data/novels"))
    # Retrieve candidates (stub)
    docs = retrieval.retrieve(input_path, cfg)
    # Aggregate decisions (stub)
    results = aggregation.decide(docs, cfg)
    # Write outputs
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("id,result\n")
        for i, r in enumerate(results, start=1):
            f.write(f"{i},{r}\n")
