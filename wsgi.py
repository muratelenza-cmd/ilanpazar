"""WSGI giriş noktası: `flask --app wsgi run` veya bir WSGI sunucusu için."""
from app import create_app

app = create_app()
