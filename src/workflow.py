from langgraph.graph import StateGraph,START,END
#from langchain.agents.structured_output import ToolStrategy
#from langgraph.types import interrupt
from langgraph.checkpoint.memory import MemorySaver
from executor import (primer_analisis_virus_total,
                      respuesta_alerta,notificacion_email,
                      State)


def crear_grafo(enviar_email: bool = True):
    """Construye el pipeline de triaje.

    Con enviar_email=False el nodo de correo NO se construye: el grafo termina
    tras "Respuesta Alerta". Es lo que usan las evals, y asi es imposible que
    una grabacion mande un email real (no hay nodo que lo mande, no depende de
    acordarse de interrumpir el grafo en el sitio correcto).
    """
    graph=StateGraph(State)

    graph.add_node("Analisis VirusTotal",primer_analisis_virus_total)
    graph.add_node("Respuesta Alerta",respuesta_alerta)

    graph.add_edge(START,"Analisis VirusTotal")
    graph.add_edge("Analisis VirusTotal","Respuesta Alerta")

    if enviar_email:
        graph.add_node("Envio Email",notificacion_email)
        graph.add_edge("Respuesta Alerta","Envio Email")
        graph.add_edge("Envio Email",END)
    else:
        graph.add_edge("Respuesta Alerta",END)

    return graph.compile(checkpointer=MemorySaver())


# Lo que importa main.py: produccion, con email.
compiled_graph=crear_grafo(enviar_email=True)
