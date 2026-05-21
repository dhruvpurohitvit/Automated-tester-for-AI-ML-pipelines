from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import time
import random
import os
import joblib
import pandas as pd
from utils.logger import app_logger as logger


app = FastAPI(title="Mock AI Workflow API", version="1.0.0")

# Load model globally
MODEL_PATH = os.environ.get("MODEL_PATH", "models/student_model.pkl")
try:
    ml_model = joblib.load(MODEL_PATH)
    logger.info(f"Successfully loaded ML model from {MODEL_PATH}")
except Exception as e:
    logger.warning(f"Failed to load ML model from {MODEL_PATH}. Exception: {e}")
    ml_model = None
class StudentRecord(BaseModel):
    name: Optional[str] = None
    age: Optional[str | int] = None
    score: Optional[str | int] = None

class IngestResponse(BaseModel):
    status: str
    message: str
    records_received: int

class PredictRequest(BaseModel):
    name: str
    age: int
    score: int

class PredictResponse(BaseModel):
    name: str
    prediction: str
    confidence: float

@app.post("/api/v1/ingest", response_model=IngestResponse)
async def ingest_data(data: List[StudentRecord]):
    """Simulates data ingestion from external sources."""
    if not data:
        raise HTTPException(status_code=400, detail="Empty data payload")
    
    logger.info(f"Ingested {len(data)} records")
    return {
        "status": "success",
        "message": "Data successfully ingested into the pipeline.",
        "records_received": len(data)
    }

@app.post("/api/v1/predict", response_model=List[PredictResponse])
async def predict(data: List[PredictRequest]):
    """Simulates a deployed Machine Learning model inference."""
    results = []
    
    # Collect data for batch prediction if model is available
    if ml_model and len(data) > 0:
        features_list = []
        for row in data:
            # Deterministically synthesize missing features
            study_hours = (row.score / 100) * 8 + 2
            attendance = (row.score / 100) * 50 + 50
            assignment_score = row.score
            internal_marks = row.score / 2
            exam_score = row.score
            
            features_list.append({
                "age": row.age,
                "study_hours": study_hours,
                "attendance": attendance,
                "assignment_score": assignment_score,
                "internal_marks": internal_marks,
                "exam_score": exam_score
            })
            
        features_df = pd.DataFrame(features_list)
        try:
            predictions = ml_model.predict(features_df)
            probabilities = ml_model.predict_proba(features_df)
            
            for i, row in enumerate(data):
                # Class 1 is usually 'Pass' if sorted alphabetically (Fail, Pass)
                # But to be safe, get the max probability
                pred_label = predictions[i]
                confidence = float(max(probabilities[i]))
                
                results.append({
                    "name": row.name,
                    "prediction": pred_label,
                    "confidence": round(confidence, 2)
                })
        except Exception as e:
            logger.error(f"Inference failed: {e}")
            raise HTTPException(status_code=500, detail="Inference failed")
    else:
        # Fallback to mock logic if model failed to load
        for row in data:
            time.sleep(0.01)
            prediction = "Pass" if row.score >= 50 else "Fail"
            # Deterministic pseudo-random for tests if falling back
            random.seed(row.score + row.age)
            confidence = round(random.uniform(0.70, 0.99), 2)
            results.append({
                "name": row.name,
                "prediction": prediction,
                "confidence": confidence
            })
    
    logger.info(f"Generated predictions for {len(data)} records")
    return results

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "uptime_seconds": time.time()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
