from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Все настройки — только из переменных окружения.
    Файл .env НЕ читается: на хостинге переменные задаются в панели управления.
    Для локальной разработки используйте:
        export BOT_TOKEN=...
        export CHANNEL_ID=...
        export ADMIN_ID=...
    """

    model_config = SettingsConfigDict(
        # env_file намеренно убран
        case_sensitive=False,
        extra="ignore",  # лишние env-переменные не ломают приложение
    )

    bot_token: str = Field(..., description="Токен бота из BotFather")
    channel_id: str = Field(..., description="ID канала или @username")
    admin_id: int = Field(..., description="Telegram ID администратора")

    @field_validator("bot_token")
    @classmethod
    def validate_token(cls, v: str) -> str:
        if ":" not in v or len(v.split(":", 1)) != 2:
            raise ValueError("BOT_TOKEN должен быть в формате '123456:ABC-DEF...'")
        return v

    @field_validator("channel_id")
    @classmethod
    def validate_channel(cls, v: str) -> str:
        if v.startswith("@"):
            return v
        try:
            int(v)
        except ValueError:
            raise ValueError(
                "CHANNEL_ID должен быть @username или числовым ID (например, -1001234567890)"
            )
        return v


settings = Settings()
