from typing import Literal
from pydantic import BaseModel,Field

class IOCRequest(BaseModel):
    request: str = Field(description="The specific IOC that was analyzed, exactly as it was sent to VirusTotal (for example '8.8.8.8', 'https://example.com' or a SHA-256 hash)")
    request_type: Literal['ip', 'url', 'hash'] = Field(description="Type of the analyzed IOC: 'ip', 'url' or 'hash'")


class ioc(IOCRequest):
    malicious: int = Field(description="Number of VirusTotal antivirus engines that flagged the IOC as malicious")
    suspicious: int = Field(description="Number of engines that flagged it as suspicious without going as far as malicious")
    harmless: int = Field(description="Number of engines that flagged it as harmless or clean")
    undetected: int = Field(description="Number of engines that did not detect anything about the IOC")
    total: int = Field(description="Total number of engines that analyzed the IOC. It must be the sum of the four previous fields")


class AlertAnalysis(BaseModel):
    alerts:list[ioc]=Field(description="One element per IOC extracted from the alert and analyzed with virus_total_checker. If an IOC could not be queried, do not include it here and mention the failure in the justification")
    alert_classification:Literal["True Positive","False Positive","True Negative","False Negative"]=Field(description="""Triage verdict, comparing what VirusTotal detected against the wider evidence from the web search:
    'True Positive': VirusTotal flagged the IOC and the wider evidence confirms a real threat.
    'False Positive': VirusTotal flagged the IOC but the wider evidence shows it is benign.
    'True Negative': VirusTotal did not flag the IOC and the wider evidence confirms it is benign.
    'False Negative': VirusTotal did not flag the IOC but the wider evidence shows it is a threat (missed detection).
    When evidence is contradictory, favour detection""")
    severity:Literal["low","medium","high","critical"]=Field(description="""Severity of the alert based on the number of malicious detections, the type of threat and its ability to spread.
    If the classification is 'False Positive' or 'True Negative' there is no real threat, so use 'low'.
    'False Negative' is a real threat despite the lack of detections: rate it on the threat itself, never 'low' by default""")
    justification:list[str]=Field(description="""List the reasons that led this alert to be given its classification, with the severity level it has,
    attaching the VirusTotal and Tavily references that led you to that reasoning""")


class AlertTreatment(BaseModel):
    short_term_measures:str=Field(description="Containment measures the security team can apply immediately (blocks, host isolation, credential revocation). They must be actionable and specific, not generic")
    long_term_measures:str=Field(description="Long-term hardening measures to prevent the threat from happening again (architecture changes, policies, hardening, training). Clearly distinguish them from the immediate containment ones")
    justification:list[str]=Field(description="""List the reasons why the long-term and short-term corrective actions you proposed are going to be carried out,
    also attaching the reference to the TavilySearch web search to support your reasoning""")


class AlertNotification(BaseModel):
    recipient:str=Field(description="Email address the incident report was sent to")
    email_body:str=Field(description="Full content of the email exactly as it was sent, without rewriting or summarizing")


"""

"""
