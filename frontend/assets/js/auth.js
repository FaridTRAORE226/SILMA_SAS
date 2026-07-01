/**
 * SILMA SAS — auth.js
 * Gestion de l'authentification JWT
 * Dépend de : api.js
 */

const STORAGE = {
    TOKEN:    'silma_token',
    USER_ID:  'silma_user_id',
    ROLE:     'silma_user_role',
    USERNAME: 'silma_username'
};

const ROLE_REDIRECTS = {
    'ADMIN':   '/admin/dashboard.html',
    'RH':      '/admin/dashboard.html',
    'EMPLOYE': '/employe/dashboard.html',
    'ACCUEIL': '/accueil/dashboard.html'
};

/**
 * Connexion : appelle l'API, stocke le token, redirige selon le rôle.
 */
async function login(username, password) {
    const data = await api.auth.login(username, password);
    if (!data || data.error) {
        return { success: false, message: data?.error || 'Erreur de connexion' };
    }
    localStorage.setItem(STORAGE.TOKEN,    data.token);
    localStorage.setItem(STORAGE.USER_ID,  data.user.id);
    localStorage.setItem(STORAGE.ROLE,     data.user.role);
    localStorage.setItem(STORAGE.USERNAME, data.user.username);

    window.location.href = ROLE_REDIRECTS[data.user.role] || '/index.html';
    return { success: true };
}

/**
 * Déconnexion : vide le localStorage et redirige vers login.
 */
function logout() {
    Object.values(STORAGE).forEach(k => localStorage.removeItem(k));
    window.location.href = '/index.html';
}

/**
 * Vérifie l'auth sur chaque page protégée.
 * @param {string[]} rolesAutorises - ex: ['ADMIN', 'RH']
 */
function checkAuth(rolesAutorises = []) {
    const token = localStorage.getItem(STORAGE.TOKEN);
    const role  = localStorage.getItem(STORAGE.ROLE);

    if (!token || _isTokenExpired(token)) { logout(); return; }

    if (rolesAutorises.length > 0 && !rolesAutorises.includes(role)) {
        window.location.href = ROLE_REDIRECTS[role] || '/index.html';
        return;
    }
    _updateHeaderUI();
}

/** Retourne les infos de l'utilisateur connecté depuis le localStorage. */
function getUser() {
    return {
        id:       parseInt(localStorage.getItem(STORAGE.USER_ID)) || 0,
        role:     localStorage.getItem(STORAGE.ROLE)     || '',
        username: localStorage.getItem(STORAGE.USERNAME) || ''
    };
}

function hasRole(role)     { return localStorage.getItem(STORAGE.ROLE) === role; }
function hasAnyRole(roles) { return roles.includes(localStorage.getItem(STORAGE.ROLE)); }

/* ---- Fonctions internes ---- */

function _decodeJWT(token) {
    try {
        const b64 = token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/');
        return JSON.parse(atob(b64.padEnd(b64.length + (4 - b64.length % 4) % 4, '=')));
    } catch { return null; }
}

function _isTokenExpired(token) {
    const payload = _decodeJWT(token);
    if (!payload?.exp) return true;
    return Date.now() >= payload.exp * 1000;
}

function _updateHeaderUI() {
    const user = getUser();
    const elName   = document.getElementById('header-username');
    const elAvatar = document.getElementById('user-avatar');
    if (elName)   elName.textContent   = user.username;
    if (elAvatar) elAvatar.textContent = user.username.slice(0, 2).toUpperCase();
}
