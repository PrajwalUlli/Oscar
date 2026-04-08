from os import makedirs

from pydantic_settings import BaseSettings

FOLDER = "./data"

# make sure folder exists first
makedirs(FOLDER, exist_ok=True)


class Settings(BaseSettings):
    # db file in <project>/data/mtv.db
    DATABASE_URL: str = f"sqlite:///{FOLDER}/mtv.db"


config = Settings()
