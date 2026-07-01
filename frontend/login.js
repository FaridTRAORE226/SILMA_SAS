/**
 * SILMA — login.js
 * Logique de la page de connexion.
 */

// Rediriger si déjà connecté
(function checkAlreadyLogged() {
    const token = localStorage.getItem('silma_token');
    const role  = localStorage.getItem('silma_user_role');
    if (!token) return;
    try {
        const b64     = token.split('.')[1].replace(/-/g,'+').replace(/_/g,'/');
        const payload = JSON.parse(atob(b64.padEnd(b64.length + (4 - b64.length % 4) % 4, '=')));
        if (payload.exp && Date.now() < payload.exp * 1000) {
            const redirects = { ADMIN:'/admin/dashboard.html', RH:'/admin/dashboard.html', EMPLOYE:'/employe/dashboard.html', ACCUEIL:'/accueil/dashboard.html' };
            if (role && redirects[role]) window.location.href = redirects[role];
        }
    } catch {}
})();

async function handleLogin() {
    const username  = document.getElementById('username').value.trim();
    const password  = document.getElementById('password').value;
    const errEl     = document.getElementById('login-error');
    const btnText   = document.getElementById('btn-text');
    const btnLoader = document.getElementById('btn-loader');
    const btn       = document.getElementById('btn-login');

    errEl.classList.remove('show');

    if (!username || !password) {
        errEl.textContent = 'Veuillez remplir tous les champs.';
        errEl.classList.add('show');
        return;
    }

    btn.disabled = true;
    btnText.classList.add('hidden');
    btnLoader.classList.remove('hidden');

    const result = await login(username, password);

    if (!result.success) {
        errEl.textContent = result.message || 'Identifiants incorrects.';
        errEl.classList.add('show');
        btn.disabled = false;
        btnText.classList.remove('hidden');
        btnLoader.classList.add('hidden');
    }
    // Si succès, login() redirige automatiquement
}

function togglePassword() {
    const input = document.getElementById('password');
    const icon  = document.getElementById('pwd-icon');
    if (input.type === 'password') { input.type = 'text';     icon.textContent = '🙈'; }
    else                           { input.type = 'password'; icon.textContent = '👁'; }
}

// Valider avec Entrée
document.addEventListener('keydown', e => {
    if (e.key === 'Enter') handleLogin();
});
