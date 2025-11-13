# Fichier de configuration pour les informations sensibles
import os
from dotenv import load_dotenv

# Charger les variables d'environnement depuis le fichier .env à la racine du projet
dotenv_path = os.path.join(os.path.dirname(__file__), '..', '.env')
load_dotenv(dotenv_path=dotenv_path)

# Récupérer les informations de l'application Azure AD depuis les variables d'environnement
CLIENT_ID = os.getenv("CLIENT_ID")
TENANT_ID = os.getenv("TENANT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
USER_ID = os.getenv("USER_ID")

# Point de terminaison de l'autorité pour l'authentification
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"

# Les "scopes" (portées) définissent les permissions que nous demandons
SCOPES = ["https://graph.microsoft.com/.default"]

# Points de terminaison de l'API Microsoft Graph
ENDPOINT = "https://graph.microsoft.com/v1.0"
