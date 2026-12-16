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

    # JWT 配置
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60

    # 人脸识别配置
    FACE_MATCH_THRESHOLD: float = 0.45     # 0.40,98.9% ; 0.45,100.0% ; 0.50,100.0%
    FACE_MAX_SAMPLES: int = 10             # 每人最多样本数
    FACE_MAX_IMAGE_BYTES: int = 5 * 1024 * 1024   # 上传上限 5MB



    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
settings = Settings()
