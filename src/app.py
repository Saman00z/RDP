from flask import Flask, jsonify
import os

# Importer nos modules de logique métier
import outlook_client
import ocr_processor

app = Flask(__name__)

# Définir les répertoires de travail
# Note : Ces chemins sont relatifs à la racine du projet
PDF_INPUT_DIR = 'src/input_pdfs'
EXCEL_OUTPUT_DIR = 'src/output_excel'

# S'assurer que les répertoires existent au démarrage
os.makedirs(PDF_INPUT_DIR, exist_ok=True)
os.makedirs(EXCEL_OUTPUT_DIR, exist_ok=True)

@app.route('/')
def index():
    return "Le serveur de l'API OCR est en marche !"

@app.route('/process-emails', methods=['POST'])
def process_emails():
    """
    Déclenche le processus complet :
    1. Télécharge les nouveaux PDF depuis Outlook.
    2. Traite chaque PDF avec l'OCR et génère un fichier Excel.
    """
    print("Déclenchement du processus de traitement des e-mails...")

    try:
        # --- Étape 1 : Télécharger les nouveaux PDF depuis Outlook ---
        # Cette fonction va maintenant gérer l'authentification et le téléchargement.
        # Elle retournera une liste vide si l'accès à la boîte mail échoue.
        new_pdf_files = outlook_client.fetch_new_pdf_attachments(PDF_INPUT_DIR)

        if not new_pdf_files:
            print("Aucun nouveau fichier PDF trouvé à traiter.")
            return jsonify({"message": "Aucun nouveau fichier PDF à traiter."}), 200

        print(f"Fichiers téléchargés à traiter : {new_pdf_files}")

        # --- Étape 2 : Traiter chaque PDF téléchargé ---
        processed_files = []
        for pdf_path in new_pdf_files:
            filename = os.path.basename(pdf_path)
            print(f"Traitement du fichier : {filename}")

            # Appeler notre module OCR pour extraire les données
            result_df = ocr_processor.process_pdf_file(pdf_path)

            if result_df is not None:
                # Sauvegarder le DataFrame dans un fichier Excel
                output_filename = os.path.splitext(filename)[0] + '_structured.xlsx'
                output_path = os.path.join(EXCEL_OUTPUT_DIR, output_filename)
                result_df.to_excel(output_path, index=False, engine='openpyxl')

                processed_files.append({
                    "pdf_original": filename,
                    "excel_genere": output_path,
                    "status": "Succès"
                })
            else:
                processed_files.append({
                    "pdf_original": filename,
                    "excel_genere": None,
                    "status": "Échec de l'OCR"
                })

        return jsonify({
            "message": "Traitement terminé.",
            "fichiers_traites": processed_files
        })

    except Exception as e:
        print(f"Erreur critique lors du traitement : {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
