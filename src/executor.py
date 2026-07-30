from typing import TypedDict
from agents import analizador_alertas,analizador_amenazas
from tools import gmail_tools
from typing import Literal

class State (TypedDict):
    peticion:str
    tipo_peticion:Literal['ip', 'url', 'hash']
    clasificacion_alerta:Literal["Falso Positivo","Verdadero Positivo"]
    # Sin tilde: el valor real lo produce AnalisisAlerta.severidad en schema.py
    severidad_alerta:Literal["baja","media","alta","critica"]
    justificacion_clasificacion:list[str]
    # Mensajes crudos del agente de triaje. Sin esto el estado devuelto por
    # invoke() no dice que herramientas se usaron, porque el nodo se queda solo
    # con structured_response. Lo consumen las evals (evals/grabar.py).
    mensajes_triaje:list
    medidas_cp:str
    medidas_lp:str
    justificacion_medidas_correctivas:list[str]
    cuerpo_email:str
    email_enviado:bool


    



def primer_analisis_virus_total(state:State):
    resultado=analizador_alertas.invoke({
        "messages":[("human",
                     f"Extrae los Ioc sobre {state["peticion"]}, indicando el {state["tipo_peticion"]} adecuado")]
    })
    objeto_pydantic=resultado["structured_response"]
    return {
        "clasificacion_alerta":objeto_pydantic.clasificacion_alerta,
        "severidad_alerta":objeto_pydantic.severidad,
        "justificacion_clasificacion":objeto_pydantic.justificacion,
        "mensajes_triaje":resultado["messages"]

    }

def respuesta_alerta(state:State):
    resultado=analizador_amenazas.invoke({
        "messages":[("human",
                     f"""En base a la peticion {state["peticion"]} anteriormente detectada como {state["clasificacion_alerta"]}
                     dedibo a los siguientes motivos {state["justificacion_clasificacion"]},lleva a cabo un plan con medidas aplicables tanto inmediatamente (es decir, a corto plazo),
                     como a largo plazo, Adjuntando referencias y justificaciones de por que es adecutado llevar a cabo esas acciones tanto a largo como a corto plazo""")]
    })
    objeto_pydantic=resultado["structured_response"]
    return{
        "medidas_cp":objeto_pydantic.medidas_cp,
        "medidas_lp":objeto_pydantic.medidas_lp,
        "justificacion_medidas_correctivas":objeto_pydantic.justificacion
    }

def notificacion_email(state:State):
    destinatario="minivillalba4@gmail.com"
    asunto=f"alerta de seguridad {state["severidad_alerta"]} : {state['clasificacion_alerta']}"
    cuerpo = f"""
                Hola,<br>
                Se ha completado el análisis de la siguiente alerta de seguridad.<br>
                RESUMEN DE LA ALERTA<br>
                Indicador analizado : {state['peticion']}<br>
                Tipo de indicador   : {state['tipo_peticion']}<br>
                Clasificación       : {state['clasificacion_alerta']}<br>
                Severidad           : {state['severidad_alerta']}<p> 

                JUSTIFICACIÓN DE LA CLASIFICACIÓN<br>
                {"".join(f"- {motivo}<br>" for motivo in state["justificacion_clasificacion"])}<p> 


                MEDIDAS CORRECTIVAS PROPUESTAS<br>
                Medidas a corto plazo:<br>
                {state['medidas_cp'].replace(chr(10), "<br>")}<br>
                Medidas a largo plazo:<br>
                {state['medidas_lp'].replace(chr(10), "<br>")}<br>


                Justificación de las medidas:<br>
                {"".join(f"- {motivo}<br>" for motivo in state["justificacion_medidas_correctivas"])}<p> 


                OBSERVACIONES<br>
                Este informe ha sido generado automáticamente por el sistema de análisis de incidentes.<br>
                Se recomienda revisar las medidas propuestas y proceder según los procedimientos establecidos por el equipo de seguridad.<br>
                Un saludo,
                """
    enviar = None
    for tool in gmail_tools:
        if tool.name == "send_gmail_message":
            enviar = tool
            break

    if enviar is None:
        return {"email_enviado": False, "error_email": "tool de envío no encontrada"}

    try:
        enviar.invoke({"to": [destinatario], "subject": asunto, "message": cuerpo})
        enviado, error = True, ""
    except Exception as e:
        enviado, error = False, str(e)

    return {
        "cuerpo_email": cuerpo,
        "email_enviado": enviado,
    }
