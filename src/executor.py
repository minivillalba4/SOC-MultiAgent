from typing import TypedDict
from agents import alert_analyzer,threat_analyzer
from tools import gmail_tools
from typing import Literal

class State (TypedDict):
    request:str
    request_type:Literal['ip', 'url', 'hash']
    alert_classification:Literal["True Positive","False Positive","True Negative","False Negative"]
    alert_severity:Literal["low","medium","high","critical"]
    classification_justification:list[str]
    triage_messages:list
    short_term_measures:str
    long_term_measures:str
    corrective_measures_justification:list[str]
    email_body:str
    email_sent:bool

def first_virus_total_analysis(state:State):
    result=alert_analyzer.invoke({
        "messages":[("human",
                     f"Extract the Iocs about {state["request"]}, indicating the appropriate {state["request_type"]}")]
    })
    pydantic_object=result["structured_response"]
    return {
        "alert_classification":pydantic_object.alert_classification,
        "alert_severity":pydantic_object.severity,
        "classification_justification":pydantic_object.justification,
        "triage_messages":result["messages"]

    }

def alert_response(state:State):
    result=threat_analyzer.invoke({
        "messages":[("human",
                     f"""Based on the request {state["request"]} previously detected as {state["alert_classification"]}
                     due to the following reasons {state["classification_justification"]},carry out a plan with measures applicable both immediately (that is, in the short term),
                     and in the long term, Attaching references and justifications of why it is appropriate to carry out those actions both in the long and in the short term""")]
    })
    pydantic_object=result["structured_response"]
    return{
        "short_term_measures":pydantic_object.short_term_measures,
        "long_term_measures":pydantic_object.long_term_measures,
        "corrective_measures_justification":pydantic_object.justification
    }

def email_notification(state:State):
    recipient="minivillalba4@gmail.com"
    subject=f"Alerta de seguridad {state['alert_severity']} : {state['alert_classification']}"
    body = f"""
                Hola,<br>
                Se ha completado el análisis de la siguiente alerta de seguridad.<br>
                RESUMEN DE LA ALERTA<br>
                Indicador analizado : {state['request']}<br>
                Tipo de indicador   : {state['request_type']}<br>
                Clasificación       : {state['alert_classification']}<br>
                Severidad           : {state['alert_severity']}<p>

                JUSTIFICACIÓN DE LA CLASIFICACIÓN<br>
                {"".join(f"- {reason}<br>" for reason in state["classification_justification"])}<p>


                MEDIDAS CORRECTIVAS PROPUESTAS<br>
                Medidas a corto plazo:<br>
                {state['short_term_measures'].replace(chr(10), "<br>")}<br>
                Medidas a largo plazo:<br>
                {state['long_term_measures'].replace(chr(10), "<br>")}<br>


                Justificación de las medidas:<br>
                {"".join(f"- {reason}<br>" for reason in state["corrective_measures_justification"])}<p>


                OBSERVACIONES<br>
                Este informe ha sido generado automáticamente por el sistema de análisis de incidentes.<br>
                Se recomienda revisar las medidas propuestas y proceder conforme a los procedimientos establecidos por el equipo de seguridad.<br>
                Un saludo,
                """
    send = None
    for tool in gmail_tools:
        if tool.name == "send_gmail_message":
            send = tool
            break

    if send is None:
        return {"email_sent": False, "email_error": "send tool not found"}

    try:
        send.invoke({"to": [recipient], "subject": subject, "message": body})
        sent, error = True, ""
    except Exception as e:
        sent, error = False, str(e)

    return {
        "email_body": body,
        "email_sent": sent,
    }
