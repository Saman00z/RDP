import os
import re
import pytesseract
from pdf2image import convert_from_path
import pandas as pd
from PIL import Image

# Définir le chemin de Tesseract
# Note : Assurez-vous que Tesseract est installé et dans le PATH de l'environnement de déploiement
pytesseract.pytesseract.tesseract_cmd = 'tesseract'

def extract_structured_data(text):
    """
    Extrait des données structurées du texte brut en utilisant des expressions régulières.
    """
    data = {}

    patterns = {
        'Departement': r"Département\s*:\s*(.*)",
        'Nom et prenom du demandeur': r"Nom et prénom du demandeur\s*:\s*(.*)",
        'Site': r"Site\s*:\s*(.*)",
        'Objet de la Reservation': r"Objet de la Réservation\s*:\s*(.*)",
        'Restauration': r"RESTAURATION\s*:\s*(.*)",
    }

    for key, pattern in patterns.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            data[key] = match.group(1).strip()
        else:
            data[key] = None

    return data

def process_pdf_file(pdf_path):
    """
    Effectue l'OCR sur un fichier PDF, extrait les données structurées et retourne un DataFrame.
    """
    try:
        images = convert_from_path(pdf_path)
        full_text = ''
        for i, image in enumerate(images):
            print(f"Traitement de la page {i + 1} du fichier {os.path.basename(pdf_path)}...")
            text = pytesseract.image_to_string(image, lang='fra', config='--psm 6')
            full_text += text + '\n\n'

        structured_data = extract_structured_data(full_text)

        df = pd.DataFrame([structured_data])

        return df

    except Exception as e:
        print(f"Une erreur est survenue lors du traitement du fichier {pdf_path}: {e}")
        return None
