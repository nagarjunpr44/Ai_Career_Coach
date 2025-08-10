import os
from flask import Flask
from .config import Config
from .routes import bp as main_bp

def create_app():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    template_dir = os.path.join(base_dir, "frontend", "templates")
    static_dir = os.path.join(base_dir, "frontend", "static")

    app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
    app.config.from_object(Config)

    # Ensure data directories exist
    os.makedirs(app.config["UPLOAD_DIR"], exist_ok=True)
    os.makedirs(app.config["VECTORSTORE_DIR"], exist_ok=True)

    # Blueprints
    app.register_blueprint(main_bp)

    return app
