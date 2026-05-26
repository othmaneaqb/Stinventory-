import pandas as pd
import numpy as np
from typing import Optional, Tuple, Dict, Any
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error

def holt_winters_forecast(
    series: pd.Series, 
    horizon: int = 30, 
    freq: str = "D",
    seasonal_periods: int = 7,
    trend: str = "add",
    seasonal: str = "add",
    damped_trend: bool = False
) -> pd.DataFrame:
    """
    Effectue des prévisions avec le modèle Holt-Winters.
    
    Args:
        series: Série temporelle à prédire
        horizon: Nombre de périodes à prévoir
        freq: Fréquence des données ('D' pour journalier)
        seasonal_periods: Nombre de périodes saisonnières
        trend: Type de tendance ('add' ou 'mul')
        seasonal: Type de saisonnalité ('add' ou 'mul')
        damped_trend: Si True, utilise une tendance amortie
        
    Returns:
        DataFrame avec les prévisions et intervalles de confiance
    """
    try:
        # Ajustement du modèle
        model = ExponentialSmoothing(
            series,
            trend=trend,
            seasonal=seasonal,
            seasonal_periods=seasonal_periods,
            damped_trend=damped_trend
        )
        
        # Entraînement du modèle
        model_fit = model.fit()
        
        # Prévisions
        forecast = model_fit.forecast(horizon)
        
        # Création du DataFrame de sortie
        last_date = series.index[-1]
        dates = pd.date_range(
            start=last_date + pd.Timedelta(days=1),
            periods=horizon,
            freq=freq
        )
        
        # Estimation simplifiée des intervalles de confiance
        std = series.std()
        
        return pd.DataFrame({
            'date': dates,
            'forecast': forecast,
            'lower': forecast - 1.96 * std,
            'upper': forecast + 1.96 * std
        })
        
    except Exception as e:
        raise ValueError(f"Erreur lors de la prévision Holt-Winters: {str(e)}")


def random_forest_forecast(
    series: pd.Series, 
    horizon: int = 30,
    freq: str = "D",
    n_estimators: int = 100,
    max_depth: int = 10,
    test_size: float = 0.2
) -> pd.DataFrame:
    """
    Effectue des prévisions avec une forêt aléatoire.
    
    Args:
        series: Série temporelle à prédire
        horizon: Nombre de périodes à prévoir
        freq: Fréquence des données ('D' pour journalier)
        n_estimators: Nombre d'arbres dans la forêt
        max_depth: Profondeur maximale des arbres
        test_size: Proportion des données à utiliser pour la validation
        
    Returns:
        DataFrame avec les prévisions
    """
    try:
        # Création des caractéristiques
        df = pd.DataFrame({'y': series})
        
        # Ajout de caractéristiques temporelles
        df['day_of_week'] = df.index.dayofweek
        df['day_of_month'] = df.index.day
        df['month'] = df.index.month
        df['quarter'] = df.index.quarter
        df['year'] = df.index.year
        
        # Ajout de décalages (lags)
        for i in [1, 2, 3, 7, 14, 30]:
            df[f'lag_{i}'] = df['y'].shift(i)
        
        # Suppression des valeurs manquantes
        df = df.dropna()
        
        if len(df) < 30:  # Trop peu de données
            raise ValueError("Pas assez de données pour entraîner le modèle")
        
        # Séparation en caractéristiques et cible
        X = df.drop('y', axis=1)
        y = df['y']
        
        # Entraînement du modèle
        model = RandomForestRegressor(
            n_estimators=n_estimators,
            max_depth=max_depth,
            random_state=42,
            n_jobs=-1
        )
        model.fit(X, y)
        
        # Préparation des données futures
        last_date = series.index[-1]
        future_dates = pd.date_range(
            start=last_date + pd.Timedelta(days=1),
            periods=horizon,
            freq=freq
        )
        
        # Création du DataFrame pour les prévisions
        future = pd.DataFrame(index=future_dates)
        future['day_of_week'] = future.index.dayofweek
        future['day_of_month'] = future.index.day
        future['month'] = future.index.month
        future['quarter'] = future.index.quarter
        future['year'] = future.index.year
        
        # Ajout des décalages pour les prévisions (approche récursive)
        last_values = series.iloc[-30:].values  # Dernières valeurs pour les décalages
        
        for i in range(horizon):
            # Ajout des décalages
            for lag in [1, 2, 3, 7, 14, 30]:
                if i < lag:
                    future.iloc[i, future.columns.get_loc(f'lag_{lag}')] = last_values[-lag + i] if lag > i else series.iloc[-lag + i]
                else:
                    future.iloc[i, future.columns.get_loc(f'lag_{lag}')] = future.iloc[i-lag]['forecast']
            
            # Prédiction pour la période actuelle
            if i < horizon:
                future.loc[future.index[i], 'forecast'] = model.predict(future.iloc[[i]][X.columns])[0]
        
        # Estimation simplifiée des intervalles de confiance
        y_pred = model.predict(X)
        mae = mean_absolute_error(y, y_pred)
        
        future['lower'] = future['forecast'] - 1.96 * mae
        future['upper'] = future['forecast'] + 1.96 * mae
        
        return future[['forecast', 'lower', 'upper']].reset_index().rename(columns={'index': 'date'})
        
    except Exception as e:
        raise ValueError(f"Erreur lors de la prévision par forêt aléatoire: {str(e)}")


def evaluate_forecast(y_true: pd.Series, y_pred: pd.Series) -> Dict[str, float]:
    """
    Évalue les performances d'un modèle de prévision.
    
    Args:
        y_true: Valeurs réelles
        y_pred: Valeurs prédites
        
    Returns:
        Dictionnaire des métriques d'évaluation
    """
    return {
        'MAE': mean_absolute_error(y_true, y_pred),
        'RMSE': np.sqrt(mean_squared_error(y_true, y_pred)),
        'MAPE': np.mean(np.abs((y_true - y_pred) / y_true)) * 100
    }