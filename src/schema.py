from typing import Literal

from pydantic import BaseModel, Field


Classification = Literal["Legitimate", "Malicious"]
IOCType = Literal["ip", "url", "hash"]


class IOCRequest(BaseModel):
    request: str = Field(
        description=(
            "Specific IOC to analyze, for example an IP address, "
            "URL or SHA-256 hash."
        )
    )

    request_type: IOCType = Field(
        description="Type of IOC: 'ip', 'url' or 'hash'."
    )


class AnalyzeRequest(IOCRequest):
    recipient: str | None = Field(
        default=None,
        description=(
            "Email address to notify. Falls back to SOC_RECIPIENT_EMAIL "
            "when empty."
        ),
    )


class VirusTotalEvidence(IOCRequest):
    malicious: int = Field(
        description=(
            "Number of VirusTotal engines that classified "
            "the IOC as malicious."
        )
    )

    suspicious: int = Field(
        description=(
            "Number of VirusTotal engines that classified "
            "the IOC as suspicious."
        )
    )

    harmless: int = Field(
        description=(
            "Number of VirusTotal engines that classified "
            "the IOC as harmless."
        )
    )

    undetected: int = Field(
        description=(
            "Number of VirusTotal engines that did not detect the IOC."
        )
    )

    total: int = Field(
        description=(
            "Total number of VirusTotal engines represented "
            "in the analysis."
        )
    )


class AlertAnalysis(BaseModel):
    alert_classification: Classification = Field(
        description=(
            "Binary triage verdict based exclusively on "
            "VirusTotal evidence."
        )
    )

    virus_total_evidence: VirusTotalEvidence = Field(
        description=(
            "Exact VirusTotal evidence used to establish "
            "the classification."
        )
    )


class WebSearchEvidence(BaseModel):
    title: str | None = Field(
        default=None,
        description="Title of the retrieved source.",
    )

    url: str | None = Field(
        default=None,
        description="URL of the retrieved source.",
    )

    content: str | None = Field(
        default=None,
        description="Relevant content retrieved from the source.",
    )


class AlertTreatment(BaseModel):
    short_term_measures: str = Field(
        description=(
            "Immediate actions appropriate to the IOC and its "
            "previously established classification."
        )
    )

    long_term_measures: str = Field(
        description=(
            "Long-term prevention, hardening, detection or "
            "monitoring actions appropriate to the IOC."
        )
    )

    web_search_evidence: list[WebSearchEvidence] = Field(
        default_factory=list,
        description=(
            "Exact web evidence used to support the short-term "
            "and long-term measures."
        ),
    )


class AnalysisResponse(BaseModel):
    analysis: AlertAnalysis = Field(
        description=(
            "VirusTotal-based classification and the exact evidence "
            "used to establish it."
        )
    )

    treatment: AlertTreatment = Field(
        description=(
            "Recommended short-term and long-term measures together "
            "with their supporting web evidence."
        )
    )






class GradeGroundedness(BaseModel):
    is_grounded: bool = Field(
        ...,
        description=(
            "True if the output is grounded in and supported "
            "by the provided evidence, False otherwise."
        ),
    )

