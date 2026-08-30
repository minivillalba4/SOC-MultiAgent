from fastapi import FastAPI
from src.workflow import compiled_graph
from src.schema import (
    AnalyzeRequest,
    AnalysisResponse,
    AlertAnalysis,
    AlertTreatment,
)
from fastapi.middleware.cors import CORSMiddleware

app=FastAPI(
    title="SOC Multiagent",
    description="SOC Multiagent API",
    version="0.1.0"
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

@app.get("/health")
def health():
    return {"status":"ok"}


@app.post("/analyze",response_model=AnalysisResponse)
def analyze_ioc(request:AnalyzeRequest):
    response=compiled_graph.invoke({
        "request":request.request,
        "request_type":request.request_type,
        "recipient": request.recipient
    })
    return AnalysisResponse(
        analysis=AlertAnalysis(
            alert_classification=response["alert_classification"],
            virus_total_evidence=(response["virus_total_evidence"])
        ),
        treatment=AlertTreatment(
            short_term_measures=response["short_term_measures"],
            long_term_measures=response["long_term_measures"],
            web_search_evidence=response["web_search_evidence"])
    )



