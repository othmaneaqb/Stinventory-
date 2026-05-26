import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import Optional, Dict, Any

def render_hero_section():
    """Affiche la section héro de la page d'accueil"""
    st.markdown("""
    <div style="text-align: center; padding: 2rem 0;">
        <h1 style="font-size: 2.5rem; color: #4f46e5;">Bienvenue sur VentesPRO</h1>
        <p style="font-size: 1.2rem; color: #6b7280;">
            Votre solution tout-en-un pour la gestion des ventes et l'analyse prédictive
        </p>
    </div>
    """, unsafe_allow_html=True)

def render_features():
    """Affiche les fonctionnalités clés"""
    st.markdown("### 🚀 Fonctionnalités Principales")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div style="background: #f9fafb; padding: 1.5rem; border-radius: 10px; height: 100%;">
            <h3>📊 Tableaux de Bord</h3>
            <p>Visualisez vos données avec des graphiques interactifs et des indicateurs clés.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="background: #f9fafb; padding: 1.5rem; border-radius: 10px; height: 100%;">
            <h3>📈 Analyse Prédictive</h3>
            <p>Prévisions de ventes et détection des tendances avec l'IA.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div style="background: #f9fafb; padding: 1.5rem; border-radius: 10px; height: 100%;">
            <h3>🔔 Alertes Intelligentes</h3>
            <p>Soyez averti des événements importants en temps réel.</p>
        </div>
        """, unsafe_allow_html=True)

def render_quick_stats(df: pd.DataFrame):
    """Affiche les statistiques rapides"""
    if df is None or df.empty:
        return
    
    st.markdown("### 📊 Aperçu des Données")
    
    # Détection des colonnes numériques
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
    
    if not numeric_cols:
        st.warning("Aucune colonne numérique trouvée dans les données.")
        return
    
    # Calcul des statistiques
    total_sales = df[numeric_cols[0]].sum()
    avg_sale = df[numeric_cols[0]].mean()
    max_sale = df[numeric_cols[0]].max()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Ventes Totales", f"{total_sales:,.2f} €")
    with col2:
        st.metric("Moyenne des Ventes", f"{avg_sale:,.2f} €")
    with col3:
        st.metric("Vente Maximale", f"{max_sale:,.2f} €")

def render_data_sample(df: pd.DataFrame, n_rows: int = 5):
    """Affiche un échantillon des données"""
    if df is None or df.empty:
        return
    
    st.markdown("### 📋 Aperçu des Données")
    st.dataframe(df.head(n_rows), use_container_width=True)

def render_home_page(df: Optional[pd.DataFrame] = None):
    """Affiche la page d'accueil"""
    render_hero_section()
    st.markdown("---")
    render_features()
    
    if df is not None and not df.empty:
        st.markdown("---")
        render_quick_stats(df)
        st.markdown("---")
        render_data_sample(df)
    else:
        st.info("ℹ️ Chargez un fichier de données pour commencer l'analyse.")
