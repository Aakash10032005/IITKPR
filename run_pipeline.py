from src.pipeline import run_pipeline

if __name__ == "__main__":
    run_pipeline(
        dataset_path="data/test.csv",
        novels_dir="data/Books",
        output_path="outputs/results.csv"
    )
