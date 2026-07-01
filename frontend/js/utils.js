// Fonctions utilitaires partagées entre toutes les pages

function formatDate(isoString) {
  if (!isoString) return '—';
  return new Date(isoString).toLocaleString('fr-FR', {
    day: '2-digit', month: '2-digit', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
  });
}

function getStatusLabel(status) {
  const labels = {
    open: 'Ouvert',
    in_progress: 'En cours',
    resolved: 'Résolu',
    closed: 'Fermé',
  };
  return labels[status] || status;
}

function getPriorityLabel(priority) {
  const labels = {
    low: 'Faible',
    medium: 'Moyen',
    high: 'Élevé',
    critical: 'Critique',
  };
  return labels[priority] || priority;
}

function statusBadge(status) {
  return `<span class="badge badge-${status}">${getStatusLabel(status)}</span>`;
}

function priorityBadge(priority) {
  return `<span class="badge badge-priority-${priority}">${getPriorityLabel(priority)}</span>`;
}

function showAlert(message, type = 'error') {
  const existing = document.querySelector('.alert');
  if (existing) existing.remove();

  const alert = document.createElement('div');
  alert.className = `alert alert-${type}`;
  alert.textContent = message;

  const main = document.querySelector('.page') || document.body;
  main.prepend(alert);

  setTimeout(() => alert.remove(), 5000);
}

function showError(message)   { showAlert(message, 'error'); }
function showSuccess(message) { showAlert(message, 'success'); }

function setLoading(btn, loading) {
  btn.disabled = loading;
  btn.textContent = loading ? 'Chargement…' : btn.dataset.label;
}

// Encode les entités HTML pour prévenir les attaques XSS
function escapeHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

// Récupère un paramètre de l'URL (?id=42)
function getUrlParam(name) {
  return new URLSearchParams(window.location.search).get(name);
}
