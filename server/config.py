import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    DATA_DIR = os.path.join(BASE_DIR, "data")
    UPLOAD_DIR = os.path.join(DATA_DIR, "uploads")
    VECTORSTORE_DIR = os.path.join(DATA_DIR, "vectorstore")

    # Flask
    ENV = os.getenv("FLASK_ENV", "development")
    DEBUG = ENV == "development"
