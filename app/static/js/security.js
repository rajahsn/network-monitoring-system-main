function getCsrfToken() {
    const tokenMeta = document.querySelector('meta[name="csrf-token"]');
    return tokenMeta ? tokenMeta.getAttribute("content") : "";
}

window.secureFetch = function(url, options = {}) {
    const method = (options.method || "GET").toUpperCase();
    const headers = options.headers ? { ...options.headers } : {};

    if (["POST", "PUT", "PATCH", "DELETE"].includes(method)) {
        headers["X-CSRFToken"] = getCsrfToken();
    }

    return fetch(url, {
        ...options,
        headers,
    });
};
