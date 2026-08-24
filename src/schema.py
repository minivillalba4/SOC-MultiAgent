from typing import Literal
from pydantic import BaseModel,Field

# Single source of truth: State (executor.py) and AlertAnalysis must never drift apart
Classification = Literal["Legitimate", "Malicious"]


class IOCRequest(BaseModel):
    request: str = Field(description="The specific IOC that was analyzed, exactly as it was sent to VirusTotal (for example '8.8.8.8', 'https://example.com' or a SHA-256 hash)")
    request_type: Literal['ip', 'url', 'hash'] = Field(description="Type of the analyzed IOC: 'ip', 'url' or 'hash'")


class ioc(IOCRequest):
    malicious: int = Field(description="Number of VirusTotal antivirus engines that flagged the IOC as malicious")
    suspicious: int = Field(description="Number of engines that flagged it as suspicious without going as far as malicious")
    harmless: int = Field(description="Number of engines that flagged it as harmless or clean")
    undetected: int = Field(description="Number of engines that did not detect anything about the IOC")
    total: int = Field(description="Total number of engines that analyzed the IOC. It must be the sum of the four previous fields")

from pydantic import BaseModel, Field


class VirusTotalEvidence(BaseModel):
    malicious: int = Field(
        description="""
        Number of security engines in VirusTotal that classify
        the analyzed IOC as malicious.
        """
    )
    suspicious: int = Field(
        description="""
        Number of security engines in VirusTotal that classify
        the analyzed IOC as suspicious.
        """
    )
    harmless: int = Field(
        description="""
        Number of security engines in VirusTotal that classify
        the analyzed IOC as harmless.
        """
    )
    undetected: int = Field(
        description="""
        Number of security engines in VirusTotal that do not detect
        the analyzed IOC as malicious, suspicious or harmless.
        """
    )
    total: int = Field(
        description="""
        Total number of VirusTotal security engines represented
        in the analysis of the IOC.
        """
    )

class AlertAnalysis(BaseModel):
    alerts:list[ioc]=Field(description="One element per IOC extracted from the alert and analyzed with virus_total_checker. If an IOC could not be queried, do not include it here and mention the failure in the justification")
    alert_classification:Classification=Field(description="""Triage verdict based only on the evidence returned by VirusTotal
        for the analyzed IOC(s)""")
    virus_total_evidence:VirusTotalEvidence = Field(
    description="""
    Exact VirusTotal evidence returned by virus_total_checker
    for the analyzed IOC and used to support the triage verdict.
    """
)
    
class WebSearchEvidence(BaseModel):
    title: str | None = None
    url: str | None = None
    content: str | None = None

class AlertTreatment(BaseModel):
    short_term_measures: str = Field(
        description="""
        Immediate actions appropriate to the IOC and its previously
        established classification. If Malicious, include appropriate
        containment or mitigation actions. If Legitimate, include closure,
        validation, documentation or routine monitoring actions and do not
        invent containment measures.
        """
    )

    long_term_measures: str = Field(
        description="""
        Long-term actions appropriate to the IOC and its previously
        established classification. If Malicious, include hardening,
        prevention and detection improvements. If Legitimate, focus on
        false-positive reduction, detection tuning and normal monitoring
        where appropriate.
        """
    )

    web_search_evidence: list[WebSearchEvidence] = Field(
    description=(
        "Exact evidence returned by Tavily/web search and used to support "
        "the proposed short-term and long-term measures, without rewriting, "
        "summarizing or inventing sources."
    )
)



class AlertNotification(BaseModel):
    recipient:str=Field(description="Email address the incident report was sent to")
    email_body:str=Field(description="Full content of the email exactly as it was sent, without rewriting or summarizing")


"""

"""
