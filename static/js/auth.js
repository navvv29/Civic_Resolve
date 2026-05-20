/* CivicResolve Secure — Authentication Flow */

document.addEventListener('DOMContentLoaded', () => {
    // If already logged in, redirect
    const user = getUser();
    if (user && localStorage.getItem('cr_token')) {
        redirectByRole(user.role);
        return;
    }

    initAuthTabs();
    loadRolesAndJurisdictions();
});

function initAuthTabs() {
    const tabs = document.querySelectorAll('.auth-tab');
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            const target = tab.dataset.tab;
            document.getElementById('login-form').classList.toggle('hidden', target !== 'login');
            document.getElementById('register-form').classList.toggle('hidden', target !== 'register');
        });
    });
}

async function loadRolesAndJurisdictions() {
    try {
        const [rolesData, jurisData] = await Promise.all([
            api.get('/api/config/roles'),
            api.get('/api/config/jurisdictions')
        ]);

        const roleSelect = document.getElementById('reg-role');
        if (roleSelect && rolesData.roles) {
            roleSelect.innerHTML = '';
            for (const [key, val] of Object.entries(rolesData.roles)) {
                roleSelect.innerHTML += `<option value="${key}">${val.label}</option>`;
            }
        }

        const jurisSelect = document.getElementById('reg-jurisdiction');
        if (jurisSelect && jurisData.jurisdictions) {
            jurisSelect.innerHTML = '<option value="">-- Select Jurisdiction --</option>';
            jurisData.jurisdictions.forEach(j => {
                jurisSelect.innerHTML += `<option value="${j}">${j}</option>`;
            });
        }
    } catch (e) {
        console.error('Failed to load config:', e);
    }
}

async function handleLogin(e) {
    e.preventDefault();
    const btn = e.target.querySelector('button[type="submit"]');
    btn.classList.add('btn-loading');

    try {
        const data = await api.post('/api/auth/login', {
            username: document.getElementById('login-username').value,
            password: document.getElementById('login-password').value
        });
        localStorage.setItem('cr_token', data.token);
        localStorage.setItem('cr_user', JSON.stringify(data.user));
        showToast('Login successful!', 'success');
        setTimeout(() => redirectByRole(data.user.role), 500);
    } catch (err) {
        showToast(err.message, 'error');
    } finally {
        btn.classList.remove('btn-loading');
    }
}

async function handleRegister(e) {
    e.preventDefault();
    const btn = e.target.querySelector('button[type="submit"]');
    btn.classList.add('btn-loading');

    const password = document.getElementById('reg-password').value;
    const confirm = document.getElementById('reg-confirm').value;
    if (password !== confirm) {
        showToast('Passwords do not match', 'error');
        btn.classList.remove('btn-loading');
        return;
    }

    try {
        const data = await api.post('/api/auth/register', {
            username: document.getElementById('reg-username').value,
            password: password,
            full_name: document.getElementById('reg-fullname').value,
            role: document.getElementById('reg-role').value,
            jurisdiction: document.getElementById('reg-jurisdiction').value
        });
        localStorage.setItem('cr_token', data.token);
        localStorage.setItem('cr_user', JSON.stringify(data.user));
        showToast('Registration successful!', 'success');
        setTimeout(() => redirectByRole(data.user.role), 500);
    } catch (err) {
        showToast(err.message, 'error');
    } finally {
        btn.classList.remove('btn-loading');
    }
}

function redirectByRole(role) {
    const routes = {
        citizen: '/citizen',
        local_officer: '/dashboard/local',
        district_authority: '/dashboard/district',
        state_department: '/dashboard/state',
        central_oversight: '/dashboard/central',
        system_admin: '/dashboard/admin'
    };
    window.location.href = routes[role] || '/citizen';
}
