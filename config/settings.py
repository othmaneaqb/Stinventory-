import os

# Configuration de l'application
APP_NAME = "VentesPRO"
SUPPORT_EMAIL = "simohamedhadi05@gmail.com"
SUPPORT_PHONE = "+212 766052983"

# Configuration SMTP
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USERNAME = os.getenv("SMTP_USERNAME", SUPPORT_EMAIL)
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "jmoycgjedfqwulkg")

# Chemins des fichiers
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
PROCESSED_DIR = os.path.join(DATA_DIR, 'processed')
RAW_DIR = os.path.join(DATA_DIR, 'raw')

# Configuration des thèmes
THEME_CONFIG = {
    "primary_color": "#6366f1",
    "secondary_color": "#8b5cf6",
    "success_color": "#10b981",
    "warning_color": "#f59e0b",
    "danger_color": "#ef4444",
    "font_family": "'Poppins', sans-serif"
}

# Paramètres par défaut
DEFAULT_DATE_FORMAT = "%d/%m/%Y"
DEFAULT_DATETIME_FORMAT = "%d/%m/%Y %H:%M"

# Configuration des modèles de prévision
FORECAST_MODELS = [
    "Holt-Winters",
    "Régression Linéaire",
    "Forêt Aléatoire",
    "XGBoost",
    "Auto (Comparaison)"
]