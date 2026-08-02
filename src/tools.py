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


search_tool=TavilySearch(
    max_results=3,
    tavily_api_key=settings.tavily_api_key
)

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
    Analyzes URLS,IPS and Hashes using the VirusTotal API

    Args:
        request: url,ip or hash to analyze ("https://www.google.com/")
        request_type: Type of request ("url" , "ip" , "hash"...)

    Returns:
        Result of the VirusTotal analysis
    """
    try:
        with vt.Client(settings.virus_total_api_key) as client:
            if request_type =="url":
                url_id=vt.url_id(request)
                analysis=client.get_object(f"/urls/{url_id}")
            elif request_type=="ip":
                analysis=client.get_object(f"/ip_addresses/{request}")
            elif request_type=="hash":
                analysis=client.get_object(f"/files/{request}")
            else:
                return f"Unsupported type {request_type}"

            stats=analysis.get("last_analysis_stats",{})
            malicious=stats.get("malicious",0)
            suspicious=stats.get("suspicious",0)
            harmless = stats.get("harmless", 0)
            undetected = stats.get("undetected", 0)
            total=sum(stats.values())

            if malicious > 5:
                verdict = "MALICIOUS"
            elif malicious > 0 or suspicious > 0:
                verdict = "SUSPICIOUS"
            else:
                verdict = "CLEAN"

            return f"""VIRUSTOTAL ANALYSIS:
            Request: {request}
            Malicious detections: {malicious}/{total} , Suspicious detections: {suspicious}/{total}
            Harmless: {harmless}/{total}, Undetected: {undetected}/{total}
            Classification:{verdict}
            Analysis: Analysis performed {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
            """
    except Exception as e:
        return f"VirusTotal error {str(e)}"



