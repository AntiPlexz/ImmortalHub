/**
 * Discord Key System - Frontend JavaScript
 */

// Refresh statistics
function refreshStats() {
    location.reload();
}

// Copy key to clipboard
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(function() {
        showToast('Key copied to clipboard!', 'success');
    }, function(err) {
        console.error('Could not copy text: ', err);
        showToast('Failed to copy key', 'danger');
    });
}

// Show toast notification
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    toast.style.cssText = 'top: 20px; right: 20px; z-index: 1050; min-width: 250px;';
    toast.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(toast);
    
    // Auto-remove after 3 seconds
    setTimeout(() => {
        if (toast.parentNode) {
            toast.parentNode.removeChild(toast);
        }
    }, 3000);
}

// Add click-to-copy functionality to code elements
document.addEventListener('DOMContentLoaded', function() {
    // Make key codes clickable for copying
    const keyCodes = document.querySelectorAll('code.user-select-all');
    keyCodes.forEach(code => {
        code.style.cursor = 'pointer';
        code.title = 'Click to copy';
        code.addEventListener('click', function() {
            copyToClipboard(this.textContent);
        });
    });
    
    // Auto-refresh stats every 30 seconds
    setInterval(function() {
        fetch('/api/stats')
            .then(response => response.json())
            .then(data => {
                // Update stats cards if they exist
                const statsCards = document.querySelectorAll('.card-title');
                if (statsCards.length >= 3) {
                    statsCards[0].textContent = data.total_keys || '0';
                    statsCards[1].textContent = data.active_keys || '0';
                    statsCards[2].textContent = data.total_uses || '0';
                }
            })
            .catch(err => console.log('Failed to refresh stats:', err));
    }, 30000);
    
    // Initialize Feather icons after DOM is loaded
    if (typeof feather !== 'undefined') {
        feather.replace();
    }
});

// Confirm actions
function confirmAction(message, callback) {
    if (confirm(message)) {
        callback();
    }
}

// Format date strings
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString();
}

// API helper functions
const API = {
    validateKey: async function(key) {
        try {
            const response = await fetch(`/api/validate/${key}`);
            return await response.json();
        } catch (error) {
            console.error('API Error:', error);
            return { valid: false, message: 'Network error' };
        }
    },
    
    getKeyInfo: async function(key) {
        try {
            const response = await fetch(`/api/key/${key}/info`);
            return await response.json();
        } catch (error) {
            console.error('API Error:', error);
            return { found: false, message: 'Network error' };
        }
    },
    
    getStats: async function() {
        try {
            const response = await fetch('/api/stats');
            return await response.json();
        } catch (error) {
            console.error('API Error:', error);
            return null;
        }
    }
};

console.log('Discord Key System Frontend Loaded');
