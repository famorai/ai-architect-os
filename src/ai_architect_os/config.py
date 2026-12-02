from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    app_env: str = "development"
    app_name: str = "ai-architect-os"
    log_level: str = "INFO"
    llm_provider: str = "mock"
    llm_model: str = ""
    llm_api_key: str = ""
    llm_base_url: str = ""
    llm_timeout_seconds: int = 60
    llm_max_retries: int = 2
    autonomy_level: int = 0
    allow_external_tools: bool = False
    allow_production_actions: bool = False
    max_tool_calls_per_mission: int = 5
    require_human_approval_for_deploy: bool = True

settings = Settings()
