import smtplib
from email.message import EmailMessage
import streamlit as st
from config import settings

def send_alert_email(to_email: str, subject: str, body: str) -> bool:
    """
    Envoie une alerte par email
    
    Args:
        to_email: Adresse email du destinataire
        subject: Sujet de l'email
        body: Corps du message
        
    Returns:
        bool: True si l'email a été envoyé avec succès, False sinon
    """
    try:
        msg = EmailMessage()
        msg['From'] = settings.SUPPORT_EMAIL
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.set_content(body)
        
        with smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            server.send_message(msg)
        return True
    except Exception as e:
        st.error(f"Erreur lors de l'envoi de l'email: {str(e)}")
        return False

def setup_alerts():
    """Configure les paramètres d'alerte dans l'interface utilisateur"""
    st.sidebar.markdown("## ⚠️ Paramètres d'Alerte")
    
    # Configuration des seuils d'alerte
    threshold = st.sidebar.slider(
        "Seuil d'alerte de stock bas",
        min_value=1,
        max_value=100,
        value=10,
        help="Recevez une alerte quand le stock est inférieur à cette valeur"
    )
    
    email = st.sidebar.text_input(
        "Email pour les alertes",
        value="",
        help="Entrez votre adresse email pour recevoir des alertes"
    )
    
    return threshold, email