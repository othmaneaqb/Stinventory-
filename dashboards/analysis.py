import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from typing import Optional, Dict, Any, List
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import warnings
warnings.filterwarnings('ignore')

def render_correlation_analysis(df: pd.DataFrame, target_col: str):
    """Affiche l'analyse de corrélation"""
    if df is None or df.empty or target_col not in df.columns:
        return None
    
    # Sélection des colonnes numériques
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
    
    if len(numeric_cols) < 2:
        st.warning("Pas assez de colonnes numériques pour l'analyse de corrélation.")
        return
    
    # Matrice de corrélation
    corr_matrix = df[numeric_cols].corr()
    
    # Création du heatmap
    fig = px.imshow(
        corr_matrix,
        text_auto=True,
        aspect="auto",
        color_continuous_scale='RdBu',
        zmin=-1,
        zmax=1
    )
    
    # Mise en forme du graphique
    fig.update_layout(
        title='Matrice de Corrélation',
        xaxis_title='Variables',
        yaxis_title='Variables',
        width=800,
        height=700
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Affichage des corrélations avec la variable cible
    if target_col in corr_matrix.columns:
        st.subheader("Corrélations avec la Variable Cible")
        target_corr = corr_matrix[target_col].sort_values(ascending=False)
        target_corr = target_corr[target_corr.index != target_col]  # Exclure l'auto-corrélation
        
        fig_bar = px.bar(
            x=target_corr.values,
            y=target_corr.index,
            orientation='h',
            title=f'Corrélation avec {target_col}',
            labels={'x': 'Coefficient de Corrélation', 'y': 'Variable'}
        )
        
        fig_bar.update_layout(
            xaxis_range=[-1, 1],
            yaxis={'categoryorder': 'total ascending'},
            height=400
        )
        
        st.plotly_chart(fig_bar, use_container_width=True)

def render_regression_analysis(df: pd.DataFrame, target_col: str, feature_cols: List[str]):
    """Affiche l'analyse de régression linéaire"""
    if df is None or df.empty or target_col not in df.columns or not feature_cols:
        return None
    
    # Vérification des colonnes
    missing_cols = [col for col in feature_cols if col not in df.columns]
    if missing_cols:
        st.warning(f"Colonnes manquantes : {', '.join(missing_cols)}")
        return
    
    # Préparation des données
    X = df[feature_cols]
    y = df[target_col]
    
    # Séparation des données
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Normalisation des données
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Entraînement du modèle
    model = LinearRegression()
    model.fit(X_train_scaled, y_train)
    
    # Prédictions
    y_pred = model.predict(X_test_scaled)
    
    # Métriques d'évaluation
    mae = mean_absolute_error(y_test, y_pred)
    mse = mean_squared_error(y_test, y_pred)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_test, y_pred)
    
    # Affichage des résultats
    st.subheader("Résultats de la Régression Linéaire")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("MAE", f"{mae:.2f}")
    with col2:
        st.metric("MSE", f"{mse:.2f}")
    with col3:
        st.metric("RMSE", f"{rmse:.2f}")
    with col4:
        st.metric("R²", f"{r2:.4f}")
    
    # Coefficients du modèle
    st.subheader("Coefficients du Modèle")
    coef_df = pd.DataFrame({
        'Variable': feature_cols,
        'Coefficient': model.coef_,
        'Importance Absolue': np.abs(model.coef_)
    }).sort_values('Importance Absolue', ascending=False)
    
    st.dataframe(coef_df, use_container_width=True)
    
    # Graphique des prédictions vs valeurs réelles
    fig = go.Figure()
    
    # Ligne de référence (y=x)
    min_val = min(y_test.min(), y_pred.min())
    max_val = max(y_test.max(), y_pred.max())
    fig.add_trace(go.Scatter(
        x=[min_val, max_val],
        y=[min_val, max_val],
        mode='lines',
        line=dict(color='red', dash='dash'),
        name='Ligne de référence (y=x)'
    ))
    
    # Points de données
    fig.add_trace(go.Scatter(
        x=y_test,
        y=y_pred,
        mode='markers',
        name='Prédictions',
        marker=dict(color='#4f46e5', size=8, opacity=0.7)
    ))
    
    # Mise en forme du graphique
    fig.update_layout(
        title='Prédictions vs Valeurs Réelles',
        xaxis_title='Valeurs Réelles',
        yaxis_title='Prédictions',
        showlegend=True,
        height=500
    )
    
    st.plotly_chart(fig, use_container_width=True)

def render_time_series_analysis(df: pd.DataFrame, date_col: str, value_col: str):
    """Affiche l'analyse de séries temporelles"""
    if df is None or df.empty or date_col not in df.columns or value_col not in df.columns:
        return None
    
    # Copie du DataFrame pour éviter les modifications
    df_ts = df.copy()
    
    # Conversion de la colonne de date si nécessaire
    if not pd.api.types.is_datetime64_any_dtype(df_ts[date_col]):
        df_ts[date_col] = pd.to_datetime(df_ts[date_col])
    
    # Agrégation par date
    df_agg = df_ts.groupby(date_col)[value_col].sum().reset_index()
    
    # Calcul des composantes de la série temporelle
    df_ts_analysis = df_agg.set_index(date_col)
    df_ts_analysis['rolling_7'] = df_ts_analysis[value_col].rolling(window=7).mean()
    df_ts_analysis['rolling_30'] = df_ts_analysis[value_col].rolling(window=30).mean()
    
    # Tendance linéaire
    X = np.arange(len(df_ts_analysis)).reshape(-1, 1)
    y = df_ts_analysis[value_col].values
    model = LinearRegression().fit(X, y)
    df_ts_analysis['trend'] = model.predict(X)
    
    # Affichage des composantes
    st.subheader("Composantes de la Série Temporelle")
    
    fig = go.Figure()
    
    # Série originale
    fig.add_trace(go.Scatter(
        x=df_ts_analysis.index,
        y=df_ts_analysis[value_col],
        mode='lines',
        name='Ventes',
        line=dict(color='#4f46e5', width=1)
    ))
    
    # Moyenne mobile 7 jours
    fig.add_trace(go.Scatter(
        x=df_ts_analysis.index,
        y=df_ts_analysis['rolling_7'],
        mode='lines',
        name='Moyenne Mobile (7j)',
        line=dict(color='#f59e0b', width=2)
    ))
    
    # Tendance
    fig.add_trace(go.Scatter(
        x=df_ts_analysis.index,
        y=df_ts_analysis['trend'],
        mode='lines',
        name='Tendance',
        line=dict(color='#ef4444', width=2, dash='dash')
    ))
    
    # Mise en forme du graphique
    fig.update_layout(
        title='Analyse de la Série Temporelle',
        xaxis_title='Date',
        yaxis_title='Ventes',
        hovermode='x',
        showlegend=True,
        height=500
    )
    
    st.plotly_chart(fig, use_container_width=True)

def render_analysis_page(df: pd.DataFrame, date_col: str, value_col: str, feature_cols: List[str] = None):
    """Affiche la page d'analyse avancée"""
    if df is None or df.empty:
        st.warning("Aucune donnée à analyser. Veuillez charger un fichier de données.")
        return
    
    # Onglets d'analyse
    tab1, tab2, tab3 = st.tabs([
        "Analyse de Corrélation",
        "Régression Linéaire",
        "Séries Temporelles"
    ])
    
    with tab1:
        st.header("Analyse de Corrélation")
        render_correlation_analysis(df, value_col)
    
    with tab2:
        st.header("Régression Linéaire")
        if feature_cols:
            render_regression_analysis(df, value_col, feature_cols)
        else:
            st.warning("Aucune variable explicative sélectionnée.")
    
    with tab3:
        st.header("Analyse des Séries Temporelles")
        if date_col:
            render_time_series_analysis(df, date_col, value_col)
        else:
            st.warning("Aucune colonne de date sélectionnée.")
