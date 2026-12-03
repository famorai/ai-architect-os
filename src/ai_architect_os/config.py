from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    app_env: str = "development"
    app_name: str = "ai-architect-os"
    log_level: str = "INFO"
    llm_model_alias: str = "default"
    llm_fallback_alias: str = ""
    llm_registry_path: str = "config/models.yaml"
    llm_temperature: float = 0.2
    llm_max_output_tokens: int = 2048
    autonomy_level: int = 0
    allow_external_tools: bool = False
    allow_production_actions: bool = False
    require_human_approval_for_deploy: bool = True


settings = Settings()
