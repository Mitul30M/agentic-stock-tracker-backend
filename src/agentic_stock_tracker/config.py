from functools import lru_cache

from agents import set_tracing_export_api_key
import finnhub
from openai import AsyncOpenAI
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from dataclasses import dataclass

@dataclass(frozen=True)
class Models:
    orchestrator: str
    data: str
    analysis: str
    reporting: str

    @property
    def models(self) -> Models:
        return Models(
            orchestrator=self.orchestrator_model,
            data=self.data_model,
            analysis=self.analysis_model,
            reporting=self.reporting_model,
        )

class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        case_sensitive=False,
    )

    # Ollama
    ollama_base_url: str = Field(..., alias="OLLAMA_BASE_URL")
    ollama_api_key: str = Field(..., alias="OLLAMA_API_KEY")

    # Finnhub
    finnhub_api_key: str = Field(..., alias="FINNHUB_API_KEY")

    # OpenAI tracing export
    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")

    # Pushover
    pushover_app_token: str = Field(..., alias="PUSHOVER_APP_TOKEN")
    pushover_user_api_key: str = Field(..., alias="PUSHOVER_USER_API_KEY")

    # Models
    orchestrator_model: str = Field(..., alias="ORCHESTRATOR_MODEL")
    data_model: str = Field(..., alias="DATA_MODEL")
    analysis_model: str = Field(..., alias="ANALYSIS_MODEL")
    reporting_model: str = Field(..., alias="REPORTING_MODEL")

    @property
    def models(self) -> Models:
        """Convenient access to all configured agent models."""
        return Models(
            orchestrator=self.orchestrator_model,
            data=self.data_model,
            analysis=self.analysis_model,
            reporting=self.reporting_model,
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

if settings.openai_api_key:
    set_tracing_export_api_key(settings.openai_api_key)


ollama_client = AsyncOpenAI(
    base_url=settings.ollama_base_url,
    api_key=settings.ollama_api_key,
)

finnhub_client = finnhub.Client(
    api_key=settings.finnhub_api_key,
)