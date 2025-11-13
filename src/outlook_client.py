import os
import requests
import msal
import base64
import json

# Importer la configuration
import config

def get_access_token():
    """
    S'authentifie et récupère un jeton d'accès auprès de Microsoft Graph.
    """
    # Vérifier que la configuration est valide
    if not all([config.CLIENT_ID, config.TENANT_ID, config.CLIENT_SECRET, config.USER_ID]):
        raise ValueError("Les informations de configuration (CLIENT_ID, TENANT_ID, etc.) sont manquantes.")

    app = msal.ConfidentialClientApplication(
        client_id=config.CLIENT_ID,
        authority=config.AUTHORITY,
        client_credential=config.CLIENT_SECRET,
    )
    result = app.acquire_token_for_client(scopes=config.SCOPES)
    if "access_token" in result:
        return result["access_token"]
    else:
        raise Exception(f"Impossible d'obtenir le jeton d'accès: {result.get('error_description')}")

def download_pdf_attachments(token, download_dir):
    """
    Vérifie les e-mails non lus, télécharge les pièces jointes PDF et retourne leurs chemins.
    """
    headers = {'Authorization': f'Bearer {token}'}
    messages_url = f"{config.ENDPOINT}/users/{config.USER_ID}/messages?$filter=isRead eq false and hasAttachments eq true"

    response = requests.get(messages_url, headers=headers)
    if response.status_code != 200:
        # Gérer l'erreur de boîte mail non activée de manière plus propre
        error_details = response.json()
        if "MailboxNotEnabledForRESTAPI" in error_details.get("error", {}).get("code", ""):
            print("AVERTISSEMENT : La boîte mail n'est pas activée pour l'API REST. Le téléchargement des e-mails est ignoré.")
            return []
        raise Exception(f"Erreur lors de la récupération des e-mails : {error_details}")

    messages = response.json().get('value', [])
    print(f"{len(messages)} e-mail(s) non lu(s) avec pièce(s) jointe(s) trouvé(s).")

    downloaded_files = []
    for message in messages:
        message_id = message['id']
        attachments_url = f"{config.ENDPOINT}/users/{config.USER_ID}/messages/{message_id}/attachments"
        attachments_response = requests.get(attachments_url, headers=headers)

        if attachments_response.status_code == 200:
            for attachment in attachments_response.json().get('value', []):
                if attachment.get('contentType') == 'application/pdf':
                    filename = attachment.get('name')
                    filepath = os.path.join(download_dir, filename)

                    # Le contenu est en Base64, il faut le décoder
                    file_content = base64.b64decode(attachment.get('contentBytes'))

                    with open(filepath, 'wb') as f:
                        f.write(file_content)
                    print(f"  -> Pièce jointe PDF '{filename}' téléchargée avec succès.")
                    downloaded_files.append(filepath)

            # Marquer l'e-mail comme lu
            update_url = f"{config.ENDPOINT}/users/{config.USER_ID}/messages/{message_id}"
            requests.patch(update_url, headers=headers, json={'isRead': True})
            print(f"  -> E-mail marqué comme lu.")

    return downloaded_files

def fetch_new_pdf_attachments(download_dir):
    """
    Fonction principale pour orchestrer le téléchargement des pièces jointes.
    """
    try:
        access_token = get_access_token()
        print("Jeton d'accès obtenu avec succès.")
        return download_pdf_attachments(access_token, download_dir)
    except Exception as e:
        print(f"Une erreur est survenue lors de la récupération des e-mails : {e}")
        return [] # Retourner une liste vide en cas d'erreur
