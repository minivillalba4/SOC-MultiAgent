from langsmith import evaluate
from agentevals.trajectory.match import create_trajectory_match_evaluator
from langchain_core.messages import AIMessage
from langsmith.schemas import Run
from src.workflow import compiled_graph
from src.config import DATASET_NAME,llm,grader_llm
from pydantic import BaseModel,Field
from src.prompts import PROMPT_STRATEGY_JUDGE




def target(inputs: dict) -> dict:
  #Le pasas lo que necesita de entrada wl workflow
  return compiled_graph.invoke({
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


def find_runs(run: Run, name: str) -> list[Run]:
    found = []

    if run.name == name:
        found.append(run)

    for child in run.child_runs or []:
        found.extend(find_runs(child, name))

    return found

def virustotal_faithfulness_alert_classification(run: Run) -> bool:
    virus_total_runs=find_runs(run=run ,name="virus_total_checker")
    if not virus_total_runs:
        return False
    else:
        evidence = "\n\n".join(
        str(r.outputs)
        for r in virus_total_runs
        if r.outputs
        )
        final = str(run.outputs["alert_classification"])

        messages = [
        {
            "role": "system",
            "content": (
                "You are a grader assessing whether the final alert "
                "classification is grounded in and supported by the "
                "VirusTotal evidence."
            ),
        },
        {
            "role": "user",
            "content": (
                f"VirusTotal evidence:\n{evidence}\n\n"
                f"Final classification:\n{final}"
            ),
        },
    ]

    grade = grader_llm.invoke(messages)

    return grade.is_grounded

def virustotal_faithfulness_short_term_measures(run: Run) -> bool:
    virus_total_runs=find_runs(run=run ,name="virus_total_checker")
    if not virus_total_runs:
        return False
    else:
        evidence = "\n\n".join(
        str(r.outputs)
        for r in virus_total_runs
        if r.outputs
        )
        final = str(run.outputs["short_term_measures"])

        messages = [
        {
            "role": "system",
            "content": (
                "You are a grader assessing whether factual claims about "
                "the IOC in the short-term measures are grounded in and "
                "supported by the VirusTotal evidence. "
                "Do not require mitigation recommendations themselves "
                "to be present in VirusTotal."
            ),
        },
        {
            "role": "user",
            "content": (
                f"VirusTotal evidence:\n{evidence}\n\n"
                f"Final classification:\n{final}"
            ),
        },
    ]

    grade = grader_llm.invoke(messages)

    return grade.is_grounded


def virustotal_faithfulness_long_term_measures(run: Run) -> bool:
    virus_total_runs=find_runs(run=run ,name="virus_total_checker")
    if not virus_total_runs:
        return False
    else:
        evidence = "\n\n".join(
        str(r.outputs)
        for r in virus_total_runs
        if r.outputs
        )
        final = str(run.outputs["long_term_measures"])

        messages = [
        {
            "role": "system",
            "content": (
                "You are a grader assessing whether factual claims about "
                "the IOC in the long-term measures are grounded in and "
                "supported by the VirusTotal evidence. "
                "Do not require mitigation recommendations themselves "
                "to be present in VirusTotal."
            ),
        },
        {
            "role": "user",
            "content": (
                f"VirusTotal evidence:\n{evidence}\n\n"
                f"Final classification:\n{final}"
            ),
        },
    ]

    grade = grader_llm.invoke(messages)

    return grade.is_grounded

def websearch_faithfulness_alert_classificacion(run: Run) -> bool:
    web_search_runs=find_runs(run=run ,name="tavily_search")
    if not web_search_runs:
        return False
    else:
        evidence = "\n\n".join(
        str(r.outputs)
        for r in web_search_runs
        if r.outputs
        )
        final = str(run.outputs["alert_classification"])
        messages = [
                {
                    "role": "system",
                    "content": (
                        "You are a grader assessing whether the final alert "
                        "classification is grounded in and supported by the "
                        "Tavily evidence."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Tavily evidence:\n{evidence}\n\n"
                        f"Final classification:\n{final}"
                    ),
                },
            ]
        grade = grader_llm.invoke(messages)
        
        return grade.is_grounded

def websearch_faithfulness_short_term_measures(run: Run) -> bool:
    web_search_runs=find_runs(run=run ,name="tavily_search")
    if not web_search_runs:
        return False
    else:
        evidence = "\n\n".join(
        str(r.outputs)
        for r in web_search_runs
        if r.outputs
        )
        final = str(run.outputs["short_term_measures"])
        messages = [
                {
                    "role": "system",
                    "content": (
                        "You are a grader assessing whether factual claims about "
                        "the IOC in the short-term measures are grounded in and "
                        "supported by the Tavily evidence. "
                        "Do not require mitigation recommendations themselves "
                        "to be present in Tavily"
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Tavily evidence:\n{evidence}\n\n"
                        f"Final classification:\n{final}"
                    ),
                },
            ]
        grade = grader_llm.invoke(messages)
        
        return grade.is_grounded
        

def websearch_faithfulness_long_term_measures(run: Run) -> bool:
    web_search_runs=find_runs(run=run ,name="tavily_search")
    if not web_search_runs:
        return False
    else:
        evidence = "\n\n".join(
        str(r.outputs)
        for r in web_search_runs
        if r.outputs
        )
        final = str(run.outputs["long_term_measures"])
        messages = [
                {
                    "role": "system",
                    "content": (
                        "You are a grader assessing whether factual claims about "
                        "the IOC in the long-term measures are grounded in and "
                        "supported by the Tavily evidence. "
                        "Do not require mitigation recommendations themselves "
                        "to be present in Tavily"
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Tavily evidence:\n{evidence}\n\n"
                        f"Final classification:\n{final}"
                    ),
                },
            ]
        grade = grader_llm.invoke(messages)
        
        return grade.is_grounded

def strategy_judge(
    inputs: dict,
    outputs: dict,
    reference_outputs: dict
) -> dict:

    instructions = PROMPT_STRATEGY_JUDGE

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
                virustotal_faithfulness_alert_classification,virustotal_faithfulness_short_term_measures,virustotal_faithfulness_long_term_measures,
                websearch_faithfulness_alert_classificacion,websearch_faithfulness_short_term_measures,websearch_faithfulness_long_term_measures,
                strategy_judge],
    experiment_prefix="soc-evaluation",
    max_concurrency=2
)
