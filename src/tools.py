from typing import Literal

import vt
from google.oauth2.credentials import Credentials
from langchain.tools import tool
from langchain_google_community import GmailToolkit
from langchain_google_community.gmail.utils import build_resource_service
from langchain_tavily import TavilySearch

from .config import settings
from .schema import IOCRequest, ioc

search_tool=TavilySearch(
    max_results=3,
    tavily_api_key=settings.tavily_api_key
)

creds=Credentials(
    token=None,
    refresh_token=settings.gmail_refresh_token,
    client_id=settings.gmail_client_id,
    client_secret=settings.gmail_client_secret,
    token_uri=settings.gmail_token_url,
    scopes=[settings.gmail_scope],
)
gmail_toolkit=GmailToolkit(
    api_resource=build_resource_service(credentials=creds)
)
gmail_tools=gmail_toolkit.get_tools()


@tool(args_schema=IOCRequest)
def virus_total_checker(
    request: str,
    request_type: Literal["ip", "url", "hash"],
) -> dict:
    """Analyzes URLs, IPs and hashes using the VirusTotal API."""
    with vt.Client(settings.virus_total_api_key) as client:
        try:
            if request_type == "url":
                analysis = client.get_object(f"/urls/{vt.url_id(request)}")
            elif request_type == "ip":
                analysis = client.get_object(f"/ip_addresses/{request}")
            else:
                analysis = client.get_object(f"/files/{request}")
        except vt.error.APIError as e:
            if e.code != "NotFoundError":
                raise
            if request_type != "url":
                return {
                    "request": request,
                    "request_type": request_type,
                    "error": "Not present in VirusTotal, no verdict available.",
                }
            # VirusTotal has never seen this URL: submit it and read the fresh verdict
            client.scan_url(request, wait_for_completion=True)
            analysis = client.get_object(f"/urls/{vt.url_id(request)}")

        stats = analysis.get("last_analysis_stats", {})
  
        malicious = stats.get("malicious", 0)
        suspicious = stats.get("suspicious", 0)
        harmless = stats.get("harmless", 0)
        undetected = stats.get("undetected", 0)

        result = ioc(
            request=request,
            request_type=request_type,
            malicious=malicious,
            suspicious=suspicious,
            harmless=harmless,
            undetected=undetected,
            total=malicious + suspicious + harmless + undetected,
        )

        return result.model_dump()

