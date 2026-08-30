from functools import lru_cache
from pathlib import Path
from dotenv import load_dotenv
from pydantic import Field
from langchain.chat_models import init_chat_model
from pydantic_settings import BaseSettings, SettingsConfigDict
from langchain_google_genai import ChatGoogleGenerativeAI
from src.schema import GradeGroundedness
# langsmith y el tracing leen os.environ, no el objeto Settings
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

class Settings(BaseSettings):
    gemini_api_key: str = Field(..., alias="GEMINI_API_KEY")
    tavily_api_key: str = Field(..., alias="TAVILY_API_KEY")
    virus_total_api_key: str = Field(..., alias="VIRUS_TOTAL_API_KEY")
    gmail_client_id: str = Field(..., alias="GMAIL_CLIENT_ID")
    gmail_client_secret: str = Field(..., alias="GMAIL_CLIENT_SECRET")
    gmail_refresh_token: str = Field(..., alias="GMAIL_REFRESH_TOKEN")
    gmail_token_url:str=Field(...,alias="GMAIL_TOKEN_URL")
    gmail_scope:str=Field(...,alias="GMAIL_SCOPE")
    langsmith_api_key:str=Field(...,alias="LANGSMITH_API_KEY")
    langsmith_endpoint:str=Field(...,alias="LANGSMITH_ENDPOINT")
    langsmith_project:str=Field(...,alias="LANGSMITH_PROJECT")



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

grader_llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0,
    google_api_key=settings.gemini_api_key,
    vertexai=False,
).with_structured_output(
    GradeGroundedness,
    method="json_schema",
)

ROOT = Path(__file__).resolve().parent.parent


SOC_RECIPIENT_EMAIL="minivillalba4@gmail.com"
SOC_EMAIL_SENDER="minivillalba4@gmail.com"

DATASET_NAME = "soc-multiagent-golden-v7"
DESCRIPTION="soc golden dataset"



