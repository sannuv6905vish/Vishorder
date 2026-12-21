from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    bot_token: str = ""
    mini_app_url: str = "http://localhost:8000"
    bot_api_url: str = "http://localhost:8000"
    database_url: str = "sqlite:///./manager.db"
    admin_telegram_ids: str = ""
    dev_auth_bypass: bool = True

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def admin_ids(self) -> set[int]:
        return {int(x.strip()) for x in self.admin_telegram_ids.split(",") if x.strip()}

settings = Settings()
