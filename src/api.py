from typing import Literal
from fastapi import FastAPI
from pydantic import BaseModel,Field
from workflow import compiled_graph
from schema import PeticionIOC


app=FastAPI(
    title="SOC Multiagent",
    description="SOC Multiagent API",
    version="0.1.0"
    )


@app.get("/health")
def health():
    return {"status":"ok"}


@app.post("/analizar")
def health(peticion:PeticionIOC):
    config={"configurable": {"thread_id": "api-1"}}
    respuesta=compiled_graph.invoke({
        "peticion":peticion.peticion,
        "tipo_peticion":peticion.tipo_peticion
    },config=config)
    return respuesta




