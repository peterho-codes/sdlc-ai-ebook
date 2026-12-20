"""Vercel serverless entrypoint exposing the FastAPI ASGI app."""

from waitlist_app.api.app import create_app

app = create_app()
