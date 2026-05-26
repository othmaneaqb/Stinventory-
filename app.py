
import os
import sys
import warnings
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Import des services
from services.data_service import (
    load_data, 
    create_download_link, 
    preprocess_data,
    detect_date_column,
    detect_numeric_columns,
    detect_categorical_columns
)
from services.alert_service import setup_alerts, send_alert_email
from dashboards.visualization import (
    plot_sales_trend,
    plot_category_distribution,
    plot_forecast
)
from analytics.forecasting import (
    holt_winters_forecast,
    random_forest_forecast
)
from config import settings

# Configuration des warnings
warnings.filterwarnings('ignore')
warnings.filterwarnings('ignore', category=FutureWarning)
warnings.filterwarnings('ignore', category=UserWarning)
warnings.filterwarnings('ignore', category=DeprecationWarning)

# Configuration de la page
st.set_page_config(
    page_title=f" {settings.APP_NAME}",
    layout="wide",
    page_icon="",
    initial_sidebar_state="expanded"
)

# CSS personnalisé
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');
    
    * {
        font-family: 'Poppins', sans-serif;
    }
    
    .main {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
        padding: 2rem;
    }
    
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e293b 0%, #0f172a 100%) !important;
    }
    
    [data-testid="stSidebar"] * {
        color: #e2e8f0 !important;
    }
    
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Poppins', sans-serif !important;
        font-weight: 600 !important;
    }
    
    h1 {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-align: center;
        font-size: 2.5rem !important;
        margin-bottom: 1rem !important;
    }
    
    .stButton>button {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.5rem 1rem !important;
        font-weight: 500 !important;
        transition: all 0.3s ease !important;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
    }
</style>
""", unsafe_allow_html=True)

def main():
    """Fonction principale de l'application"""
    
    # Titre de l'application
    st.title(f" {settings.APP_NAME}")
    
    # Barre latérale
    st.sidebar.title("Paramtres")
    
    # Chargement des données
    uploaded_file = st.sidebar.file_uploader(
        " Tlcharger un fichier de donnes",
        type=["csv", "xlsx", "xls", "parquet", "txt"]
    )
    
    # Configuration des alertes
    alert_threshold, alert_email = setup_alerts()
    
    # Initialisation des variables de session
    if 'processed_data' not in st.session_state:
        st.session_state.processed_data = None
    
    # Chargement et prtraitement des données
    if uploaded_file:
        with st.spinner('Chargement et traitement des données...'):
            df = load_data(uploaded_file)
            
            if df is not None:
                # Prtraitement des données
                date_col = detect_date_column(df)
                df = preprocess_data(df, date_col)
                numeric_cols = detect_numeric_columns(df)
                cat_cols = detect_categorical_columns(df)
                
                # Sauvegarde dans la session
                st.session_state.processed_data = {
                    'df': df,
                    'date_col': date_col,
                    'numeric_cols': numeric_cols,
                    'cat_cols': cat_cols
                }
                
                # Notification
                st.sidebar.success(f" Fichier charg avec succs : {uploaded_file.name}")
                
                # Envoi d'une notification par email
                if alert_email:
                    send_alert_email(
                        alert_email,
                        "Donnes charges avec succs",
                        f"Le fichier {uploaded_file.name} a t charg avec succs dans {settings.APP_NAME}."
                    )
                    st.sidebar.success(" Notification envoye !")
    
    # Affichage des onglets si des données sont chargées
    if 'processed_data' in st.session_state and st.session_state.processed_data is not None:
        data = st.session_state.processed_data
        df = data['df']
        date_col = data['date_col']
        numeric_cols = data['numeric_cols']
        cat_cols = data['cat_cols']
        
        # Création des onglets
        tab1, tab2, tab3 = st.tabs([" Tableau de bord", " Analyse avance", " Paramtres"])
        
        with tab1:
            st.header("Tableau de bord des ventes")
            
            # Sélection des colonnes
            col1, col2 = st.columns(2)
            with col1:
                selected_date_col = st.selectbox(
                    "Colonne de date",
                    [""] + [col for col in df.columns if col != date_col],
                    index=0
                )
                date_col = selected_date_col if selected_date_col else date_col
            
            with col2:
                value_col = st.selectbox(
                    "Colonne de valeurs",
                    numeric_cols,
                    index=0 if numeric_cols else None
                )
            
            # Affichage des graphiques
            if date_col and value_col:
                st.plotly_chart(
                    plot_sales_trend(df, date_col, value_col),
                    use_container_width=True
                )
                
                if cat_cols:
                    cat_col = st.selectbox(
                        "Analyser par catgorie",
                        cat_cols,
                        index=0
                    )
                    st.plotly_chart(
                        plot_category_distribution(df, cat_col, value_col),
                        use_container_width=True
                    )
            
            # Tlchargement des données
            with st.expander(" Exporter les donnes", expanded=False):
                st.markdown(create_download_link(df, "export_donnees.csv"), 
                          unsafe_allow_html=True)
        
        with tab2:
            st.header("Analyse avance et prvisions")
            
            if date_col and value_col and len(df) > 0:
                # Slection du modle
                model_type = st.selectbox(
                    "Modle de prvision",
                    ["Holt-Winters", "Fort Alatoire", "Comparaison"]
                )
                
                horizon = st.slider(
                    "Horizon de prvision (jours)",
                    min_value=7,
                    max_value=90,
                    value=30
                )
                
                if st.button(" Gnrer les prvisions", use_container_width=True):
                    with st.spinner('Calcul des prvisions en cours...'):
                        # Prparation des sries temporelles
                        ts = df.set_index(date_col)[value_col].sort_index()
                        
                        # Affichage des prvisions
                        if model_type in ["Holt-Winters", "Comparaison"]:
                            st.subheader("Prvisions avec Holt-Winters")
                            forecast_hw = holt_winters_forecast(ts, horizon)
                            st.plotly_chart(
                                plot_forecast(
                                    ts.reset_index(),
                                    forecast_hw,
                                    date_col,
                                    value_col
                                ),
                                use_container_width=True
                            )
                        
                        if model_type in ["Fort Alatoire", "Comparaison"]:
                            st.subheader("Prvisions avec Fort Alatoire")
                            forecast_rf = random_forest_forecast(ts, horizon)
                            st.plotly_chart(
                                plot_forecast(
                                    ts.reset_index(),
                                    forecast_rf,
                                    date_col,
                                    value_col
                                ),
                                use_container_width=True
                            )
            else:
                st.warning("Veuillez slectionner des colonnes de date et de valeurs valides.")
        
        with tab3:
            st.header("Paramtres avancs")
            
            # Affichage des informations sur les donnes
            st.subheader("Informations sur les donnes")
            st.json({
                "Nombre d'observations": len(df),
                "Colonnes": list(df.columns),
                "Colonne de date dtecte": date_col,
                "Colonnes numriques": numeric_cols,
                "Colonnes catgorielles": cat_cols
            })
            
            # Paramtres d'affichage
            st.subheader("Paramtres d'affichage")
            n_rows = st.number_input(
                "Nombre de lignes afficher",
                min_value=5,
                max_value=100,
                value=10
            )
            
            # Aperu des donnes
            st.dataframe(df.head(n_rows), use_container_width=True)
    
    # Message d'accueil si aucune donne n'est charge
    elif not uploaded_file:
        st.info(" Veuillez tlcharger un fichier de donnes pour commencer.")

if __name__ == "__main__":
    main()