import os
import vt
from langchain.tools import tool
from langchain_tavily import TavilySearch
from langchain_google_community import GmailToolkit
from langchain_google_community.gmail.utils import (
    build_resource_service,
    get_gmail_credentials,
)
from datetime import datetime
from config import settings

# TavilySearch lee la key de la variable de entorno; el .env lo carga pydantic-settings
# en 'settings', pero no lo exporta al entorno del proceso.
os.environ.setdefault("TAVILY_API_KEY", settings.tavily_api_key)

search_tool=TavilySearch(
    max_results=3
)

# Ojo: 'client_sercret_file' esta asi escrito en langchain_google_community. No es un typo
# nuestro, es el nombre real del parametro en la libreria.
creds=get_gmail_credentials(
    token_file=settings.gmail_token,
    client_sercret_file=settings.google_credentials,
    scopes=["https://mail.google.com/"]
)

gmail_toolkit=GmailToolkit(
    api_resource=build_resource_service(credentials=creds)
)
gmail_tools=gmail_toolkit.get_tools()


@tool
def virus_total_checker(request:str,
                        request_type:str)->str:
    """
    Analiza URLS,IPS y Hashes usando la API de VirusTotal

    Args:
        request: url,ip o hash a analizar ("https://www.google.com/")
        request_type: Tipo de request ("url" , "ip" , "hash"...)
    
    Returns:
        Resultado del analisis de VirusTotal
    """
    try:
        with vt.Client(settings.virus_total_api_key) as client:
            if request_type =="url":
                url_id=vt.url_id(request)
                analysis=client.get_object(f"/urls/{url_id}")
            elif request_type=="ip":
                analysis=client.get_object(f"/ip-addresses/{request}")
            elif request_type=="hash":
                analysis=client.get_object(f"/files/{request}")
            else:
                return f"Tipo no soportado {request_type}"

            stats=analysis.get("last_analysis_stats",{})
            malicious=stats.get("malicious",0)
            suspicious=stats.get("suspicious",0)
            inofensivos = stats.get("harmless", 0)
            sin_detectar = stats.get("undetected", 0)
            total=sum(stats.values())

            if malicious > 5:
                veredicto = "MALICIOSO"
            elif malicious > 0 or suspicious > 0:
                veredicto = "SOSPECHOSO"
            else:
                veredicto = "LIMPIO"

            return f"""ANÁLISIS VIRUSTOTAL:
            Peticion: {request}
            Detecciones maliciosas: {malicious}/{total} , Detecciones sospechosas: {suspicious}/{total}
            Inofensivas: {inofensivos}/{total}, Sin detectar: {sin_detectar}/{total}
            Clasificacion:{veredicto}
            Análisis: Analisis realizado {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
            """
    except Exception as e:
        return f"Error VirusTotal {str(e)}"



