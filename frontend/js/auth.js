// Gestion du token JWT dans localStorage

const TOKEN_KEY = 'ticket_token';

function saveToken(token) {
  localStorage.setItem(TOKEN_KEY, token);
}

function getToken() {
  return localStorage.getItem(TOKEN_KEY);
}

function removeToken() {
  localStorage.removeItem(TOKEN_KEY);
}

function isLoggedIn() {
  const token = getToken();
  if (!token) return false;
  try {
    const payload = decodeToken(token);
    // Vérification de l'expiration (exp est en secondes Unix)
    return payload.exp * 1000 > Date.now();
  } catch {
    return false;
  }
}

function decodeToken(token) {
  const base64 = token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/');
  return JSON.parse(atob(base64));
}

function getCurrentUser() {
  const token = getToken();
  if (!token) return null;
  try {
    return decodeToken(token);
  } catch {
    return null;
  }
}

function isAdmin() {
  const user = getCurrentUser();
  return user && user.role === 'admin';
}

function requireAuth() {
  if (!isLoggedIn()) {
    window.location.href = 'login.html';
    return false;
  }
  return true;
}

function requireAdminAuth() {
  if (!isLoggedIn()) {
    window.location.href = 'login.html';
    return false;
  }
  if (!isAdmin()) {
    window.location.href = 'dashboard.html';
    return false;
  }
  return true;
}

function logout() {
  removeToken();
  window.location.href = 'login.html';
}
