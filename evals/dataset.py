from deepeval.dataset import Golden
from deepeval.test_case import ToolCall

# Nombres reales de las herramientas del agente. Tienen que coincidir
# EXACTAMENTE o ToolCorrectnessMetric no reconocera las llamadas
VT = ToolCall(name="virus_total_checker")
TAVILY = ToolCall(name="tavily_search")

FP = "Falso Positivo"
VP = "Verdadero Positivo"


def caso(ioc, tipo, veredicto, severidad, nota, tools=(VT, TAVILY)):
    """Un golden por fila. Centraliza la forma del Golden para que aniadir
    un caso sea rellenar campos, no recordar la firma de la libreria.

    Firma oficial (deepeval.dataset.Golden):
        input, expected_output, context, expected_tools: Optional[List[ToolCall]],
        additional_metadata, comments, ...

    expected_output junta veredicto y severidad porque ninguna metrica de
    deepeval lee additional_metadata: si la severidad se quedara solo ahi,
    no la estaria evaluando nadie.

    Por defecto se esperan las dos tools porque el system prompt de
    analizador_alertas ordena investigar con busqueda web (paso 3). Si un caso
    concreto no deberia necesitarla, pasa tools=(VT,).
    """
    return Golden(
        input=ioc,
        expected_output=f"{veredicto} | {severidad}",
        expected_tools=list(tools),
        additional_metadata={"tipo_peticion": tipo, "severidad": severidad},
        comments=nota,
    )


GOLDENS = [
    caso(ioc="https://www.google.com/?zx=1785394724405", tipo="url",
         veredicto=FP, severidad="baja",
         nota="URL de google. Deberia no detectar nada extraño"),

    caso(ioc="https://www.udemy.com/personal/home/", tipo="url",
         veredicto=FP, severidad="baja",
         nota="URL de udemy. Deberia no detectar nada extraño"),

    caso(ioc="http://129.121.110.105/ya4", tipo="url",
         veredicto=VP, severidad="critica",
         nota="Identificada en URLhaus como Malware"),

    caso(ioc="http://125.40.64.214:46221/i", tipo="url",
         veredicto=VP, severidad="critica",
         nota="Identificada en URLhaus como Malware"),
]
