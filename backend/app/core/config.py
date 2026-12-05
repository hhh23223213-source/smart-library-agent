from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # 项目名称
    APP_NAME: str = "smart-library-api"

    # MySQL 配置
    MYSQL_HOST: str = "127.0.0.1"
    MYSQL_PORT: int = 3306
    MYSQL_USER: str = "library_user"
    MYSQL_PASSWORD: str
    MYSQL_DATABASE: str = "smart_library"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
settings = Settings()
