from pathlib import Path
from pydantic_config import SettingsModel, SettingsConfig

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(SettingsModel):
    DB_TYPE: str = "sqlite"

    DB_HOST: str | None = None
    DB_PORT: int | None = None
    DB_USER: str | None = None
    DB_PASS: str | None = None
    DB_NAME: str

    @property
    def DATABASE_URL(self) -> str:
        if self.DB_TYPE == "sqlite":
            return f"sqlite+aiosqlite:///./{self.DB_NAME}"

        return (
            f"postgresql+asyncpg://"
            f"{self.DB_USER}:{self.DB_PASS}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )

    model_config = SettingsConfig(
        env_file=BASE_DIR / ".env"
    )


settings = Settings()
