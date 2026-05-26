"""
Module d'analyse et de prévision pour l'application de gestion des stocks.

Ce module fournit des fonctionnalités d'analyse des données et de prévision des ventes.
"""

from .forecasting import (
    holt_winters_forecast,
    random_forest_forecast,
    evaluate_forecast
)

__all__ = [
    'holt_winters_forecast',
    'random_forest_forecast',
    'evaluate_forecast'
]
