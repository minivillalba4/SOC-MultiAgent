from typing import Literal

from langgraph.graph import MessagesState

from src.agents import alert_analyzer, threat_analyzer
from src.schema import Classification, VirusTotalEvidence, WebSearchEvidence
from src.tools import gmail_tools
import html
from src.config import SOC_RECIPIENT_EMAIL


class State(MessagesState):
    request: str
    request_type: Literal["ip", "url", "hash"]
    alert_classification: Classification
    virus_total_evidence: VirusTotalEvidence
    web_search_evidence: list[WebSearchEvidence]
    short_term_measures: str
    long_term_measures: str
    recipient: str
    email_body: str
    email_sent: bool
    email_error: str


def first_virus_total_analysis(state: State):
    result = alert_analyzer.invoke(
        {
            "messages": [
                (
                    "human",
                    f"Extract the IOCs about {state['request']}, "
                    f"indicating the appropriate {state['request_type']}",
                )
            ]
        }
    )

    pydantic_object = result["structured_response"]

    return {
        "alert_classification": pydantic_object.alert_classification,
        "virus_total_evidence": pydantic_object.virus_total_evidence,
        "messages":result["messages"]
    }


def alert_response(state: State):
    result = threat_analyzer.invoke(
        {
            "messages": [
                (
                    "human",
                    f"""
                    Analyze the IOC {state["request"]}.

                    The previously established classification is:
                    {state["alert_classification"]}

                    Use web search to obtain contextual evidence and propose
                    appropriate short-term and long-term measures.
                    You can continue on what VirusTotal has previously found out:
                    {state["virus_total_evidence"]}

                    """,
                )
            ]
        }
    )

    pydantic_object = result["structured_response"]

    return {
        "short_term_measures": pydantic_object.short_term_measures,
        "long_term_measures": pydantic_object.long_term_measures,
        "web_search_evidence": pydantic_object.web_search_evidence,
        "messages":result["messages"]
    }


def email_notification(state: State):
    recipient = state.get("recipient") or SOC_RECIPIENT_EMAIL

    subject = (
        f"Alerta de seguridad "
        f"{state['alert_classification']}"
    )

    # -------------------------
    # Evidencia de VT -> HTML
    # -------------------------
    vt = state["virus_total_evidence"]

    vt_html = f"""
        Malicious: {vt.malicious}<br>
        Suspicious: {vt.suspicious}<br>
        Harmless: {vt.harmless}<br>
        Undetected: {vt.undetected}<br>
        Total: {vt.total}<br>
    """

    # -------------------------
    # Evidencia de Tavily -> HTML
    # -------------------------
    web_evidence = state.get("web_search_evidence", [])

    if web_evidence:
        web_html = "".join(
            f"""
            <b>{html.escape(evidence.title or "Sin título")}</b><br>
            Fuente: {html.escape(evidence.url or "No disponible")}<br>
            {html.escape(evidence.content or "No disponible")}<br><br>
            """
            for evidence in web_evidence
        )
    else:
        web_html = "No se obtuvo evidencia adicional mediante búsqueda web."

    # -------------------------
    # Cuerpo del email
    # -------------------------
    body = f"""
        Hola,<br><br>

        Se ha completado el análisis de la siguiente alerta de seguridad.<br><br>

        <b>RESUMEN DE LA ALERTA</b><br>
        Indicador analizado: {html.escape(state['request'])}<br>
        Tipo de indicador: {html.escape(state['request_type'])}<br>
        Clasificación: {html.escape(str(state['alert_classification']))}<br><br>

        <b>MEDIDAS CORRECTIVAS PROPUESTAS</b><br><br>

        <b>Medidas a corto plazo:</b><br>
        {html.escape(state['short_term_measures']).replace(chr(10), "<br>")}
        <br><br>

        <b>Medidas a largo plazo:</b><br>
        {html.escape(state['long_term_measures']).replace(chr(10), "<br>")}
        <br><br>

        <b>OBSERVACIONES</b><br>
        Este informe ha sido generado automáticamente por el sistema
        de análisis de incidentes.<br>

        Se recomienda revisar las medidas propuestas y proceder conforme
        a los procedimientos establecidos por el equipo de seguridad.<br><br>

        Un saludo,
    """

    # -------------------------
    # Find Gmail send tool
    # -------------------------
    send = None

    for tool in gmail_tools:
        if tool.name == "send_gmail_message":
            send = tool
            break

    if send is None:
        return {
            "email_body": body,
            "email_sent": False,
            "email_error": "send tool not found",
        }

    # -------------------------
    # Send email
    # -------------------------
    try:
        send.invoke(
            {
                "to": [recipient],
                "subject": subject,
                "message": body,
            }
        )

        sent = True
        error = ""

    except Exception as e:
        sent = False
        error = str(e)

    return {
        "email_body": body,
        "email_sent": sent,
        "email_error": error,
    }