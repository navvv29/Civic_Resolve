/* Shared Logic for Features: Fraud Detection, Duplicates, and Departments */

// --- FRAUD DETECTION ---
let fraudData = null;
let activeFraudFilter = 'flagged';

async function loadFraudReport() {
    const list = document.getElementById('fraud-list');
    const summary = document.getElementById('fraud-summary');
    list.innerHTML = '<div class="loading-spinner"><div class="spinner"></div></div>';
    try {
        fraudData = await api.get('/api/analytics/fraud-report');
        renderFraudStats();
        filterFraud(activeFraudFilter);
    } catch (err) {
        list.innerHTML = `<div class="empty-state"><h3>Error</h3><p>${err.message}</p></div>`;
    }
}

function renderFraudStats() {
    if (!fraudData) return;
    const s = fraudData.summary;
    const summary = document.getElementById('fraud-stats');
    if (!summary) return;
    summary.innerHTML = `
        <div class="stat-card ${activeFraudFilter === 'all' ? 'stat-active' : ''}" onclick="filterFraud('all')" style="cursor:pointer">
            <div class="stat-icon blue">🔎</div><div class="stat-info"><h3>${s.total_analyzed || 0}</h3><p>Analyzed</p></div>
        </div>
        <div class="stat-card ${activeFraudFilter === 'flagged' ? 'stat-active' : ''}" onclick="filterFraud('flagged')" style="cursor:pointer">
            <div class="stat-icon amber">⚠️</div><div class="stat-info"><h3>${s.flagged || 0}</h3><p>Flagged</p></div>
        </div>
        <div class="stat-card ${activeFraudFilter === 'high' ? 'stat-active' : ''}" onclick="filterFraud('high')" style="cursor:pointer">
            <div class="stat-icon red">🚨</div><div class="stat-info"><h3>${s.high_risk || 0}</h3><p>High Risk</p></div>
        </div>
        <div class="stat-card ${activeFraudFilter === 'clean' ? 'stat-active' : ''}" onclick="filterFraud('clean')" style="cursor:pointer">
            <div class="stat-icon green">✅</div><div class="stat-info"><h3>${s.total_analyzed - s.flagged}</h3><p>Clean</p></div>
        </div>
    `;
}

function filterFraud(type) {
    activeFraudFilter = type;
    renderFraudStats();
    const list = document.getElementById('fraud-list');
    if (!list) return;

    let items = [];
    if (type === 'all') {
        items = fraudData.all_complaints || [];
    } else if (type === 'flagged') {
        items = fraudData.flagged_complaints || [];
    } else if (type === 'high') {
        items = (fraudData.flagged_complaints || []).filter(f => f.risk_level === 'high');
    } else if (type === 'clean') {
        items = (fraudData.all_complaints || []).filter(f => !f.is_flagged);
    }

    if (!items.length) {
        const labels = { all: 'No complaints', flagged: 'No fraud detected', high: 'No high risk cases', clean: 'No clean complaints' };
        list.innerHTML = `<div class="empty-state"><div class="es-icon">✅</div><h3>${labels[type]}</h3><p>Nothing to show for this filter.</p></div>`;
        return;
    }

    list.innerHTML = items.map(f => `
        <div class="complaint-card" onclick="typeof openAction === 'function' && openAction(${f.complaint_id})" style="cursor:pointer">
            <div class="cc-top">
                <span class="cc-id">#CR-${String(f.complaint_id).padStart(5, '0')}</span>
                <div class="flex gap-1">
                    <span class="badge ${f.is_flagged ? (f.risk_level === 'high' ? 'badge-critical' : f.risk_level === 'medium' ? 'badge-medium' : 'badge-low') : 'badge-low'}">
                        ${f.is_flagged ? f.risk_level.toUpperCase() + ' RISK' : 'CLEAN'}
                    </span>
                    <span class="badge badge-medium">${(f.fraud_score * 100).toFixed(0)}% score</span>
                </div>
            </div>
            <div class="cc-text">${f.complaint_text}</div>
            <div class="cc-meta">
                ${(f.flags && f.flags.length) ? f.flags.map(flag => `<span style="color:var(--warning)">⚠ ${flag}</span>`).join('') : '<span style="color:var(--success)">✓ No issues detected</span>'}
            </div>
        </div>
    `).join('');
}

// --- DUPLICATES ---
let dupeData = null;
let activeDupeFilter = 'groups';

async function loadDuplicates() {
    const list = document.getElementById('duplicates-list');
    list.innerHTML = '<div class="loading-spinner"><div class="spinner"></div></div>';
    try {
        dupeData = await api.get('/api/analytics/duplicates');
        renderDupeStats();
        filterDuplicates(activeDupeFilter);
    } catch (err) {
        list.innerHTML = `<div class="empty-state"><h3>Error</h3><p>${err.message}</p></div>`;
    }
}

function renderDupeStats() {
    if (!dupeData) return;
    const totalDupes = dupeData.duplicate_groups.reduce((sum, g) => sum + g.count, 0);
    const summary = document.getElementById('duplicate-stats');
    if (!summary) return;
    summary.innerHTML = `
        <div class="stat-card ${activeDupeFilter === 'groups' ? 'stat-active' : ''}" onclick="filterDuplicates('groups')" style="cursor:pointer">
            <div class="stat-icon amber">📋</div><div class="stat-info"><h3>${dupeData.total_groups}</h3><p>Duplicate Groups</p></div>
        </div>
        <div class="stat-card ${activeDupeFilter === 'all' ? 'stat-active' : ''}" onclick="filterDuplicates('all')" style="cursor:pointer">
            <div class="stat-icon red">📄</div><div class="stat-info"><h3>${totalDupes}</h3><p>Total Duplicates</p></div>
        </div>
    `;
}

function filterDuplicates(type) {
    activeDupeFilter = type;
    renderDupeStats();
    const list = document.getElementById('duplicates-list');
    if (!list) return;

    if (!dupeData.duplicate_groups.length) {
        list.innerHTML = '<div class="empty-state"><div class="es-icon">✅</div><h3>No duplicates found</h3><p>All complaints appear unique.</p></div>';
        return;
    }

    if (type === 'groups') {
        // Show grouped view
        list.innerHTML = dupeData.duplicate_groups.map(g => `
            <div class="card mb-2">
                <div class="card-header">
                    <span class="card-title">Duplicate Group #${g.group_id} — ${g.category}</span>
                    <div class="flex gap-1">
                        <span class="badge badge-medium">${g.count} complaints</span>
                        <span class="badge badge-low">${(g.avg_similarity * 100).toFixed(0)}% avg similarity</span>
                    </div>
                </div>
                <p class="text-xs text-muted mb-1">Keywords: ${g.keywords}</p>
                ${g.members.map(m => `
                    <div style="padding:0.5rem 0;border-bottom:1px solid var(--glass-border);cursor:pointer" class="text-sm" onclick="typeof openAction === 'function' && openAction(${m.id})">
                        <div class="flex gap-1 mb-1">
                            <span class="cc-id">#CR-${String(m.id).padStart(5, '0')}</span>
                            ${m.is_original ? '<span class="badge badge-low">Original</span>' :
                `<span class="badge badge-medium">${(m.similarity * 100).toFixed(0)}% match</span>`}
                            ${m.same_user ? '<span class="badge badge-critical">Same User</span>' : ''}
                            ${priorityBadge(m.priority)} ${statusBadge(m.status)}
                        </div>
                        <div class="text-muted">${m.text}</div>
                    </div>
                `).join('')}
            </div>
        `).join('');
    } else {
        // Flat list of all duplicate complaints
        const allMembers = [];
        dupeData.duplicate_groups.forEach(g => {
            g.members.forEach(m => {
                allMembers.push({ ...m, group_id: g.group_id, category: g.category, avg_similarity: g.avg_similarity });
            });
        });
        list.innerHTML = allMembers.map(m => `
            <div class="complaint-card" onclick="typeof openAction === 'function' && openAction(${m.id})" style="cursor:pointer">
                <div class="cc-top">
                    <span class="cc-id">#CR-${String(m.id).padStart(5, '0')}</span>
                    <div class="flex gap-1">
                        <span class="badge badge-medium">Group #${m.group_id}</span>
                        ${m.is_original ? '<span class="badge badge-low">Original</span>' :
                `<span class="badge badge-medium">${(m.similarity * 100).toFixed(0)}% match</span>`}
                        ${priorityBadge(m.priority)} ${statusBadge(m.status)}
                    </div>
                </div>
                <div class="cc-text">${m.text}</div>
                <div class="cc-meta">
                    <span>📁 ${m.category}</span>
                </div>
            </div>
        `).join('');
    }
}

// --- DEPARTMENTS ---
const DEPARTMENTS = {
    'KSEB (Electricity)': { icon: '⚡', color: '#f59e0b', categories: ['Electricity & Lighting'] },
    'KWA (Water Authority)': { icon: '💧', color: '#3b82f6', categories: ['Water & Sanitation'] },
    'Local Body': { icon: '🏛️', color: '#8b5cf6', categories: ['General Administration', 'Waste Management'] },
    'Food Safety': { icon: '🍽️', color: '#ef4444', categories: ['Food Safety'] },
    'Civil Supplies': { icon: '📦', color: '#6366f1', categories: ['Civil Supplies'] },
    'Revenue': { icon: '📊', color: '#14b8a6', categories: ['Revenue', 'Land & Property'] },
    'Transport': { icon: '🚌', color: '#f97316', categories: ['Roads & Transport'] },
    'Education & Welfare': { icon: '🎓', color: '#06b6d4', categories: ['Education & Welfare'] },
    'Health': { icon: '🏥', color: '#ec4899', categories: ['Health', 'Public Safety'] },
};

let activeDept = 'all';
let activeDeptSub = 'all'; // sub-filter within a department

function loadDepartments() {
    renderDeptCards();
    filterByDept(activeDept);
}

function renderDeptCards() {
    const container = document.getElementById('dept-cards');
    if (!container) return;

    // Ensure allComplaints exists
    if (typeof allComplaints === 'undefined') return;

    // Count complaints per department
    const deptCounts = {};
    let totalAssigned = 0;
    Object.entries(DEPARTMENTS).forEach(([deptName, dept]) => {
        const count = allComplaints.filter(c => dept.categories.includes(c.category)).length;
        deptCounts[deptName] = count;
        totalAssigned += count;
    });
    const unassigned = allComplaints.length - totalAssigned;

    let html = `
        <div class="stat-card ${activeDept === 'all' ? 'stat-active' : ''}" onclick="filterByDept('all')" style="cursor:pointer">
            <div class="stat-icon blue">🏢</div>
            <div class="stat-info"><h3>${allComplaints.length}</h3><p>All Departments</p></div>
        </div>
    `;
    Object.entries(DEPARTMENTS).forEach(([deptName, dept]) => {
        const count = deptCounts[deptName];
        html += `
            <div class="stat-card ${activeDept === deptName ? 'stat-active' : ''}" onclick="filterByDept('${deptName}')" style="cursor:pointer">
                <div class="stat-icon" style="background:${dept.color}20;color:${dept.color}">${dept.icon}</div>
                <div class="stat-info"><h3>${count}</h3><p>${deptName}</p></div>
            </div>
        `;
    });
    if (unassigned > 0) {
        html += `
            <div class="stat-card ${activeDept === 'other' ? 'stat-active' : ''}" onclick="filterByDept('other')" style="cursor:pointer">
                <div class="stat-icon" style="background:#6b728020;color:#6b7280">📁</div>
                <div class="stat-info"><h3>${unassigned}</h3><p>Other</p></div>
            </div>
        `;
    }
    container.innerHTML = html;
}

function filterByDept(deptName) {
    activeDept = deptName;
    activeDeptSub = 'all';
    const cardsContainer = document.getElementById('dept-cards');
    const heading = document.getElementById('dept-heading');
    const title = document.getElementById('dept-title');
    const list = document.getElementById('dept-list');

    if (typeof allComplaints === 'undefined' || !list) return;

    if (deptName === 'all') {
        // Show department overview cards
        renderDeptCards();
        heading.style.display = 'none';
        // Show all complaints in a simple list
        renderDeptQueue(allComplaints);
        return;
    }

    // Get filtered complaints for this department
    let filtered;
    let deptLabel, deptIcon, deptColor;
    if (deptName === 'other') {
        const allCats = Object.values(DEPARTMENTS).flatMap(d => d.categories);
        filtered = allComplaints.filter(c => !allCats.includes(c.category));
        deptLabel = 'Other / Unassigned';
        deptIcon = '📁';
        deptColor = '#6b7280';
    } else {
        const dept = DEPARTMENTS[deptName];
        filtered = allComplaints.filter(c => dept.categories.includes(c.category));
        deptLabel = deptName;
        deptIcon = dept.icon;
        deptColor = dept.color;
    }

    // Compute sub-stats
    const pending = filtered.filter(c => c.status === 'submitted' || c.status === 'under_review');
    const resolved = filtered.filter(c => c.status === 'resolved' || c.status === 'closed');
    const critical = filtered.filter(c => c.priority === 'critical' || c.priority === 'emergency');

    // Render sub-dashboard cards
    cardsContainer.innerHTML = `
        <div class="stat-card" onclick="filterByDept('all')" style="cursor:pointer;border-color:${deptColor}40">
            <div class="stat-icon" style="background:${deptColor}20;color:${deptColor}">←</div>
            <div class="stat-info"><h3 style="font-size:0.85rem">Back</h3><p>All Depts</p></div>
        </div>
        <div class="stat-card ${activeDeptSub === 'all' ? 'stat-active' : ''}" onclick="filterDeptQueue('all')" style="cursor:pointer">
            <div class="stat-icon" style="background:${deptColor}20;color:${deptColor}">${deptIcon}</div>
            <div class="stat-info"><h3>${filtered.length}</h3><p>Total Cases</p></div>
        </div>
        <div class="stat-card ${activeDeptSub === 'pending' ? 'stat-active' : ''}" onclick="filterDeptQueue('pending')" style="cursor:pointer">
            <div class="stat-icon amber">⏳</div>
            <div class="stat-info"><h3>${pending.length}</h3><p>Pending</p></div>
        </div>
        <div class="stat-card ${activeDeptSub === 'resolved' ? 'stat-active' : ''}" onclick="filterDeptQueue('resolved')" style="cursor:pointer">
            <div class="stat-icon green">✅</div>
            <div class="stat-info"><h3>${resolved.length}</h3><p>Resolved</p></div>
        </div>
        <div class="stat-card ${activeDeptSub === 'critical' ? 'stat-active' : ''}" onclick="filterDeptQueue('critical')" style="cursor:pointer">
            <div class="stat-icon red">🚨</div>
            <div class="stat-info"><h3>${critical.length}</h3><p>Critical</p></div>
        </div>
    `;

    heading.style.display = 'block';
    title.textContent = `${deptIcon} ${deptLabel} — Complaint Queue`;

    // Show complaints
    renderDeptQueue(filtered);
}

function filterDeptQueue(subType) {
    activeDeptSub = subType;
    // Re-render with same dept to update stat highlight
    const deptName = activeDept;
    let filtered;
    if (deptName === 'other') {
        const allCats = Object.values(DEPARTMENTS).flatMap(d => d.categories);
        filtered = allComplaints.filter(c => !allCats.includes(c.category));
    } else {
        const dept = DEPARTMENTS[deptName];
        filtered = allComplaints.filter(c => dept.categories.includes(c.category));
    }

    // Apply sub-filter
    let display;
    if (subType === 'pending') {
        display = filtered.filter(c => c.status === 'submitted' || c.status === 'under_review');
    } else if (subType === 'resolved') {
        display = filtered.filter(c => c.status === 'resolved' || c.status === 'closed');
    } else if (subType === 'critical') {
        display = filtered.filter(c => c.priority === 'critical' || c.priority === 'emergency');
    } else {
        display = filtered;
    }

    // Update stat card active state
    const deptInfo = deptName === 'other'
        ? { icon: '📁', color: '#6b7280' }
        : DEPARTMENTS[deptName];
    const pending = filtered.filter(c => c.status === 'submitted' || c.status === 'under_review');
    const resolved = filtered.filter(c => c.status === 'resolved' || c.status === 'closed');
    const critical = filtered.filter(c => c.priority === 'critical' || c.priority === 'emergency');

    document.getElementById('dept-cards').innerHTML = `
        <div class="stat-card" onclick="filterByDept('all')" style="cursor:pointer;border-color:${deptInfo.color}40">
            <div class="stat-icon" style="background:${deptInfo.color}20;color:${deptInfo.color}">←</div>
            <div class="stat-info"><h3 style="font-size:0.85rem">Back</h3><p>All Depts</p></div>
        </div>
        <div class="stat-card ${activeDeptSub === 'all' ? 'stat-active' : ''}" onclick="filterDeptQueue('all')" style="cursor:pointer">
            <div class="stat-icon" style="background:${deptInfo.color}20;color:${deptInfo.color}">${deptInfo.icon}</div>
            <div class="stat-info"><h3>${filtered.length}</h3><p>Total Cases</p></div>
        </div>
        <div class="stat-card ${activeDeptSub === 'pending' ? 'stat-active' : ''}" onclick="filterDeptQueue('pending')" style="cursor:pointer">
            <div class="stat-icon amber">⏳</div>
            <div class="stat-info"><h3>${pending.length}</h3><p>Pending</p></div>
        </div>
        <div class="stat-card ${activeDeptSub === 'resolved' ? 'stat-active' : ''}" onclick="filterDeptQueue('resolved')" style="cursor:pointer">
            <div class="stat-icon green">✅</div>
            <div class="stat-info"><h3>${resolved.length}</h3><p>Resolved</p></div>
        </div>
        <div class="stat-card ${activeDeptSub === 'critical' ? 'stat-active' : ''}" onclick="filterDeptQueue('critical')" style="cursor:pointer">
            <div class="stat-icon red">🚨</div>
            <div class="stat-info"><h3>${critical.length}</h3><p>Critical</p></div>
        </div>
    `;

    // Update heading
    const headingLabels = { all: 'Complaint Queue', pending: 'Pending Cases', resolved: 'Resolved Cases', critical: 'Critical Issues' };
    const deptLabel = deptName === 'other' ? 'Other' : deptName;
    document.getElementById('dept-title').textContent = `${deptInfo.icon} ${deptLabel} — ${headingLabels[subType] || 'Complaint Queue'}`;

    renderDeptQueue(display);
}

function renderDeptQueue(complaints) {
    const list = document.getElementById('dept-list');
    if (!complaints.length) {
        list.innerHTML = '<div class="empty-state"><div class="es-icon">📭</div><h3>No complaints</h3><p>No complaints match this filter.</p></div>';
        return;
    }

    list.innerHTML = complaints.map(c => `
        <div class="complaint-card" onclick="typeof openAction === 'function' && openAction(${c.id})" style="cursor:pointer">
            <div class="cc-top">
                <span class="cc-id">#CR-${String(c.id).padStart(5, '0')}</span>
                <div class="flex gap-1">
                    ${priorityBadge(c.priority)} ${statusBadge(c.status)}
                    <span class="badge badge-medium">${c.category || 'Uncategorized'}</span>
                </div>
            </div>
            <div class="cc-text">${(c.text || c.anonymized_text || '').substring(0, 200)}</div>
            <div class="cc-meta">
                ${c.location ? `<span>📍 ${c.location}</span>` : ''}
                <span>⏱ ${timeAgo(c.created_at)}</span>
            </div>
        </div>
    `).join('');
}
