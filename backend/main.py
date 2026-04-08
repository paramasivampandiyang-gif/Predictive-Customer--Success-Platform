from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import pandas as pd
import json
import os

from data_processor import process_pipeline
from ml_predictor import load_or_train_model, predict_churn_risk
from agent import generate_outreach_strategy

app = FastAPI(title="Predictive Customer Success API")

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global in-memory storage for MVP
app_state = {
    "df": None,
    "model": None,
    "results_cache": {} # customer_id -> result
}

@app.on_event("startup")
async def startup_event():
    # Attempt to load model and initial data if exists
    try:
        if os.path.exists("../data/customers.csv"):
            X, y, meta, df = process_pipeline("../data/customers.csv")
            if X is not None:
                # Pre-train or load model if there's labels
                try:
                    if y is not None:
                        app_state["model"] = load_or_train_model(X, y)
                    else:
                        app_state["model"] = load_or_train_model(X)
                except Exception as e:
                    print(f"Skipping model init: {e}")
                    
                app_state["df"] = df
                _process_and_cache(X, meta)
                
    except Exception as e:
        print(f"Startup error: {e}")

def _process_and_cache(X, meta, is_new=False):
    if app_state["model"] is not None:
        risk_probs = predict_churn_risk(app_state["model"], X)
        
        for i, idx in enumerate(meta.index):
            cust_id = meta.loc[idx, "customer_id"]
            app_state["results_cache"][cust_id] = {
                "customer": meta.loc[idx].to_dict(),
                "metrics": X.loc[idx].to_dict(),
                "churn_probability": float(risk_probs[i]),
                "status": "High Risk" if risk_probs[i] > 0.6 else "Medium Risk" if risk_probs[i] > 0.3 else "Low Risk",
                "outreach": None # Will be generated lazily
            }

@app.post("/api/upload")
async def upload_csv(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files allowed")
        
    os.makedirs("../data/uploads", exist_ok=True)
    file_path = f"../data/uploads/{file.filename}"
    
    with open(file_path, "wb") as f:
         f.write(file.file.read())
         
    X, y, meta, df = process_pipeline(file_path)
    if X is None:
        raise HTTPException(status_code=400, detail="Invalid CSV schema")
        
    # Assume we train/retrain if there are labels, else predict with existing model
    if y is not None:
        app_state["model"] = load_or_train_model(X, y)
    elif app_state["model"] is None:
        raise HTTPException(status_code=400, detail="Cannot predict without a pretrained model. Upload a CSV with labels first.")
    
    app_state["df"] = df
    _process_and_cache(X, meta)
    
    return {"message": "Data uploaded and processed", "rows": len(df)}

@app.get("/api/dashboard/stats")
async def get_stats():
    cache = app_state.get("results_cache", {})
    if not cache:
        return {"total_customers": 0, "at_risk": 0, "avg_risk": 0}
        
    total = len(cache)
    at_risk = sum(1 for c in cache.values() if c["churn_probability"] > 0.6)
    avg_risk = sum(c["churn_probability"] for c in cache.values()) / total
    
    return {
        "total_customers": total,
        "at_risk": at_risk,
        "avg_risk": round(avg_risk * 100, 1)
    }

@app.get("/api/customers")
async def get_customers():
    cache = app_state.get("results_cache", {})
    # Return as list sorted by risk desc
    customers_list = list(cache.values())
    customers_list.sort(key=lambda x: x["churn_probability"], reverse=True)
    return customers_list

@app.post("/api/agent/generate/{customer_id}")
async def generate_outreach(customer_id: str):
    cache = app_state.get("results_cache", {})
    if customer_id not in cache:
        raise HTTPException(status_code=404, detail="Customer not found")
        
    cust_data = cache[customer_id]
    
    # Merge metrics with basic info
    full_data = {**cust_data["customer"], **cust_data["metrics"]}
    
    outreach = generate_outreach_strategy(full_data, cust_data["churn_probability"])
    
    # Save to cache
    cust_data["outreach"] = outreach
    
    return outreach
