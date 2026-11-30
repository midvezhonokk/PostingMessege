import os


class SettingsError(RuntimeError):
    """Понятная ошибка при отсутствии/некорректности env-переменной."""


def _require(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise SettingsError(
            f"Переменная окружения {name} не задана. "
            f"Установите её в панели хостинга (Environment Variables)."
        )
    return value


class Settings:
    """Настройки из переменных окружения. Без внешних зависимостей."""

    def __init__(self) -> None:
        self.bot_token: str = _require("BOT_TOKEN")
        if ":" not in self.bot_token or len(self.bot_token.split(":", 1)) != 2:
            raise SettingsError(
                "BOT_TOKEN должен быть в формате '123456:ABC-DEF...'"
            )

        self.channel_id: str = _require("CHANNEL_ID")
        if not self.channel_id.startswith("@"):
            try:
                int(self.channel_id)
            except ValueError:
                raise SettingsError(
                    "CHANNEL_ID должен быть @username или числовым ID "
                    "(например, -1001234567890)"
                )

        admin_raw = _require("ADMIN_ID")
        try:
            self.admin_id: int = int(admin_raw)
        except ValueError:
            raise SettingsError("ADMIN_ID должен быть целым числом")


settings = Settings()
