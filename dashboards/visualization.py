import plotly.express as px
import plotly.graph_objects as go
from typing import Optional, List, Dict, Any
import pandas as pd

def plot_sales_trend(df: pd.DataFrame, date_col: str, value_col: str, title: str = "Tendance des ventes") -> go.Figure:
    """
    Affiche un graphique de tendance des ventes
    
    Args:
        df: DataFrame contenant les données
        date_col: Nom de la colonne de date
        value_col: Nom de la colonne de valeurs
        title: Titre du graphique
        
    Returns:
        Figure Plotly
    """
    fig = px.line(
        df, 
        x=date_col, 
        y=value_col,
        title=title,
        template="plotly_white"
    )
    
    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Ventes",
        hovermode="x unified",
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Poppins, sans-serif")
    )
    
    return fig

def plot_category_distribution(df: pd.DataFrame, category_col: str, value_col: str, 
                             title: str = "Répartition par catégorie") -> go.Figure:
    """
    Affiche une répartition des ventes par catégorie
    
    Args:
        df: DataFrame contenant les données
        category_col: Nom de la colonne catégorielle
        value_col: Nom de la colonne de valeurs
        title: Titre du graphique
        
    Returns:
        Figure Plotly
    """
    # Agrégation des données par catégorie
    df_agg = df.groupby(category_col)[value_col].sum().reset_index()
    
    # Tri par ordre décroissant
    df_agg = df_agg.sort_values(value_col, ascending=False)
    
    fig = px.bar(
        df_agg,
        x=category_col,
        y=value_col,
        title=title,
        color=category_col,
        template="plotly_white"
    )
    
    fig.update_layout(
        xaxis_title="Catégorie",
        yaxis_title="Ventes",
        showlegend=False,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Poppins, sans-serif")
    )
    
    return fig

def plot_forecast(historical: pd.DataFrame, forecast: pd.DataFrame, 
                 date_col: str, value_col: str) -> go.Figure:
    """
    Affiche les prévisions avec l'historique
    
    Args:
        historical: DataFrame des données historiques
        forecast: DataFrame des prévisions
        date_col: Nom de la colonne de date
        value_col: Nom de la colonne de valeurs
        
    Returns:
        Figure Plotly
    """
    fig = go.Figure()
    
    # Historique
    fig.add_trace(go.Scatter(
        x=historical[date_col],
        y=historical[value_col],
        name='Historique',
        line=dict(color='#6366f1', width=2),
        mode='lines+markers',
        marker=dict(size=4)
    ))
    
    # Prévision
    fig.add_trace(go.Scatter(
        x=forecast['date'],
        y=forecast['forecast'],
        name='Prévision',
        line=dict(color='#f59e0b', dash='dash', width=2),
        mode='lines+markers',
        marker=dict(size=4)
    ))
    
    # Intervalle de confiance
    if 'upper' in forecast.columns and 'lower' in forecast.columns:
        fig.add_trace(go.Scatter(
            x=forecast['date'].tolist() + forecast['date'].tolist()[::-1],
            y=forecast['upper'].tolist() + forecast['lower'].tolist()[::-1],
            fill='toself',
            fillcolor='rgba(245, 158, 11, 0.2)',
            line=dict(color='rgba(255,255,255,0)'),
            hoverinfo="skip",
            showlegend=False
        ))
    
    fig.update_layout(
        title="Prévision des ventes",
        xaxis_title="Date",
        yaxis_title="Ventes",
        hovermode="x",
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Poppins, sans-serif"),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    return fig
