from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "mysql+pymysql://kindcircle:change-me@localhost:3306/kindcircle"
    # No default: signing tokens with a secret from a public repo would let anyone forge them.
    jwt_secret: str = ""
    frontend_origin: str = "http://localhost:5173"


settings = Settings()
