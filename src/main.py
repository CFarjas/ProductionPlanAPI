"""
Main entry point for the FastAPI application.
"""
import os
import uvicorn
from src.core.app import App

debug_mode = os.getenv("DEBUG", "False").lower() == "true"
app_version = os.getenv("APP_VERSION", "1.0.0")

app_instance = App(app_version=app_version, debug=debug_mode)
app = app_instance.create_app()

if __name__ == "__main__":
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)

