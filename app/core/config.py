from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL_ASYNC: str
    DATABASE_URL_SYNC: str

    JWT_SECRET: str = "change_me"
    JWT_ALG: str = "HS256"
    JWT_EXPIRE_MIN: int = 60

    CELERY_BROKER_URL: str
    CELERY_RESULT_BACKEND: str

settings = Settings()
