import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta

def render_sales_trend(df: pd.DataFrame, date_col: str, value_col: str, title: str = "Tendance des Ventes"):
    """Affiche un graphique de tendance des ventes"""
    if df is None or df.empty or date_col not in df.columns or value_col not in df.columns:
        return None
    
    # Agrégation des données par date
    df_agg = df.groupby(date_col)[value_col].sum().reset_index()
    
    # Création du graphique
    fig = go.Figure()
    
    # Ligne des ventes
    fig.add_trace(go.Scatter(
        x=df_agg[date_col],
        y=df_agg[value_col],
        mode='lines+markers',
        name='Ventes',
        line=dict(color='#4f46e5', width=2),
        marker=dict(size=6)
    ))
    
    # Moyenne mobile sur 7 jours
    df_agg['MA7'] = df_agg[value_col].rolling(window=7).mean()
    fig.add_trace(go.Scatter(
        x=df_agg[date_col],
        y=df_agg['MA7'],
        mode='lines',
        name='Moyenne Mobile (7j)',
        line=dict(color='#f59e0b', width=2, dash='dash')
    ))
    
    # Mise en forme du graphique
    fig.update_layout(
        title=title,
        xaxis_title='Date',
        yaxis_title='Ventes',
        hovermode='x unified',
        showlegend=True,
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor='rgba(0,0,0,0.05)'),
        margin=dict(l=0, r=0, t=40, b=0),
        height=400
    )
    
    return fig

def render_category_distribution(df: pd.DataFrame, category_col: str, value_col: str, top_n: int = 10):
    """Affiche la répartition des ventes par catégorie"""
    if df is None or category_col not in df.columns or value_col not in df.columns:
        return None
    
    # Agrégation des données par catégorie
    df_agg = df.groupby(category_col)[value_col].sum().reset_index()
    
    # Tri et sélection des N premières catégories
    df_agg = df_agg.sort_values(value_col, ascending=False).head(top_n)
    
    # Création du graphique
    fig = px.bar(
        df_agg, 
        x=value_col, 
        y=category_col,
        orientation='h',
        title=f'Top {top_n} Catégories par Ventes',
        labels={value_col: 'Ventes', category_col: 'Catégorie'},
        color_discrete_sequence=['#4f46e5']
    )
    
    # Mise en forme du graphique
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(showgrid=True, gridcolor='rgba(0,0,0,0.05)'),
        yaxis=dict(showgrid=False),
        margin=dict(l=0, r=0, t=40, b=0),
        height=400
    )
    
    return fig

def render_sales_by_period(df: pd.DataFrame, date_col: str, value_col: str, period: str = 'M'):
    """Affiche les ventes par période (jour, semaine, mois, trimestre, année)"""
    if df is None or date_col not in df.columns or value_col not in df.columns:
        return None
    
    # Copie du DataFrame pour éviter les modifications
    df_period = df.copy()
    
    # Conversion de la colonne de date si nécessaire
    if not pd.api.types.is_datetime64_any_dtype(df_period[date_col]):
        df_period[date_col] = pd.to_datetime(df_period[date_col])
    
    # Agrégation par période
    df_period.set_index(date_col, inplace=True)
    
    if period == 'D':
        df_agg = df_period[value_col].resample('D').sum().reset_index()
        x_title = 'Jour'
    elif period == 'W':
        df_agg = df_period[value_col].resample('W-Mon').sum().reset_index()
        x_title = 'Semaine'
    elif period == 'M':
        df_agg = df_period[value_col].resample('M').sum().reset_index()
        x_title = 'Mois'
    elif period == 'Q':
        df_agg = df_period[value_col].resample('Q').sum().reset_index()
        x_title = 'Trimestre'
    elif period == 'Y':
        df_agg = df_period[value_col].resample('Y').sum().reset_index()
        x_title = 'Année'
    else:
        return None
    
    # Création du graphique
    fig = go.Figure()
    
    # Barres des ventes
    fig.add_trace(go.Bar(
        x=df_agg[date_col],
        y=df_agg[value_col],
        name='Ventes',
        marker_color='#4f46e5',
        opacity=0.8
    ))
    
    # Ligne de tendance
    fig.add_trace(go.Scatter(
        x=df_agg[date_col],
        y=df_agg[value_col].rolling(window=3, min_periods=1).mean(),
        mode='lines',
        name='Tendance',
        line=dict(color='#f59e0b', width=2, dash='dash')
    ))
    
    # Mise en forme du graphique
    fig.update_layout(
        title=f'Ventes par {x_title}',
        xaxis_title=x_title,
        yaxis_title='Ventes',
        hovermode='x',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor='rgba(0,0,0,0.05)'),
        margin=dict(l=0, r=0, t=40, b=0),
        height=400,
        showlegend=True
    )
    
    return fig

def render_dashboard(df: pd.DataFrame, date_col: str, value_col: str, category_col: str = None):
    """Affiche le tableau de bord principal"""
    if df is None or df.empty:
        st.warning("Aucune donnée à afficher. Veuillez charger un fichier de données.")
        return
    
    # Filtres
    st.sidebar.markdown("### Filtres")
    
    # Sélection de la période
    period = st.sidebar.selectbox(
        "Période d'analyse",
        options=['Jour', 'Semaine', 'Mois', 'Trimestre', 'Année'],
        index=2  # Par défaut sur Mois
    )
    
    # Conversion de la période en code pour la fonction
    period_map = {'Jour': 'D', 'Semaine': 'W', 'Mois': 'M', 'Trimestre': 'Q', 'Année': 'Y'}
    period_code = period_map.get(period, 'M')
    
    # Affichage des graphiques
    col1, col2 = st.columns(2)
    
    with col1:
        # Tendance des ventes
        fig_trend = render_sales_trend(df, date_col, value_col)
        if fig_trend:
            st.plotly_chart(fig_trend, use_container_width=True)
        
        # Ventes par période
        fig_period = render_sales_by_period(df, date_col, value_col, period_code)
        if fig_period:
            st.plotly_chart(fig_period, use_container_width=True)
    
    with col2:
        # Répartition par catégorie (si disponible)
        if category_col and category_col in df.columns:
            fig_category = render_category_distribution(df, category_col, value_col)
            if fig_category:
                st.plotly_chart(fig_category, use_container_width=True)
        
        # Autres indicateurs ou graphiques peuvent être ajoutés ici
        st.markdown("### Métriques Clés")
        
        # Calcul des indicateurs
        total_sales = df[value_col].sum()
        avg_sale = df[value_col].mean()
        max_sale = df[value_col].max()
        
        # Affichage des indicateurs
        st.metric("Ventes Totales", f"{total_sales:,.2f} €")
        st.metric("Moyenne des Ventes", f"{avg_sale:,.2f} €")
        st.metric("Vente Maximale", f"{max_sale:,.2f} €")
