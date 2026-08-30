from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from src.tools import search_tool, virus_total_checker
from langchain.chat_models import init_chat_model
from src.config import llm
from src.schema import AlertAnalysis, AlertTreatment,GradeGroundedness
from src.prompts import ALERT_ANALYZER_PROMPT,THREAT_ANALYZER_PROMPT

alert_analyzer = create_agent(
    model=llm,
    tools=[virus_total_checker],
    response_format=ToolStrategy(AlertAnalysis),
    name="alert_analyzer",
    system_prompt=ALERT_ANALYZER_PROMPT,
)


threat_analyzer = create_agent(
    model=llm,
    tools=[search_tool],
    response_format=ToolStrategy(AlertTreatment),
    name="threat_analyzer",
    system_prompt=THREAT_ANALYZER_PROMPT,
)