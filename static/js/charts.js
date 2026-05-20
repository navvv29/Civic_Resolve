/* CivicResolve Secure — Canvas Chart Rendering */

const CHART_COLORS = [
    '#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6',
    '#06b6d4', '#ec4899', '#f97316', '#14b8a6', '#6366f1'
];

function drawBarChart(canvasId, labels, values, title = '') {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const W = canvas.width = canvas.parentElement.clientWidth;
    const H = canvas.height = 300;
    const pad = { top: 40, right: 20, bottom: 60, left: 50 };
    const chartW = W - pad.left - pad.right;
    const chartH = H - pad.top - pad.bottom;

    ctx.clearRect(0, 0, W, H);

    // Title
    if (title) {
        ctx.fillStyle = '#e2e8f0';
        ctx.font = '600 13px Inter, sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText(title, W / 2, 20);
    }

    if (!values.length) return;
    const max = Math.max(...values, 1);

    // Grid lines
    ctx.strokeStyle = 'rgba(71, 85, 105, 0.3)';
    ctx.lineWidth = 1;
    for (let i = 0; i <= 4; i++) {
        const y = pad.top + (chartH / 4) * i;
        ctx.beginPath();
        ctx.moveTo(pad.left, y);
        ctx.lineTo(W - pad.right, y);
        ctx.stroke();
        ctx.fillStyle = '#64748b';
        ctx.font = '11px Inter';
        ctx.textAlign = 'right';
        ctx.fillText(Math.round(max - (max / 4) * i), pad.left - 8, y + 4);
    }

    // Bars
    const barW = Math.min(chartW / labels.length * 0.6, 50);
    const gap = chartW / labels.length;

    labels.forEach((label, i) => {
        const x = pad.left + gap * i + (gap - barW) / 2;
        const barH = (values[i] / max) * chartH;
        const y = pad.top + chartH - barH;

        // Gradient bar
        const grad = ctx.createLinearGradient(x, y, x, pad.top + chartH);
        grad.addColorStop(0, CHART_COLORS[i % CHART_COLORS.length]);
        grad.addColorStop(1, CHART_COLORS[i % CHART_COLORS.length] + '40');
        ctx.fillStyle = grad;

        // Rounded top
        const r = Math.min(4, barW / 2);
        ctx.beginPath();
        ctx.moveTo(x + r, y);
        ctx.lineTo(x + barW - r, y);
        ctx.quadraticCurveTo(x + barW, y, x + barW, y + r);
        ctx.lineTo(x + barW, pad.top + chartH);
        ctx.lineTo(x, pad.top + chartH);
        ctx.lineTo(x, y + r);
        ctx.quadraticCurveTo(x, y, x + r, y);
        ctx.fill();

        // Value on top
        ctx.fillStyle = '#e2e8f0';
        ctx.font = '600 11px Inter';
        ctx.textAlign = 'center';
        ctx.fillText(values[i], x + barW / 2, y - 6);

        // Label
        ctx.fillStyle = '#94a3b8';
        ctx.font = '10px Inter';
        ctx.save();
        ctx.translate(x + barW / 2, pad.top + chartH + 12);
        ctx.rotate(-0.4);
        ctx.textAlign = 'right';
        const l = label.length > 12 ? label.slice(0, 11) + '…' : label;
        ctx.fillText(l, 0, 0);
        ctx.restore();
    });
}

function drawDonutChart(canvasId, labels, values, title = '') {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const W = canvas.width = canvas.parentElement.clientWidth;
    const H = canvas.height = 280;
    const cx = W * 0.4;
    const cy = H / 2;
    const R = Math.min(cx, cy) - 30;
    const r = R * 0.55;

    ctx.clearRect(0, 0, W, H);

    const total = values.reduce((a, b) => a + b, 0) || 1;
    let startAngle = -Math.PI / 2;

    values.forEach((val, i) => {
        const angle = (val / total) * Math.PI * 2;
        ctx.beginPath();
        ctx.arc(cx, cy, R, startAngle, startAngle + angle);
        ctx.arc(cx, cy, r, startAngle + angle, startAngle, true);
        ctx.closePath();
        ctx.fillStyle = CHART_COLORS[i % CHART_COLORS.length];
        ctx.fill();
        startAngle += angle;
    });

    // Center text
    ctx.fillStyle = '#f1f5f9';
    ctx.font = '700 22px Outfit, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText(total, cx, cy + 4);
    ctx.fillStyle = '#94a3b8';
    ctx.font = '11px Inter';
    ctx.fillText('Total', cx, cy + 20);

    // Legend
    const legendX = W * 0.7;
    let legendY = 30;
    ctx.textAlign = 'left';
    labels.forEach((label, i) => {
        if (i >= 8) return;
        ctx.fillStyle = CHART_COLORS[i % CHART_COLORS.length];
        ctx.fillRect(legendX, legendY, 10, 10);
        ctx.fillStyle = '#cbd5e1';
        ctx.font = '11px Inter';
        const l = label.length > 16 ? label.slice(0, 15) + '…' : label;
        ctx.fillText(`${l} (${values[i]})`, legendX + 16, legendY + 9);
        legendY += 22;
    });

    if (title) {
        ctx.fillStyle = '#e2e8f0';
        ctx.font = '600 13px Inter';
        ctx.textAlign = 'center';
        ctx.fillText(title, W / 2, H - 8);
    }
}

function drawLineChart(canvasId, labels, datasets, title = '') {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const W = canvas.width = canvas.parentElement.clientWidth;
    const H = canvas.height = 300;
    const pad = { top: 40, right: 20, bottom: 40, left: 50 };
    const chartW = W - pad.left - pad.right;
    const chartH = H - pad.top - pad.bottom;

    ctx.clearRect(0, 0, W, H);

    if (title) {
        ctx.fillStyle = '#e2e8f0';
        ctx.font = '600 13px Inter';
        ctx.textAlign = 'center';
        ctx.fillText(title, W / 2, 20);
    }

    const allVals = datasets.flatMap(d => d.values);
    const max = Math.max(...allVals, 1);

    // Grid
    ctx.strokeStyle = 'rgba(71, 85, 105, 0.3)';
    ctx.lineWidth = 1;
    for (let i = 0; i <= 4; i++) {
        const y = pad.top + (chartH / 4) * i;
        ctx.beginPath();
        ctx.moveTo(pad.left, y);
        ctx.lineTo(W - pad.right, y);
        ctx.stroke();
        ctx.fillStyle = '#64748b';
        ctx.font = '11px Inter';
        ctx.textAlign = 'right';
        ctx.fillText(Math.round(max - (max / 4) * i), pad.left - 8, y + 4);
    }

    // X labels
    const step = chartW / Math.max(labels.length - 1, 1);
    ctx.fillStyle = '#94a3b8';
    ctx.font = '10px Inter';
    ctx.textAlign = 'center';
    labels.forEach((l, i) => {
        const x = pad.left + step * i;
        ctx.fillText(l, x, H - pad.bottom + 20);
    });

    // Lines
    datasets.forEach((ds, di) => {
        const color = CHART_COLORS[di % CHART_COLORS.length];
        ctx.strokeStyle = color;
        ctx.lineWidth = 2.5;
        ctx.lineJoin = 'round';
        ctx.beginPath();

        ds.values.forEach((v, i) => {
            const x = pad.left + step * i;
            const y = pad.top + chartH - (v / max) * chartH;
            if (i === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
        });
        ctx.stroke();

        // Points
        ds.values.forEach((v, i) => {
            const x = pad.left + step * i;
            const y = pad.top + chartH - (v / max) * chartH;
            ctx.beginPath();
            ctx.arc(x, y, 4, 0, Math.PI * 2);
            ctx.fillStyle = color;
            ctx.fill();
            ctx.strokeStyle = '#0f172a';
            ctx.lineWidth = 2;
            ctx.stroke();
        });
    });
}
