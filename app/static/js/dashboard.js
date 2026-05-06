let trafficChart = null;
let roleChart = null;

function fmtDate(value) {
    const dt = new Date(value);
    return dt.toLocaleTimeString();
}

function setText(id, value) {
    const element = document.getElementById(id);
    if (element) {
        element.textContent = value;
    }
}

function renderTrafficChart(series) {
    const ctx = document.getElementById("trafficChart");
    if (!ctx) return;

    if (!trafficChart) {
        trafficChart = new Chart(ctx, {
            type: "line",
            data: {
                labels: series.labels,
                datasets: [{
                    label: "Requests",
                    data: series.values,
                    borderColor: "#67e8c3",
                    backgroundColor: "rgba(103, 232, 195, 0.2)",
                    tension: 0.35,
                    fill: true
                }]
            },
            options: {
                maintainAspectRatio: false,
                responsive: true,
                scales: {
                    y: {
                        beginAtZero: true,
                        grid: { color: "rgba(201, 239, 230, 0.15)" }
                    },
                    x: {
                        grid: { color: "rgba(201, 239, 230, 0.08)" }
                    }
                },
                plugins: {
                    legend: { labels: { color: "#d9f5ef" } }
                }
            }
        });
        return;
    }

    trafficChart.data.labels = series.labels;
    trafficChart.data.datasets[0].data = series.values;
    trafficChart.update();
}

function renderRoleChart(users) {
    const ctx = document.getElementById("roleChart");
    if (!ctx) return;

    const labels = ["Admin", "Analyst", "Viewer"];
    const values = [users.admin, users.security_analyst, users.viewer];

    if (!roleChart) {
        roleChart = new Chart(ctx, {
            type: "doughnut",
            data: {
                labels,
                datasets: [{
                    data: values,
                    backgroundColor: ["#2dcf8c", "#f1b94d", "#6da8ff"]
                }]
            },
            options: {
                maintainAspectRatio: false,
                responsive: true,
                plugins: {
                    legend: { labels: { color: "#d9f5ef" } }
                }
            }
        });
        return;
    }

    roleChart.data.datasets[0].data = values;
    roleChart.update();
}

function renderLogs(logs) {
    const body = document.getElementById("logsBody");
    if (!body) return;

    body.innerHTML = logs.map(log => `
        <tr>
            <td class="small-mono">${fmtDate(log.timestamp)}</td>
            <td class="small-mono">${log.source_ip}</td>
            <td>${log.method} ${log.path}</td>
            <td>${log.status_code}</td>
            <td>${log.response_time_ms} ms</td>
        </tr>
    `).join("");
}

function renderAlerts(alerts) {
    const list = document.getElementById("alertsList");
    if (!list) return;

    if (!alerts.length) {
        list.innerHTML = '<li class="list-group-item">No alerts in current window.</li>';
        return;
    }

    list.innerHTML = alerts.slice(0, 6).map(alert => `
        <li class="list-group-item">
            <div class="fw-semibold">${alert.attack_type} (${alert.severity})</div>
            <div class="small text-secondary">${alert.ip_address} | ${alert.event_count} events</div>
        </li>
    `).join("");
}

function renderBlocked(ips) {
    const list = document.getElementById("blockedList");
    if (!list) return;

    if (!ips.length) {
        list.innerHTML = '<li class="list-group-item">No blocked IPs.</li>';
        return;
    }

    list.innerHTML = ips.slice(0, 6).map(item => `
        <li class="list-group-item d-flex justify-content-between">
            <span class="small-mono">${item.ip_address}</span>
            <span class="text-secondary">${item.blocked_by}</span>
        </li>
    `).join("");
}

async function refreshDashboard() {
    const response = await fetch("/dashboard-data");
    if (!response.ok) return;

    const data = await response.json();
    setText("totalTraffic", data.metrics.total_traffic);
    setText("activeUsers", data.metrics.active_users);
    setText("activeIps", data.metrics.active_ips);
    setText("blockedIps", data.metrics.blocked_ips);
    setText("cpuLoad", `${Math.round(data.metrics.cpu_load)}%`);

    renderTrafficChart(data.traffic_series);
    renderRoleChart(data.users);
    renderLogs(data.recent_logs);
    renderAlerts(data.alerts);
    renderBlocked(data.blocked_ips);
}

function showAlert(message, level = "info") {
    const container = document.getElementById("alertContainer");
    if (!container) return;

    container.innerHTML = `
        <div class="alert alert-${level} alert-dismissible fade show" role="alert">
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
}

async function runThreatDetection() {
    const response = await secureFetch("/detect-threat", {
        method: "POST"
    });

    const payload = await response.json();
    if (!response.ok) {
        showAlert(payload.error || "Threat detection failed.", "danger");
        return;
    }

    const msg = payload.count
        ? `Threat scan complete: ${payload.count} alert(s) generated.`
        : "Threat scan complete: no new alerts.";
    showAlert(msg, payload.count ? "warning" : "info");
    await refreshDashboard();
}

window.addEventListener("DOMContentLoaded", () => {
    refreshDashboard();
    setInterval(refreshDashboard, 5000);

    const detectionBtn = document.getElementById("runDetectionBtn");
    if (detectionBtn) {
        detectionBtn.addEventListener("click", runThreatDetection);
    }
});
