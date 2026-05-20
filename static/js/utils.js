/* CivicResolve Secure — Shared Utilities */
const API_BASE = '';

const api = {
    async request(method, url, body = null) {
        const headers = { 'Content-Type': 'application/json' };
        const token = localStorage.getItem('cr_token');
        if (token) headers['Authorization'] = `Bearer ${token}`;

        const opts = { method, headers };
        if (body) opts.body = JSON.stringify(body);

        const res = await fetch(API_BASE + url, opts);
        const data = await res.json();
        if (!res.ok) {
            if (res.status === 401) {
                localStorage.removeItem('cr_token');
                localStorage.removeItem('cr_user');
                window.location.href = '/';
            }
            throw new Error(data.error || 'Request failed');
        }
        return data;
    },
    async upload(url, formData) {
        const token = localStorage.getItem('cr_token');
        const res = await fetch(API_BASE + url, {
            method: 'POST',
            headers: { 'Authorization': 'Bearer ' + (token || '') },
            body: formData
        });
        const data = await res.json();
        if (!res.ok) {
            if (res.status === 401) {
                localStorage.removeItem('cr_token');
                localStorage.removeItem('cr_user');
                window.location.href = '/';
            }
            throw new Error(data.error || 'Upload failed');
        }
        return data;
    },
    async downloadBlob(url) {
        const token = localStorage.getItem('cr_token');
        const res = await fetch(API_BASE + url, {
            headers: { 'Authorization': 'Bearer ' + (token || '') }
        });
        if (!res.ok) {
            if (res.status === 401) {
                localStorage.removeItem('cr_token');
                localStorage.removeItem('cr_user');
                window.location.href = '/';
            }
            throw new Error('Download failed');
        }
        return res.blob();
    },
    get: (url) => api.request('GET', url),
    post: (url, body) => api.request('POST', url, body),
    put: (url, body) => api.request('PUT', url, body),
    delete: (url) => api.request('DELETE', url),
};

function getUser() {
    const u = localStorage.getItem('cr_user');
    return u ? JSON.parse(u) : null;
}

function requireAuth() {
    if (!localStorage.getItem('cr_token')) {
        window.location.href = '/';
        return false;
    }
    return true;
}

function logout() {
    localStorage.removeItem('cr_token');
    localStorage.removeItem('cr_user');
    window.location.href = '/';
}

function showToast(message, type = 'info') {
    let container = document.getElementById('toast-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'toast-container';
        document.body.appendChild(container);
    }
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    container.appendChild(toast);
    setTimeout(() => { toast.style.opacity = '0'; setTimeout(() => toast.remove(), 300); }, 4000);
}

function priorityBadge(p) {
    return `<span class="badge badge-${p || 'medium'}">${(p || 'medium').toUpperCase()}</span>`;
}

function statusBadge(s) {
    const label = (s || 'submitted').replace(/_/g, ' ');
    return `<span class="badge badge-${s || 'submitted'}">${label.toUpperCase()}</span>`;
}

function timeAgo(dateStr) {
    if (!dateStr) return '';
    const d = new Date(dateStr + 'Z');
    const now = new Date();
    const diff = Math.floor((now - d) / 1000);
    if (diff < 60) return 'just now';
    if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
    if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
    return `${Math.floor(diff / 86400)}d ago`;
}

function formatDate(dateStr) {
    if (!dateStr) return '';
    return new Date(dateStr + 'Z').toLocaleDateString('en-IN', {
        day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit'
    });
}

function initSidebar(user) {
    const el = document.getElementById('sidebar-user-name');
    if (el) el.textContent = user.full_name || user.username;
    const rl = document.getElementById('sidebar-user-role');
    if (rl) rl.textContent = user.role_label || user.role;
    const av = document.getElementById('sidebar-user-avatar');
    if (av) av.textContent = (user.full_name || user.username || 'U')[0].toUpperCase();

    // Mobile toggle
    const toggle = document.getElementById('mobile-toggle');
    const sidebar = document.querySelector('.sidebar');
    if (toggle && sidebar) {
        toggle.addEventListener('click', () => sidebar.classList.toggle('open'));
    }
}
