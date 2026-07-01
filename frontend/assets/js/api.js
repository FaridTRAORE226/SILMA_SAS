/**
 * SILMA SAS — api.js
 * Centralise tous les appels HTTP vers le backend Flask.
 * Aucune page ne doit faire directement un fetch() — tout passe par ce fichier.
 *
 * Base URL : http://localhost:5000/api
 */

// Détecte automatiquement l'hôte : marche sur PC (localhost) ET tel (IP réseau)
const API_BASE = `http://${window.location.hostname}:5000/api`;

/**
 * Fonction centrale d'appel API.
 * Gère automatiquement le token JWT, les headers et la déconnexion sur 401.
 */
async function apiCall(endpoint, method = 'GET', body = null) {
    const token   = localStorage.getItem('silma_token');
    const headers = { 'Content-Type': 'application/json' };

    if (token) headers['Authorization'] = `Bearer ${token}`;

    const options = { method, headers };
    if (body) options.body = JSON.stringify(body);

    try {
        const res = await fetch(`${API_BASE}${endpoint}`, options);

        // Token expiré ou invalide → déconnexion automatique
        if (res.status === 401) {
            if (typeof logout === 'function') logout();
            return null;
        }

        return await res.json();
    } catch (err) {
        console.error(`[SILMA API] Erreur réseau sur ${endpoint}:`, err);
        return null;
    }
}

// ============================================================
// Objet api — groupé par module
// ============================================================

const api = {

    // --------------------------------------------------------
    // Authentification
    // --------------------------------------------------------
    auth: {
        /** POST /api/auth/login → { token, user: { id, role, username } } */
        login: (username, password) =>
            apiCall('/auth/login', 'POST', { username, password })
    },

    // --------------------------------------------------------
    // Employés
    // --------------------------------------------------------
    employes: {
        /** GET /api/employes/ → liste des employés actifs */
        getAll: () =>
            apiCall('/employes/'),

        /** GET /api/employes/:id → profil complet */
        getById: (id) =>
            apiCall(`/employes/${id}`),

        /** POST /api/employes/ → { message, id } */
        create: (data) =>
            apiCall('/employes/', 'POST', data),

        /** PUT /api/employes/:id → { message } */
        update: (id, data) =>
            apiCall(`/employes/${id}`, 'PUT', data),

        /** PATCH /api/employes/:id/deactivate → { message } */
        deactivate: (id) =>
            apiCall(`/employes/${id}/deactivate`, 'PATCH'),

        /** PATCH /api/employes/:id/fingerprint → { message } */
        setFingerprint: (id, empreinte_id) =>
            apiCall(`/employes/${id}/fingerprint`, 'PATCH', { empreinte_id }),

        /** PATCH /api/employes/:id/activate → { message } */
        activate: (id) =>
            apiCall(`/employes/${id}/activate`, 'PATCH'),

        /** GET /api/employes/?include_inactive=1 */
        getAllWithInactive: () =>
            apiCall('/employes/?include_inactive=1')
    },

    // --------------------------------------------------------
    // Congés
    // --------------------------------------------------------
    conges: {
        /** GET /api/conges/pending → demandes EN_ATTENTE */
        getPending: () =>
            apiCall('/conges/pending'),

        /** GET /api/conges/employe/:id → historique employé */
        getByEmploye: (id) =>
            apiCall(`/conges/employe/${id}`),

        /** POST /api/conges/ → { message, id, conflits_detectes } */
        create: (data) =>
            apiCall('/conges/', 'POST', data),

        /** PATCH /api/conges/:id/process → { message } */
        process: (id, decision, commentaire = '') =>
            apiCall(`/conges/${id}/process`, 'PATCH', { decision, commentaire }),

        /** Alias utilisé dans conges.html */
        traiter: (id, data) =>
            apiCall(`/conges/${id}/process`, 'PATCH', data),

        /** GET /api/conges/?statut= → toutes les demandes */
        getAll: (params = {}) => {
            const q = new URLSearchParams(params).toString();
            return apiCall(`/conges/${q ? '?' + q : ''}`);
        }
    },

    // --------------------------------------------------------
    // Présences
    // --------------------------------------------------------
    presences: {
        /**
         * GET /api/presences/?employe_id=&zone_id=&date_debut=&date_fin=
         * params = { employe_id?, zone_id?, date_debut?, date_fin? }
         */
        getAll: (params = {}) => {
            const q = new URLSearchParams(params).toString();
            return apiCall(`/presences/${q ? '?' + q : ''}`);
        },

        /** GET /api/presences/summary/:id?date_debut=&date_fin= */
        getSummary: (id, params = {}) => {
            const q = new URLSearchParams(params).toString();
            return apiCall(`/presences/summary/${id}${q ? '?' + q : ''}`);
        },

        /** POST /api/presences/ → { message, id } */
        create: (data) =>
            apiCall('/presences/', 'POST', data)
    },

    // --------------------------------------------------------
    // Visiteurs
    // --------------------------------------------------------
    visiteurs: {
        /** GET /api/visiteurs/ → liste complète */
        getAll: () =>
            apiCall('/visiteurs/'),

        /** GET /api/visiteurs/:id → profil */
        getById: (id) =>
            apiCall(`/visiteurs/${id}`),

        /** GET /api/visiteurs/search?nom=&prenom= */
        search: (nom = '', prenom = '') =>
            apiCall(`/visiteurs/search?nom=${encodeURIComponent(nom)}&prenom=${encodeURIComponent(prenom)}`),

        /** POST /api/visiteurs/ → { message, id } ou { message, visiteur } */
        create: (data) =>
            apiCall('/visiteurs/', 'POST', data)
    },

    // --------------------------------------------------------
    // Visites (sessions)
    // --------------------------------------------------------
    visites: {
        /** GET /api/visites/active → visites EN_COURS */
        getActive: () =>
            apiCall('/visites/active'),

        /** GET /api/visites/visiteur/:id → historique d'un visiteur */
        getByVisiteur: (id) =>
            apiCall(`/visites/visiteur/${id}`),

        /** POST /api/visites/ → { message, session_id, carte_uid } */
        create: (data) =>
            apiCall('/visites/', 'POST', data),

        /** PATCH /api/visites/:id/close → { message } */
        close: (id) =>
            apiCall(`/visites/${id}/close`, 'PATCH'),

        /** PATCH /api/visites/expire → { message } */
        expireAll: () =>
            apiCall('/visites/expire', 'PATCH')
    },

    // --------------------------------------------------------
    // Zones
    // --------------------------------------------------------
    zones: {
        /** GET /api/zones/ → liste des zones actives */
        getAll: () =>
            apiCall('/zones/'),

        /** GET /api/zones/:id → détail */
        getById: (id) =>
            apiCall(`/zones/${id}`),

        /** POST /api/zones/ → { message, id } */
        create: (data) =>
            apiCall('/zones/', 'POST', data),

        /** PUT /api/zones/:id → { message } */
        update: (id, data) =>
            apiCall(`/zones/${id}`, 'PUT', data),

        /** PATCH /api/zones/:id/deactivate → { message } */
        deactivate: (id) =>
            apiCall(`/zones/${id}/deactivate`, 'PATCH')
    },

    // --------------------------------------------------------
    // Accès & Contrôle
    // --------------------------------------------------------
    acces: {
        /**
         * GET /api/acces/?zone_id=&employe_id=&date_debut=&date_fin=
         * params = { zone_id?, employe_id?, date_debut?, date_fin? }
         */
        getAll: (params = {}) => {
            const q = new URLSearchParams(params).toString();
            return apiCall(`/acces/${q ? '?' + q : ''}`);
        },

        /** POST /api/acces/verify/fingerprint → { accorde, employe } */
        verifyFingerprint: (fp_id, zone_id) =>
            apiCall('/acces/verify/fingerprint', 'POST', { fp_id, zone_id }),

        /** POST /api/acces/verify/rfid → { accorde } */
        verifyRfid: (uid, zone_id) =>
            apiCall('/acces/verify/rfid', 'POST', { uid, zone_id })
    },

    // --------------------------------------------------------
    // Cartes RFID
    // --------------------------------------------------------
    cartes: {
        /** GET /api/cartes/ → toutes les cartes */
        getAll: () =>
            apiCall('/cartes/'),

        /** GET /api/cartes/disponibles → cartes libres uniquement */
        getDisponibles: () =>
            apiCall('/cartes/disponibles'),

        /** GET /api/cartes/:id → détail */
        getById: (id) =>
            apiCall(`/cartes/${id}`),

        /** POST /api/cartes/ → { message, id } */
        create: (data) =>
            apiCall('/cartes/', 'POST', typeof data === 'string' ? { uid: data } : data),

        /** PATCH /api/cartes/:id/deactivate → { message } */
        deactivate: (id) =>
            apiCall(`/cartes/${id}/deactivate`, 'PATCH'),

        /** PATCH /api/cartes/:id/activate → { message } */
        activate: (id) =>
            apiCall(`/cartes/${id}/activate`, 'PATCH'),

        /** DELETE /api/cartes/:id → { message } */
        delete: (id) =>
            apiCall(`/cartes/${id}`, 'DELETE')
    },

    // --------------------------------------------------------
    // Rapports
    // --------------------------------------------------------
    rapports: {
        /** GET /api/rapports/dashboard → données temps réel */
        dashboard: () =>
            apiCall('/rapports/dashboard'),

        /** GET /api/rapports/employe/:id?mois=YYYY-MM */
        employe: (id, mois) =>
            apiCall(`/rapports/employe/${id}?mois=${mois}`),

        /**
         * GET /api/rapports/attendance?service=&date_debut=&date_fin=
         * params = { service?, date_debut, date_fin }
         */
        attendance: (params = {}) => {
            const q = new URLSearchParams(params).toString();
            return apiCall(`/rapports/attendance${q ? '?' + q : ''}`);
        },

        /** Alias pour la compatibilité avec rapports.html */
        getAttendance: (params = {}) => {
            const q = new URLSearchParams(params).toString();
            return apiCall(`/rapports/attendance${q ? '?' + q : ''}`);
        }
    },

    // --------------------------------------------------------
    // Utilisateurs (gestion des comptes)
    // --------------------------------------------------------
    utilisateurs: {
        /** POST /api/utilisateurs/ → { message, id } */
        create: (data) =>
            apiCall('/utilisateurs/', 'POST', data)
    }
};
