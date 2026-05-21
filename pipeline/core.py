import time
import random
import os
import joblib
import pandas as pd
from utils.logger import pipeline_logger as logger
from utils.config import get_setting

# Load model globally
MODEL_PATH = os.environ.get("MODEL_PATH", "models/student_model.pkl")
try:
    ml_model = joblib.load(MODEL_PATH)
    logger.info(f"Successfully loaded ML model from {MODEL_PATH}")
except Exception as e:
    logger.warning(f"Failed to load ML model from {MODEL_PATH}. Exception: {e}")
    ml_model = None

# This is our raw data coming into the pipeline
RAW_DATA = [
    {"name": "Alice", "age": "20", "score": "88"},
    {"name": "Bob", "age": None, "score": "72"}, 
    {"name": "Charlie", "age": "19", "score": "95"},
    {"name": "Diana", "age": "22", "score": "150"},
    {"name": "Eve", "age": "21", "score": "65"},
    {"name": "Frank", "name": None, "age": "23", "score": "78"}
]

# 1. Data Ingestion
def data_ingestion(data=None):
    data = data if data is not None else RAW_DATA
    logger.info(f"Ingested {len(data)} records")
    return data

# 2. Preprocessing
def preprocessing(data):
    cleaned = [row for row in data if all(v is not None for v in row.values())]
    logger.info(f"Preprocessing: {len(data)} rows in -> {len(cleaned)} rows out")
    return cleaned

# 3. Feature Transformation
def feature_transformation(data):
    transformed = []
    for row in data:
        score = int(row.get("score"))
        age = int(row.get("age"))
        
        # Deterministically synthesize missing features based on score
        study_hours = (score / 100) * 8 + 2
        attendance = (score / 100) * 50 + 50
        assignment_score = score
        internal_marks = score / 2
        exam_score = score
        
        transformed.append({
            "name": row.get("name"),
            "age": age,
            "score": score,
            "study_hours": study_hours,
            "attendance": attendance,
            "assignment_score": assignment_score,
            "internal_marks": internal_marks,
            "exam_score": exam_score
        })
    logger.info(f"Feature Transformation: converted age and score, synthesized features")
    return transformed

# 4. Model Inference
def model_inference(data):
    predictions = []
    
    if ml_model and len(data) > 0:
        # Extract features for model
        features_list = []
        for row in data:
            features_list.append({
                "age": row["age"],
                "study_hours": row["study_hours"],
                "attendance": row["attendance"],
                "assignment_score": row["assignment_score"],
                "internal_marks": row["internal_marks"],
                "exam_score": row["exam_score"]
            })
            
        features_df = pd.DataFrame(features_list)
        preds = ml_model.predict(features_df)
        probs = ml_model.predict_proba(features_df)
        
        for i, row in enumerate(data):
            pred_label = preds[i]
            confidence = float(max(probs[i]))
            
            # Keep only name, age, score, prediction, confidence in output
            # to remain backward compatible
            predictions.append({
                "name": row["name"],
                "age": row["age"],
                "score": row["score"],
                "prediction": pred_label,
                "confidence": round(confidence, 2)
            })
    else:
        # Fallback to mock logic
        for row in data:
            prediction = "Pass" if row["score"] >= 50 else "Fail"
            random.seed(row["score"] + row["age"])
            confidence = round(random.uniform(0.70, 0.99), 2)
            
            predictions.append({
                "name": row["name"],
                "age": row["age"],
                "score": row["score"],
                "prediction": prediction,
                "confidence": confidence
            })
            
    logger.info(f"Model Inference: generated predictions for {len(data)} records")
    return predictions

# 5. Prediction Validation
def prediction_validation(data):
    min_score = get_setting("pipeline.score_min", 0)
    max_score = get_setting("pipeline.score_max", 100)
    conf_thresh = get_setting("pipeline.confidence_threshold", 0.70)
    
    valid = []
    for row in data:
        if min_score <= row["score"] <= max_score and row["confidence"] >= conf_thresh:
            valid.append(row)
        else:
            logger.warning(f"Validation failure for record: {row['name']} (Score: {row['score']}, Conf: {row['confidence']})")
    return valid

# 6. Output Generation
def output_generation(data, start_time, total_in):
    end_time = time.time()
    result = {
        "output": data,
        "total_records_in": total_in,
        "total_records_out": len(data),
        "duration_seconds": round(end_time - start_time, 4)
    }
    logger.info(f"Output Generation: {result['total_records_out']} valid records out of {total_in}. Took {result['duration_seconds']}s")
    return result

def run_pipeline(data=None):
    start = time.time()
    
    step1 = data_ingestion(data)
    total_in = len(step1)
    
    step2 = preprocessing(step1)
    step3 = feature_transformation(step2)
    step4 = model_inference(step3)
    step5 = prediction_validation(step4)
    
    return output_generation(step5, start, total_in)