from langgraph.graph import StateGraph,START,END
#from langchain.agents.structured_output import ToolStrategy
#from langgraph.types import interrupt
from langgraph.checkpoint.memory import MemorySaver
from executor import (first_virus_total_analysis,
                      alert_response,email_notification,
                      State)


def create_graph(send_email: bool = True):
    graph = StateGraph(State)
    graph.add_node("VirusTotal Analysis", first_virus_total_analysis)
    graph.add_node("Alert Response", alert_response)
    graph.add_edge(START, "VirusTotal Analysis")
    graph.add_edge("VirusTotal Analysis", "Alert Response")
    if send_email:
        graph.add_node("Send Email", email_notification)
        graph.add_edge("Alert Response", "Send Email")
        graph.add_edge("Send Email", END)
    else:
        graph.add_edge("Alert Response", END)
    return graph.compile(checkpointer=MemorySaver())

compiled_graph = create_graph(send_email=True)
