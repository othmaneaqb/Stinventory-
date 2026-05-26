import pandas as pd
import numpy as np
import streamlit as st
from typing import Union, Optional, List, Dict, Any
import io
import base64
from datetime import datetime

def load_data(file) -> Optional[pd.DataFrame]:
    """
    Charge les données depuis un fichier (CSV, Excel, TXT, Parquet)
    
    Args:
        file: Fichier uploadé via st.file_uploader
        
    Returns:
        DataFrame contenant les données ou None en cas d'erreur
    """
    if file is None:
        return None
        
    try:
        # Détection du type de fichier
        file_ext = file.name.split('.')[-1].lower()
        
        if file_ext in ['csv', 'txt']:
            # Essayer différents séparateurs pour CSV/TXT
            for sep in [',', ';', '\t', '|']:
                try:
                    file.seek(0)
                    return pd.read_csv(file, sep=sep, encoding='utf-8')
                except:
                    continue
            # Si aucun séparateur n'a fonctionné, essayer sans spécifier de séparateur
            file.seek(0)
            return pd.read_csv(file, encoding='utf-8')
            
        elif file_ext in ['xls', 'xlsx']:
            return pd.read_excel(file)
            
        elif file_ext == 'parquet':
            return pd.read_parquet(file)
            
    except Exception as e:
        st.error(f"Erreur lors du chargement du fichier : {str(e)}")
        return None

def create_download_link(df: pd.DataFrame, filename: str = "export.csv") -> str:
    """
    Génère un lien de téléchargement pour un DataFrame
    
    Args:
        df: DataFrame à exporter
        filename: Nom du fichier de sortie
        
    Returns:
        Lien HTML de téléchargement
    """
    csv = df.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()
    return f'<a href="data:file/csv;base64,{b64}" download="{filename}">Télécharger {filename}</a>'

def preprocess_data(df: pd.DataFrame, date_col: Optional[str] = None) -> pd.DataFrame:
    """
    Prétraite les données pour l'analyse
    
    Args:
        df: DataFrame à prétraiter
        date_col: Nom de la colonne de date (optionnel)
        
    Returns:
        DataFrame prétraité
    """
    if df is None or df.empty:
        return df
    
    df = df.copy()
    
    # Conversion des dates
    if date_col and date_col in df.columns:
        df[date_col] = pd.to_datetime(df[date_col])
        df = df.sort_values(date_col)
    
    # Suppression des doublons
    df = df.drop_duplicates()
    
    # Conversion des colonnes numériques
    for col in df.select_dtypes(include=['object']).columns:
        try:
            df[col] = pd.to_numeric(df[col], errors='ignore')
        except:
            pass
    
    # Nettoyage des noms de colonnes
    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
    
    return df

def detect_date_column(df: pd.DataFrame) -> Optional[str]:
    """
    Détecte automatiquement la colonne de date dans un DataFrame
    
    Args:
        df: DataFrame à analyser
        
    Returns:
        Nom de la colonne de date ou None si non trouvée
    """
    if df is None or df.empty:
        return None
    
    # Vérifier les colonnes déjà au format datetime
    date_cols = df.select_dtypes(include=['datetime64']).columns
    if len(date_cols) > 0:
        return date_cols[0]
    
    # Essayer de convertir les colonnes de type objet en datetime
    for col in df.select_dtypes(include=['object']).columns:
        try:
            # Essayer de convertir en datetime
            pd.to_datetime(df[col], errors='raise')
            return col
        except (ValueError, TypeError):
            continue
    
    # Aucune colonne de date trouvée
    return None

def detect_numeric_columns(df: pd.DataFrame) -> List[str]:
    """
    Détecte les colonnes numériques dans un DataFrame
    
    Args:
        df: DataFrame à analyser
        
    Returns:
        Liste des noms des colonnes numériques
    """
    if df is None or df.empty:
        return []
    
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
    
    # Essayer de convertir d'autres colonnes en numérique
    for col in df.select_dtypes(include=['object']).columns:
        try:
            pd.to_numeric(df[col])
            numeric_cols.append(col)
        except (ValueError, TypeError):
            continue
    
    return numeric_cols

def detect_categorical_columns(df: pd.DataFrame, max_categories: int = 20) -> List[str]:
    """
    Détecte les colonnes catégorielles dans un DataFrame
    
    Args:
        df: DataFrame à analyser
        max_categories: Nombre maximum de catégories uniques pour être considéré comme catégoriel
        
    Returns:
        Liste des noms des colonnes catégorielles
    """
    if df is None or df.empty:
        return []
    
    # Colonnes avec un nombre limité de valeurs uniques
    categorical_cols = []
    
    for col in df.columns:
        # Ignorer les colonnes numériques avec trop de valeurs uniques
        if col in detect_numeric_columns(df):
            continue
            
        # Vérifier le nombre de valeurs uniques
        n_unique = df[col].nunique()
        if 1 < n_unique <= max_categories:
            categorical_cols.append(col)
    
    return categorical_cols

def filter_dataframe(df: pd.DataFrame, date_col: str = None, filters: dict = None) -> pd.DataFrame:
    """
    Filtre un DataFrame selon des critères donnés
    
    Args:
        df: DataFrame à filtrer
        date_col: Nom de la colonne de date (optionnel)
        filters: Dictionnaire de filtres {colonne: valeur}
        
    Returns:
        DataFrame filtré
    """
    if df is None or df.empty:
        return df
        
    df_filtered = df.copy()
    
    # Filtre par plage de dates si une colonne de date est spécifiée
    if date_col and date_col in df_filtered.columns:
        try:
            df_filtered[date_col] = pd.to_datetime(df_filtered[date_col])
            min_date = df_filtered[date_col].min()
            max_date = df_filtered[date_col].max()
            
            date_range = st.sidebar.date_input(
                "Sélectionnez une plage de dates",
                [min_date, max_date],
                min_value=min_date,
                max_value=max_date
            )
            
            if len(date_range) == 2:
                df_filtered = df_filtered[
                    (df_filtered[date_col] >= pd.to_datetime(date_range[0])) &
                    (df_filtered[date_col] <= pd.to_datetime(date_range[1]))
                ]
        except Exception as e:
            st.warning(f"Impossible de filtrer par date : {str(e)}")
    
    # Application des autres filtres
    if filters:
        for col, value in filters.items():
            if col in df_filtered.columns and value and value != "Tous":
                df_filtered = df_filtered[df_filtered[col] == value]
    
    return df_filtered
