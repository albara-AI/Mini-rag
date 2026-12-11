"""ASGI entry point: `uvicorn main:app` loads the app built by create_app()."""
from app.AppFactory import create_app

app = create_app()
