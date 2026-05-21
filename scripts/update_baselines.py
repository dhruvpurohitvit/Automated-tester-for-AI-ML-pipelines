import json
import os
from pipeline.core import run_pipeline
from utils.config import get_setting

def update_pipeline_baseline():
    print("Running pipeline to generate new baseline...")
    result = run_pipeline()
    
    DATA_DIR = get_setting("paths.data_dir", "tests/data")
    baseline_path = os.path.join(DATA_DIR, "pipeline_baseline.json")
    
    # Check if we should overwrite
    if os.path.exists(baseline_path):
        confirm = input(f"Baseline {baseline_path} already exists. Overwrite? (y/n): ")
        if confirm.lower() != 'y':
            print("Aborted updating baseline.")
            return

    os.makedirs(DATA_DIR, exist_ok=True)
    with open(baseline_path, "w") as f:
        json.dump(result, f, indent=2)
        
    print(f"Successfully updated pipeline baseline at {baseline_path}")

if __name__ == "__main__":
    update_pipeline_baseline()
