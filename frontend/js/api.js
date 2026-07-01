// Client HTTP centralisé — ajoute automatiquement le token Bearer

const API_BASE = 'http://localhost:8000';

async function apiFetch(endpoint, options = {}) {
  const token = getToken();  // défini dans auth.js
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
    ...(options.headers || {}),
  };

  let response;
  try {
    response = await fetch(`${API_BASE}${endpoint}`, { ...options, headers });
  } catch {
    throw new Error('Impossible de joindre le serveur. Vérifiez qu\'il est démarré.');
  }

  // Session expirée → retour à la connexion
  if (response.status === 401) {
    removeToken();
    window.location.href = 'login.html';
    return null;
  }

  // Pas de contenu (DELETE 204)
  if (response.status === 204) return null;

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    const msg = data.detail || `Erreur ${response.status}`;
    throw new Error(Array.isArray(msg) ? msg.map(e => e.msg).join(', ') : msg);
  }

  return data;
}

const api = {
  get:    (endpoint)       => apiFetch(endpoint),
  post:   (endpoint, body) => apiFetch(endpoint, { method: 'POST',   body: JSON.stringify(body) }),
  patch:  (endpoint, body) => apiFetch(endpoint, { method: 'PATCH',  body: JSON.stringify(body) }),
  delete: (endpoint)       => apiFetch(endpoint, { method: 'DELETE' }),
};
