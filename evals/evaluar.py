from deepeval.evaluate import AsyncConfig,ErrorConfig,CacheConfig
from deepeval.dataset import EvaluationDataset,get_current_golden
from deepeval.integrations.langchain import CallbackHandler
from deepeval.metrics import TaskCompletionMetric,ToolCorrectnessMetric,ExactMatchMetric,FaithfulnessMetric
from deepeval.models import GeminiModel
from deepeval.test_case import LLMTestCase,ToolCall
from deepeval.tracing import update_current_trace,current_trace_context
import uuid
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from config import settings
from dataset import dataset
from workflow import crear_grafo

grafo=crear_grafo(enviar_email=False)

juez=GeminiModel(model="gemini-2.5-flash",api_key=settings.gemini_api_key,
                 temperature=0)

snapshot=EvaluationDataset()

for golden in dataset.evals_iterator(
    metrics=[TaskCompletionMetric(threshold=0.7,model=juez),
             ToolCorrectnessMetric(available_tools=[
                ToolCall(name="virus_total_checker"),
                ToolCall(name="tavily_search")
             ],
             threshold=0.7,model=juez),
                ExactMatchMetric(threshold=1.0),
                FaithfulnessMetric(threshold=0.7,model=juez)],
    async_config=AsyncConfig(run_async=False),
    error_config=ErrorConfig(ignore_errors=False,skip_on_missing_params=False),
    ):
    estado=grafo.invoke(
        {
        "peticion":golden.input,
        "tipo_peticion":golden.additional_metadata["tipo_peticion"],
        },
        config={
            "configurable":{"thread_id":str(uuid.uuid4())},
            "callbacks":[CallbackHandler()]
        }
    )

    traza=current_trace_context.get()

    update_current_trace(
        output=estado["clasificacion_alerta"],
        expected_output=get_current_golden().expected_output,
        expected_tools=get_current_golden().expected_tools,
        retrieval_context=[str(tc.output) for tc in (traza.tools_called or []) if tc.output]
    )
