/**
 * admin.js — JS partagé pour l'espace Admin / RH
 * Gère l'affichage conditionnel du menu selon le rôle.
 */

// Masquer les éléments admin-only si l'utilisateur est RH
document.addEventListener('DOMContentLoaded', () => {
    const role = localStorage.getItem('silma_user_role');
    if (role === 'RH') {
        document.querySelectorAll('.admin-only').forEach(el => el.style.display = 'none');
    }
});
