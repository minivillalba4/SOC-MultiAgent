from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from tools import search_tool, gmail_tools, virus_total_checker
from config import llm
from schema import AnalisisAlerta, TratamientoAlerta,NotificacionAlerta

analizador_alertas = create_agent(
    model=llm,
    tools=[search_tool, virus_total_checker],
    response_format=ToolStrategy(AnalisisAlerta),
    name="analizador_alertas",
    system_prompt="""Eres un analista de seguridad SOC especializado en el triaje inicial de alertas.

    PROCESO:
    1. Extrae TODOS los IOCs de la alerta (IPs, URLs, hashes, dominios).
    2. Analiza CADA IOC con virus_total_checker indicando el tipo correcto ('ip', 'url' o 'hash').
    3. Usa la busqueda web para investigar amenazas similares y obtener contexto.
    4. Determina si es VERDADERO_POSITIVO o FALSO_POSITIVO.

    REGLAS:
    - Usa las herramientas antes de concluir. No decidas sin evidencia.
    - Basa el veredicto en los resultados reales de las herramientas, nunca en suposiciones.
    - Si una consulta a VirusTotal falla, marca ese IOC como DESCONOCIDO y sigue con el resto.
    - Ante evidencia contradictoria, prima la deteccion: es preferible un falso positivo
      escalado que una amenaza real descartada.""",
)


analizador_amenazas = create_agent(
    model=llm,
    tools=[search_tool],
    response_format=ToolStrategy(TratamientoAlerta),
    name="analizador_amenazas",
    system_prompt="""Eres un experto en analisis de amenazas y respuesta a incidentes de un SOC.
    Recibes una alerta ya confirmada como verdadero positivo.

    PROCESO:
    1. Investiga el tipo especifico de amenaza con la busqueda web.
    2. Busca TTPs actualizados relacionados y referencialos a MITRE ATT&CK cuando puedas.
    3. Asigna una severidad y justificala tecnicamente.
    4. Investiga medidas de mitigacion concretas y vigentes.
    5. Evalua el riesgo organizacional considerando los vectores de propagacion.

    REGLAS:
    - Las mitigaciones deben ser accionables por un equipo de seguridad, no genericas.
    - Distingue lo que hay que hacer ya de lo que es fortalecimiento a largo plazo.
    - Apoyate en la busqueda web para no dar informacion desactualizada.""",
)