import React, { useState } from 'react';
import './App.css';

function App() {
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState('');
  const [processedFiles, setProcessedFiles] = useState([]);
  const [error, setError] = useState('');

  const handleProcessEmails = async () => {
    setLoading(true);
    setMessage('Traitement en cours...');
    setError('');
    setProcessedFiles([]);

    try {
      const response = await fetch('http://localhost:5001/process-emails', {
        method: 'POST',
      });

      if (!response.ok) {
        throw new Error(`Erreur HTTP: ${response.status}`);
      }

      const data = await response.json();
      setMessage(data.message || 'Traitement terminé.');
      setProcessedFiles(data.fichiers_traites || []);

    } catch (err) {
      setError(`Une erreur est survenue : ${err.message}`);
      setMessage('');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>Plateforme d'OCR pour Outlook</h1>
        <p>
          Cliquez sur le bouton ci-dessous pour lancer la recherche de nouveaux e-mails
          avec des pièces jointes PDF et extraire leur contenu.
        </p>
        <button onClick={handleProcessEmails} disabled={loading}>
          {loading ? 'Traitement en cours...' : 'Lancer le traitement'}
        </button>

        {message && <p className="message">{message}</p>}
        {error && <p className="error">{error}</p>}

        {processedFiles.length > 0 && (
          <div className="results">
            <h2>Fichiers traités</h2>
            <table>
              <thead>
                <tr>
                  <th>PDF Original</th>
                  <th>Fichier Excel Généré</th>
                  <th>Statut</th>
                </tr>
              </thead>
              <tbody>
                {processedFiles.map((file, index) => (
                  <tr key={index}>
                    <td>{file.pdf_original}</td>
                    <td>{file.excel_genere}</td>
                    <td>{file.status}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </header>
    </div>
  );
}

export default App;
