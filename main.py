"""ASGI entry point: `uvicorn main:app` loads the app built by create_app()."""
from app.app_factory import create_app

app = create_app()
