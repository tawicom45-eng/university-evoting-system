(function(window){
    // Minimal API helpers for account-related frontend pages
    function getCsrfToken() {
        const token = document.querySelector('input[name="csrfmiddlewaretoken"]')?.value ||
            document.cookie.split(';').find(c => c.trim().startsWith('csrftoken='))?.split('=')[1];
        return token || '';
    }

    async function fetchJSON(url, options = {}) {
        const headers = Object.assign({
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrfToken()
        }, options.headers || {});

        const res = await fetch(url, Object.assign({
            credentials: 'same-origin',
            headers
        }, options));
        const contentType = res.headers.get('content-type') || '';
        if (contentType.includes('application/json')) return res.json();
        if (contentType.includes('text/html')) return { html: await res.text() };
        // fallback
        return { ok: res.ok, status: res.status };
    }

    async function fetchHTML(url, options = {}) {
        const res = await fetch(url, Object.assign({ credentials: 'same-origin' }, options));
        if (!res.ok) throw new Error('Failed to fetch HTML: ' + res.status);
        return await res.text();
    }

    window.AccountsAPI = {
        fetchJSON,
        fetchHTML,
        getCsrfToken
    };
})(window);
