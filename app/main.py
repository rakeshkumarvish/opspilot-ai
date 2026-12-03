from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.graph import opspilot

app = FastAPI(
    title="OpsPilot AI",
    description="AI-powered DevOps Incident Response Platform",
    version="1.0.0"
)


class IncidentRequest(BaseModel):
    incident: str = Field(min_length=5, max_length=10000)


@app.get("/")
def home():
    return {
        "message": "Welcome to OpsPilot AI",
        "status": "running"
    }


@app.post("/analyze")
def analyze_incident(request: IncidentRequest):

    try:
        result = opspilot.invoke({
            "incident": request.incident,
            "classification": "",
            "root_cause": "",
            "recommendation": ""
        })

        return {
            "classification": result["classification"],
            "root_cause": result["root_cause"],
            "recommendation": result["recommendation"]
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Incident analysis failed. Check server logs."
        )