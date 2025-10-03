from pydantic import SecretStr
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SECRET_KEY: SecretStr = "hello"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_TIME: int = 30
    DB_NAME:str
    DB_USER:str
    DB_PASSWORD:SecretStr
    DB_HOST:str
    # DATABASE_URL:str=None

    @property
    def DATABASE_URL(self) -> str:
        """Computed property for the database URL."""
        return f"postgresql://{self.DB_USER}:{self.DB_PASSWORD.get_secret_value()}@{self.DB_HOST}/{self.DB_NAME}"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
