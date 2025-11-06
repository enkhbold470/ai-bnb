// HTMX configuration and custom JavaScript
document.addEventListener('DOMContentLoaded', function() {
    // Configure HTMX
    htmx.config.useTemplateFragments = true;
    
    // Handle form submissions
    document.body.addEventListener('htmx:afterRequest', function(event) {
        if (event.detail.xhr.status === 200 || event.detail.xhr.status === 201) {
            const response = JSON.parse(event.detail.xhr.responseText);
            if (response.status === 'success' && response.data && response.data.access_token) {
                // Store token
                localStorage.setItem('auth_token', response.data.access_token);
                // Redirect or update UI
                if (response.data.user) {
                    window.location.href = '/';
                }
            }
        }
    });
    
    // Add auth token to requests
    document.body.addEventListener('htmx:configRequest', function(event) {
        const token = localStorage.getItem('auth_token');
        if (token) {
            event.detail.headers['Authorization'] = 'Bearer ' + token;
        }
    });
});

