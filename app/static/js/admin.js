function fmtDate(value) {
    return new Date(value).toLocaleString();
}

async function fetchUsers() {
    const response = await fetch("/users");
    if (!response.ok) return;
    const data = await response.json();

    const body = document.getElementById("usersBody");
    body.innerHTML = data.users.map(user => `
        <tr>
            <td>${user.id}</td>
            <td>${user.username}</td>
            <td>${user.role}</td>
            <td>${fmtDate(user.created_at)}</td>
        </tr>
    `).join("");
}

async function fetchBlocked() {
    const response = await fetch("/dashboard-data");
    if (!response.ok) return;
    const data = await response.json();

    const body = document.getElementById("blockedTableBody");
    body.innerHTML = data.blocked_ips.map(item => `
        <tr>
            <td>${item.id}</td>
            <td>${item.ip_address}</td>
            <td>${item.reason}</td>
            <td>${item.blocked_by}</td>
            <td>${fmtDate(item.blocked_at)}</td>
            <td><button data-id="${item.id}" class="btn btn-sm btn-outline-success unblock-btn">Unblock</button></td>
        </tr>
    `).join("");
}

async function blockIp(formData) {
    const payload = {
        ip_address: formData.get("ip_address"),
        reason: formData.get("reason")
    };

    const result = document.getElementById("blockResult");
    try {
        const response = await secureFetch("/block-ip", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        let data = null;
        try {
            data = await response.json();
        } catch {
            data = null;
        }

        if (!response.ok) {
            result.className = "text-danger";
            result.textContent = (data && data.error) || `Failed to block IP (HTTP ${response.status}).`;
            return;
        }

        result.className = "text-success";
        result.textContent = `Blocked ${data.blocked.ip_address} successfully.`;
        await fetchBlocked();
    } catch (error) {
        result.className = "text-danger";
        result.textContent = `Request failed: ${error.message}`;
    }
}

async function unblockIp(recordId) {
    const response = await secureFetch(`/unblock-ip/${recordId}`, { method: "POST" });
    const result = document.getElementById("blockResult");
    if (response.ok) {
        result.className = "text-success";
        result.textContent = "IP unblocked successfully.";
        await fetchBlocked();
        return;
    }

    let data = null;
    try {
        data = await response.json();
    } catch {
        data = null;
    }
    result.className = "text-danger";
    result.textContent = (data && data.error) || `Failed to unblock IP (HTTP ${response.status}).`;
}

window.addEventListener("DOMContentLoaded", async () => {
    await fetchUsers();
    await fetchBlocked();

    const form = document.getElementById("blockForm");
    form.addEventListener("submit", async (event) => {
        event.preventDefault();
        const formData = new FormData(form);
        await blockIp(formData);
        form.reset();
    });

    document.getElementById("blockedTableBody").addEventListener("click", async (event) => {
        if (!event.target.classList.contains("unblock-btn")) return;
        const recordId = event.target.getAttribute("data-id");
        await unblockIp(recordId);
    });
});
