from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from tools import search_tool, gmail_tools, virus_total_checker
from config import llm
from schema import AlertAnalysis, AlertTreatment,AlertNotification
from prompts import ALERT_ANALYZER_PROMPT,THREAT_ANALYZER_PROMPT

alert_analyzer = create_agent(
    model=llm,
    tools=[search_tool, virus_total_checker],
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