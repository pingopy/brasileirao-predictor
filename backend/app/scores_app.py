"""Entrada Docker: preserva a API existente e registra a feature de placares."""
from .main import app, engine, Match
from .score_api import create_router

app.include_router(create_router(engine, Match))
