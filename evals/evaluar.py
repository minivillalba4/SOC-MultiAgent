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
from workflow import create_graph

graph=create_graph(send_email=False)

judge=GeminiModel(model="gemini-2.5-flash",api_key=settings.gemini_api_key,
                 temperature=0)

for golden in dataset.evals_iterator(
    metrics=[TaskCompletionMetric(threshold=0.7,model=judge),
             ToolCorrectnessMetric(threshold=0.7,model=judge),
                ExactMatchMetric(threshold=1.0),
                FaithfulnessMetric(threshold=0.7,model=judge)],
    async_config=AsyncConfig(run_async=False),
    error_config=ErrorConfig(ignore_errors=False,skip_on_missing_params=False),
    ):
    state=graph.invoke(
        {
        "request":golden.input,
        "request_type":golden.additional_metadata["request_type"],
        },
        config={
            "configurable":{"thread_id":str(uuid.uuid4())},
            "callbacks":[CallbackHandler()]
        }
    )

    trace=current_trace_context.get()

    update_current_trace(
        output=state["alert_classification"],
        expected_output=get_current_golden().expected_output,
        expected_tools=get_current_golden().expected_tools,
        retrieval_context=[str(tc.output) for tc in (trace.tools_called or []) if tc.output]
    )
