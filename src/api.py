from typing import Literal
from fastapi import FastAPI
from pydantic import BaseModel,Field
from .workflow import compiled_graph
from .schema import IOCRequest


app=FastAPI(
    title="SOC Multiagent",
    description="SOC Multiagent API",
    version="0.1.0"
    )


@app.get("/health")
def health():
    return {"status":"ok"}


@app.post("/analyze")
def health(request:IOCRequest):
    config={"configurable": {"thread_id": "api-1"}}
    response=compiled_graph.invoke({
        "request":request.request,
        "request_type":request.request_type
    },config=config)
    return response




