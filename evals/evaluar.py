import sys
from pathlib import Path

# Al lanzar con python, solo evals/ entra en el sys.path. src/ hay que
# anadirlo a mano, y antes de importar config/workflow.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from deepeval.evaluate import AsyncConfig
from deepeval.integrations.langchain import CallbackHandler
from deepeval.metrics import TaskCompletionMetric
from deepeval.models import GeminiModel

from config import settings
from dataset import dataset
from workflow import crear_grafo

grafo = crear_grafo(enviar_email=False)
juez = GeminiModel(model="gemini-2.5-flash", api_key=settings.gemini_api_key)

for golden in dataset.evals_iterator(
    metrics=[TaskCompletionMetric(threshold=0.7, model=juez)],
    async_config=AsyncConfig(run_async=False),
):
    grafo.invoke(
        {
            "peticion": golden.input,
            "tipo_peticion": golden.additional_metadata["tipo_peticion"],
        },
        config={
            "configurable": {"thread_id": golden.input},
            "callbacks": [CallbackHandler()],
        },
    )
