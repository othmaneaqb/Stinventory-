import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import settings

def send_email(to_email: str, subject: str, body: str, is_html: bool = False) -> bool:
    """
    Envoie un email
    
    Args:
        to_email: Adresse email du destinataire
        subject: Sujet de l'email
        body: Corps du message
        is_html: Si True, le corps est interprété comme du HTML
        
    Returns:
        bool: True si l'email a été envoyé avec succès, False sinon
    """
    try:
        # Création du message
        msg = MIMEMultipart()
        msg['From'] = settings.SUPPORT_EMAIL
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Ajout du corps du message
        if is_html:
            msg.attach(MIMEText(body, 'html'))
        else:
            msg.attach(MIMEText(body, 'plain'))
        
        # Connexion au serveur SMTP et envoi
        with smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            server.send_message(msg)
        
        return True
    except Exception as e:
        print(f"Erreur lors de l'envoi de l'email: {str(e)}")
        return False

def send_welcome_email(to_email: str, username: str) -> bool:
    """
    Envoie un email de bienvenue à un nouvel utilisateur
    
    Args:
        to_email: Adresse email de l'utilisateur
        username: Nom d'utilisateur
        
    Returns:
        bool: True si l'email a été envoyé avec succès, False sinon
    """
    subject = f"Bienvenue sur {settings.APP_NAME} !"
    body = f"""
    Bonjour {username},
    
    Bienvenue sur {settings.APP_NAME} ! Nous sommes ravis de vous compter parmi nous.
    
    Pour commencer, connectez-vous à votre compte et explorez toutes les fonctionnalités.
    
    Cordialement,
    L'équipe {settings.APP_NAME}
    """
    
    return send_email(to_email, subject, body)

def send_alert_notification(to_email: str, alert_type: str, message: str) -> bool:
    """
    Envoie une notification d'alerte
    
    Args:
        to_email: Adresse email du destinataire
        alert_type: Type d'alerte (ex: 'stock_bas', 'seuil_atteint')
        message: Message détaillé de l'alerte
        
    Returns:
        bool: True si l'email a été envoyé avec succès, False sinon
    """
    alert_types = {
        'stock_bas': {
            'subject': '⚠️ Alerte : Niveau de stock bas',
            'icon': '⚠️'
        },
        'seuil_atteint': {
            'subject': '🔔 Alerte : Seuil atteint',
            'icon': '🔔'
        },
        'erreur': {
            'subject': '❌ Alerte : Erreur détectée',
            'icon': '❌'
        }
    }
    
    alert_info = alert_types.get(alert_type, {
        'subject': 'ℹ️ Notification',
        'icon': 'ℹ️'
    })
    
    subject = f"{alert_info['icon']} {alert_info['subject']}"
    
    html_body = f"""
    <html>
        <body>
            <h2>{subject}</h2>
            <p>{message}</p>
            <p>Cordialement,<br>L'équipe {settings.APP_NAME}</p>
            <hr>
            <p style="color: #888; font-size: 0.9em;">
                Ceci est un message automatique, merde ne pas y répondre.
            </p>
        </body>
    </html>
    """
    
    return send_email(to_email, subject, html_body, is_html=True)
