from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "PIPSVILLIAN TERMINAL"
    app_env: str = "development"
    api_prefix: str = "/api/v1"
    http_timeout_seconds: float = 12.0
    fred_api_key: str | None = None
    eia_api_key: str | None = None
    bls_api_key: str | None = None
    sec_user_agent: str = "PIPSVILLIAN-Terminal contact@example.com"
    twelve_data_api_key: str | None = None
    twelve_data_public_display_license: bool = False
    twelve_data_stale_seconds: int = 120
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
