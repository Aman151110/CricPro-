import os
from dotenv import load_dotenv


load_dotenv()


BASE_DIR = os.path.abspath(
    os.path.dirname(__file__)
)


class Config:

    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "cricpro-secret-key"
    )


    SQLALCHEMY_DATABASE_URI = (
        "sqlite:///"
        + os.path.join(
            BASE_DIR,
            "../database/cricpro.db"
        )
    )


    SQLALCHEMY_TRACK_MODIFICATIONS = False