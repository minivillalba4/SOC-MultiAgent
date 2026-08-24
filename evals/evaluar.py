from langsmith import evaluate
from agentevals.trajectory.match import create_trajectory_match_evaluator
from langchain_core.messages import AIMessage
from src.workflow import app
from src.config import DATASET_NAME
from pydantic import BaseModel,Field
from src.prompts import PROMPT_SHORT_TERM_MEASURES,PROMPT_LONG_TERM_MEASURES,PROMPT_CORRECTIVE_MEASURES_JUSTIFICATION
from src.config import llm




def target(inputs: dict) -> dict:
  #Le pasas lo que necesita de entrada wl workflow
  return app.invoke({
    "request": inputs["request"],
    "request_type": inputs["request_type"],
    })



def alert_classification_match(outputs: dict, reference_outputs: dict) -> bool:
    """Check if the answer exactly matches the expected answer."""
    return outputs["alert_classification"] == reference_outputs["alert_classification"]

trajectory_evaluator=create_trajectory_match_evaluator(
    trajectory_match_mode="superset",
    tool_args_match_mode="ignore"
)

def trajectory_match(
    inputs: dict,
    outputs: dict,
    reference_outputs: dict,
):
    reference_trajectory = [
        AIMessage(
            content="",
            tool_calls=[
                {
                    "id": str(i),
                    "name": tool_name,
                    "args": {},
                }
            ],
        )
        for i, tool_name in enumerate(reference_outputs["expected_tools"])
    ]

    result= trajectory_evaluator(
        outputs=outputs["messages"],
        reference_outputs=reference_trajectory,
    )
    return {
        "key": "trajectory_match",
        "score": result["score"],
        "comment": result.get("comment"),
    }
    


def long_term_measures_judge(
    inputs: dict,
    outputs: dict,
    reference_outputs: dict
) -> dict:

    instructions = PROMPT_LONG_TERM_MEASURES

    class Response(BaseModel):
            score: float = Field(
            ge=0.0,
            le=1.0,
            description="Evaluation score between 0.0 and 1.0, where 1.0 means the response fully satisfies the evaluation criteria."
        )
            reasoning: str = Field(
            description="Reason explaining why this evaluation score was assigned."
        )

    msg = (
    f"IOC: {inputs['request']}\n"
    f"IOC type: {inputs['request_type']}\n"
    f"alert_classification: {outputs['alert_classification']}\n"
    f"virus_total_evidence: {outputs['virus_total_evidence']}\n"
    f"web_search_evidence: {outputs['web_search_evidence']}\n"
    f"long_term_measures: {outputs['long_term_measures']}\n"
    )

    judge_llm = llm.with_structured_output(Response)

    response = judge_llm.invoke([
        ("system", instructions),
        ("human", msg),
    ])

    return {
        "score": response.score,
        "comment": response.reasoning
    }


def short_term_measures_judge(
    inputs: dict,
    outputs: dict,
    reference_outputs: dict
) -> dict:

    instructions = PROMPT_SHORT_TERM_MEASURES

    class Response(BaseModel):
        score: float = Field(
        ge=0.0,
        le=1.0,
        description="Evaluation score between 0.0 and 1.0, where 1.0 means the response fully satisfies the evaluation criteria."
    )
        reasoning: str = Field(
        description="Reason explaining why this evaluation score was assigned."
    )

    msg = (
    f"IOC: {inputs['request']}\n"
    f"IOC type: {inputs['request_type']}\n"
    f"alert_classification: {outputs['alert_classification']}\n"
    f"virus_total_evidence: {outputs['virus_total_evidence']}\n"
    f"web_search_evidence: {outputs['web_search_evidence']}\n"
    f"short_term_measures: {outputs['short_term_measures']}\n"
    )

    judge_llm = llm.with_structured_output(Response)

    response = judge_llm.invoke([
        ("system", instructions),
        ("human", msg),
    ])

    return {
        "score": response.score,
        "comment": response.reasoning
    }


def corrective_measures_justification_judge(
    inputs: dict,
    outputs: dict,
    reference_outputs: dict
) -> dict:

    instructions = PROMPT_CORRECTIVE_MEASURES_JUSTIFICATION

    class Response(BaseModel):
            score: float = Field(
            ge=0.0,
            le=1.0,
            description="Evaluation score between 0.0 and 1.0, where 1.0 means the response fully satisfies the evaluation criteria."
        )
            reasoning: str = Field(
            description="Reason explaining why this evaluation score was assigned."
        )

    msg = (
        f"IOC: {inputs['request']}\n"
        f"IOC type: {inputs['request_type']}\n"
        f"alert_classification: {outputs['alert_classification']}\n"
        f"virus_total_evidence: {outputs['virus_total_evidence']}\n"
        f"web_search_evidence: {outputs['web_search_evidence']}\n"
        f"short_term_measures: {outputs['short_term_measures']}\n"
        f"long_term_measures: {outputs['long_term_measures']}\n"
        )

    judge_llm = llm.with_structured_output(Response)

    response = judge_llm.invoke([
        ("system", instructions),
        ("human", msg),
    ])

    return {
        "score": response.score,
        "comment": response.reasoning
    }



results = evaluate(
    target,
    data=DATASET_NAME,
    evaluators=[alert_classification_match,
                trajectory_match,
                short_term_measures_judge,
                long_term_measures_judge,
                corrective_measures_justification_judge],
    experiment_prefix="soc-evaluation",
    max_concurrency=1
)
