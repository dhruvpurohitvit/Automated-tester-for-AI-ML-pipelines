import pandas as pd
import numpy as np
import os

def generate_dataset(output_path="data/student_performance.csv", num_records=1000):
    np.random.seed(42)  # For reproducibility

    # Generate features
    age = np.random.randint(18, 25, size=num_records)
    study_hours = np.random.uniform(1.0, 10.0, size=num_records).round(1)
    attendance = np.random.uniform(50.0, 100.0, size=num_records).round(1)
    
    # Base capability (hidden variable to generate correlated scores)
    base_capability = (study_hours / 10.0) * 0.4 + (attendance / 100.0) * 0.4 + np.random.uniform(0, 0.2, size=num_records)
    
    # Generate scores based on base capability
    assignment_score = (base_capability * 100 + np.random.normal(0, 5, size=num_records)).clip(0, 100).round(1)
    internal_marks = (base_capability * 50 + np.random.normal(0, 3, size=num_records)).clip(0, 50).round(1)
    exam_score = (base_capability * 100 + np.random.normal(0, 10, size=num_records)).clip(0, 100).round(1)
    
    # Target label: Calculate a final synthetic score to determine pass/fail
    # Weightings: Exam 50%, Internals 30%, Assignments 20%
    final_score = (exam_score * 0.5) + (internal_marks * 2 * 0.3) + (assignment_score * 0.2)
    
    # 50 is the pass threshold as per the mock logic
    pass_fail = np.where(final_score >= 50, "Pass", "Fail")

    # Create DataFrame
    df = pd.DataFrame({
        "age": age,
        "study_hours": study_hours,
        "attendance": attendance,
        "assignment_score": assignment_score,
        "internal_marks": internal_marks,
        "exam_score": exam_score,
        "pass_fail": pass_fail
    })
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Save to CSV
    df.to_csv(output_path, index=False)
    print(f"Dataset generated with {num_records} records at {output_path}")

if __name__ == "__main__":
    generate_dataset()
