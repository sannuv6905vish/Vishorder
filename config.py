
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    bot_token: str = ""

    mini_app_url: str = "http://localhost:8000"
    bot_api_url: str = "http://localhost:8000"

    database_url: str = "sqlite:///./manager.db"

    admin_telegram_ids: str = ""

    # Must remain disabled in production
    dev_auth_bypass: bool = False

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

    @property
    def admin_ids(self) -> set[int]:
        result = set()

        for value in self.admin_telegram_ids.split(","):
            value = value.strip()

            if value.isdigit():
                result.add(int(value))

        return result


settings = Settings()
