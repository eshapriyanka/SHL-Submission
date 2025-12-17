from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from engine import RecommendationEngine
import uvicorn
import os

# Initialize
app = FastAPI(title="SHL Assessment Recommender API")

# Initialize Engine - initialize it here so it loads only once when server starts
engine = RecommendationEngine()

# Input Schema
class QueryRequest(BaseModel):
    query: str

@app.get("/health")
def health_check():
    """Simple health check endpoint."""
    if engine.db.empty:
        return {"status": "unhealthy", "reason": "Database empty"}
    return {"status": "healthy"}

@app.post("/recommend")
def get_recommendations(request: QueryRequest):
    """
    Accepts a query string and returns recommended assessments.
    """
    if not request.query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    results = engine.recommend(request.query, top_k=5)
    
    if not results:
        return {"message": "No recommendations found."}
        
    formatted_results = []
    for item in results:
        formatted_results.append({
            "Assessment name": item['Assessment Name'],
            "URL": item['URL'],
            "Test Type": item.get('Test Type', 'General'), # Good for debugging
            "Score": float(item['Score'])
        })

    return {
        "query": request.query,
        "recommendations": formatted_results
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)