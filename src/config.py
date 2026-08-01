from functools import lru_cache
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from langchain_google_genai import ChatGoogleGenerativeAI

class Settings(BaseSettings):
    gemini_api_key: str = Field(..., alias="GEMINI_API_KEY")
    tavily_api_key: str = Field(..., alias="TAVILY_API_KEY")
    virus_total_api_key: str = Field(..., alias="VIRUS_TOTAL_API_KEY")
    google_credentials: str = Field(..., alias="GOOGLE_APPLICATION_CREDENTIALS")
    gmail_token: str = Field(..., alias="GMAIL_TOKEN")
    receptor_email: str = Field(..., alias="SOC_RECEPTOR_EMAIL")
    email_sender: str = Field(..., alias="SOC_EMAIL_SENDER")
    soc_cache_mode: str = Field("replay", alias="SOC_CACHE_MODE")


    model_config = SettingsConfigDict(env_file=Path(__file__).resolve().parent.parent/".env", 
                                      extra="ignore")



@lru_cache(maxsize=1)
def get_settings():
    return Settings()

settings=get_settings()


llm=ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0,
    google_api_key=settings.gemini_api_key)

RAIZ = Path(__file__).resolve().parent.parent







