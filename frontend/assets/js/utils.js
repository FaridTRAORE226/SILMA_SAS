/**
 * SILMA SAS — utils.js
 * Fonctions utilitaires partagées par toutes les pages.
 */

const utils = {

    /* ---- Dates ---- */
    formatDate(str) {
        if (!str) return '—';
        return new Date(str).toLocaleDateString('fr-FR', { day:'2-digit', month:'2-digit', year:'numeric' });
    },
    formatTime(str) {
        if (!str) return '—';
        return new Date(str).toLocaleTimeString('fr-FR', { hour:'2-digit', minute:'2-digit' });
    },
    formatDateTime(str) {
        if (!str) return '—';
        return `${utils.formatDate(str)} ${utils.formatTime(str)}`;
    },
    today() {
        return new Date().toISOString().split('T')[0];
    },
    currentMonth() {
        return new Date().toISOString().slice(0, 7);
    },
    firstDayOfMonth() {
        const d = new Date();
        return new Date(d.getFullYear(), d.getMonth(), 1).toISOString().split('T')[0];
    },

    /* ---- Toasts ---- */
    showToast(message, type = 'info', duration = 5000) {
        const icons = { success: '✓', error: '✕', warning: '⚠', info: 'ℹ' };
        const container = document.getElementById('toast-container');
        if (!container) return;
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.innerHTML = `<span style="font-size:16px;font-weight:700">${icons[type]||'ℹ'}</span><span>${message}</span>`;
        container.appendChild(toast);
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transition = 'opacity 200ms';
            setTimeout(() => toast.remove(), 200);
        }, duration);
    },

    /* ---- Sidebar ---- */
    toggleSidebar() {
        const sidebar = document.getElementById('sidebar');
        const main    = document.getElementById('main-content');
        if (!sidebar) return;
        // Mobile (<= 480px) : slide-in avec overlay
        if (window.innerWidth <= 480) {
            const overlay = document.querySelector('.sidebar-overlay');
            const isOpen  = sidebar.classList.contains('mobile-open');
            sidebar.classList.toggle('mobile-open', !isOpen);
            overlay?.classList.toggle('active', !isOpen);
            return;
        }
        // Desktop : comportement classique
        sidebar.classList.toggle('closed');
        main?.classList.toggle('expanded');
        localStorage.setItem('silma_sidebar', sidebar.classList.contains('closed') ? '0' : '1');
    },
    restoreSidebar() {
        const state   = localStorage.getItem('silma_sidebar');
        const sidebar = document.getElementById('sidebar');
        const main    = document.getElementById('main-content');
        if (!sidebar) return;
        if (state === '0') {
            sidebar.classList.add('closed');
            main?.classList.add('expanded');
        }
    },
    setActiveSidebarLink() {
        const current = window.location.pathname.split('/').pop();
        document.querySelectorAll('.nav-link').forEach(link => {
            const href = (link.getAttribute('href') || '').split('/').pop();
            if (href === current) link.classList.add('active');
        });
    },

    /* ---- Modals ---- */
    openModal(id) {
        const el = document.getElementById(id);
        if (!el) return;
        el.style.display = 'flex';
        document.body.style.overflow = 'hidden';
    },
    closeModal(id) {
        const el = document.getElementById(id);
        if (!el) return;
        el.style.display = 'none';
        document.body.style.overflow = '';
    },

    /* ---- Tables ---- */
    showEmptyTable(tbody, cols, msg = 'Aucune donnée') {
        if (!tbody) return;
        tbody.innerHTML = `<tr><td colspan="${cols}" class="table-empty">${msg}</td></tr>`;
    },
    showTableLoader(tbody, cols) {
        if (!tbody) return;
        tbody.innerHTML = `<tr><td colspan="${cols}" class="table-empty"><span class="loader-spinner"></span></td></tr>`;
    },

    /* ---- Badges ---- */
    badgePresence(r) {
        const m = { PRESENT:'success', ABSENT:'danger', INCONNU:'muted' };
        const l = { PRESENT:'Présent', ABSENT:'Absent', INCONNU:'Inconnu' };
        return `<span class="badge badge-${m[r]||'muted'}">${l[r]||r}</span>`;
    },
    badgeConge(s) {
        const m = { EN_ATTENTE:'warning', APPROUVEE:'success', REFUSEE:'danger' };
        const l = { EN_ATTENTE:'En attente', APPROUVEE:'Approuvée', REFUSEE:'Refusée' };
        return `<span class="badge badge-${m[s]||'muted'}">${l[s]||s}</span>`;
    },
    badgeTypeConge(t) {
        const l = { ANNUEL:'Annuel', MALADIE:'Maladie', EXCEPTIONNEL:'Exceptionnel' };
        return `<span class="badge badge-secondary">${l[t]||t}</span>`;
    },
    badgeVisite(s) {
        const m = { EN_COURS:'secondary', TERMINEE:'success', EXPIREE:'danger' };
        const l = { EN_COURS:'En cours', TERMINEE:'Terminée', EXPIREE:'Expirée' };
        return `<span class="badge badge-${m[s]||'muted'}">${l[s]||s}</span>`;
    },
    badgeAcces(r) {
        return r === 'AUTORISE'
            ? `<span class="badge badge-success">Autorisé</span>`
            : `<span class="badge badge-danger">Refusé</span>`;
    },
    badgeMethode(m) {
        return m === 'EMPREINTE'
            ? `<span class="badge badge-primary">Empreinte</span>`
            : `<span class="badge badge-secondary">RFID</span>`;
    },
    badgeNiveau(n) {
        const l = {1:'Standard', 2:'Superviseur', 3:'Admin'};
        const m = {1:'muted', 2:'warning', 3:'danger'};
        return `<span class="badge badge-${m[n]||'muted'}">${l[n]||'N'+n}</span>`;
    },

    /* ---- Divers ---- */
    debounce(fn, delay = 400) {
        let t;
        return (...args) => { clearTimeout(t); t = setTimeout(() => fn(...args), delay); };
    },
    initials(str) {
        if (!str) return '?';
        return str.split(' ').map(w => w[0]).join('').toUpperCase().slice(0, 2);
    },
    /** Construit un Map id→nom depuis un tableau d'objets */
    buildLookup(arr, keyField = 'id', valField = 'nom') {
        const map = {};
        (arr || []).forEach(item => { map[item[keyField]] = item[valField]; });
        return map;
    },

    /* ---- Init global (à appeler sur chaque page interne) ---- */
    init() {
        utils.restoreSidebar();
        utils.setActiveSidebarLink();
        // Fermer les modals en cliquant sur l'overlay
        document.querySelectorAll('.modal-overlay').forEach(overlay => {
            overlay.addEventListener('click', e => {
                if (e.target === overlay) utils.closeModal(overlay.id);
            });
        });
    }
};

/* ---- Expose globalement pour les onclick="" dans le HTML ---- */
function toggleSidebar() { utils.toggleSidebar(); }
function openModal(id)   { utils.openModal(id); }
function closeModal(id)  { utils.closeModal(id); }
