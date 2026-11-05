"""Entrada Docker: preserva a API existente e registra as rotas de placares."""
from .main import app, engine, Match
from .score_api import create_router
from .dashboard_predictions import create_dashboard_router

app.include_router(create_router(engine, Match))
app.include_router(create_dashboard_router(engine, Match))
