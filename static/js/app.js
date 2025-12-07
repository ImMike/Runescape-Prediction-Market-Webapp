// RSMarket - Main JavaScript

// ============== AUTH HELPERS ==============

function getToken() {
    return localStorage.getItem('token');
}

function getUser() {
    const userJson = localStorage.getItem('user');
    return userJson ? JSON.parse(userJson) : null;
}

async function refreshUser() {
    const token = getToken();
    if (!token) return null;
    
    try {
        const response = await fetch('/api/auth/me', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (!response.ok) {
            // Token invalid, clear auth
            localStorage.removeItem('token');
            localStorage.removeItem('user');
            return null;
        }
        
        const user = await response.json();
        localStorage.setItem('user', JSON.stringify(user));
        return user;
    } catch (error) {
        console.error('Error refreshing user:', error);
        return null;
    }
}

// ============== UI HELPERS ==============

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function showToast(message, type = 'info') {
    const container = document.getElementById('toastContainer');
    
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <span>${type === 'success' ? '✅' : type === 'error' ? '❌' : 'ℹ️'}</span>
        <span>${escapeHtml(message)}</span>
    `;
    
    container.appendChild(toast);
    
    // Auto remove after 4 seconds
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(100%)';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

// ============== NAV UPDATES ==============

function updateNav() {
    const user = getUser();
    const navActions = document.getElementById('navActions');
    
    if (user) {
        const gpDisplay = formatGPDisplay(user.gp_balance);
        navActions.innerHTML = `
            <a href="/profile" class="btn btn-secondary" style="display: flex; align-items: center; gap: 8px;">
                <span style="background: linear-gradient(135deg, var(--gold-primary), var(--gold-dark)); width: 28px; height: 28px; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: #000; font-weight: 600; font-size: 0.8rem;">
                    ${user.username.charAt(0).toUpperCase()}
                </span>
                <span style="color: var(--gold-primary);">${gpDisplay}</span>
            </a>
        `;
    } else {
        navActions.innerHTML = `
            <a href="/login" class="btn btn-secondary" id="loginBtn">Log In</a>
            <a href="/register" class="btn btn-primary" id="registerBtn">Sign Up</a>
        `;
    }
}

// Format GP for display
function formatGPDisplay(millions) {
    if (millions >= 1000) {
        return (millions / 1000).toFixed(1) + 'B GP';
    }
    return millions + 'M GP';
}

// ============== SEARCH ==============

let searchTimeout;
const searchInput = document.getElementById('searchInput');

if (searchInput) {
    searchInput.addEventListener('input', (e) => {
        clearTimeout(searchTimeout);
        const query = e.target.value.trim();
        
        if (query.length < 2) return;
        
        searchTimeout = setTimeout(() => {
            // If on home page, filter predictions
            if (window.location.pathname === '/') {
                const urlParams = new URLSearchParams(window.location.search);
                urlParams.set('search', query);
                window.location.search = urlParams.toString();
            }
        }, 500);
    });
    
    // Enter key to search
    searchInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            const query = e.target.value.trim();
            if (query.length >= 2 && window.location.pathname !== '/') {
                window.location.href = `/?search=${encodeURIComponent(query)}`;
            }
        }
    });
}

// ============== INITIALIZATION ==============

document.addEventListener('DOMContentLoaded', () => {
    updateNav();
    
    // Refresh user data periodically
    if (getToken()) {
        refreshUser().then(user => {
            if (user) updateNav();
        });
    }
});

// ============== UTILITY FUNCTIONS ==============

// Format GP amounts
function formatGP(millions) {
    if (millions >= 1000) {
        return (millions / 1000).toFixed(1) + 'B';
    }
    return millions.toLocaleString() + 'M';
}

// Format time remaining
function formatTimeRemaining(endDate) {
    const end = new Date(endDate);
    const now = new Date();
    const diff = end - now;
    
    if (diff <= 0) return 'Ended';
    
    const days = Math.floor(diff / (1000 * 60 * 60 * 24));
    const hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
    
    if (days > 30) {
        const months = Math.floor(days / 30);
        return `${months}mo`;
    }
    
    if (days > 0) return `${days}d ${hours}h`;
    
    const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
    if (hours > 0) return `${hours}h ${minutes}m`;
    
    return `${minutes}m`;
}

// Format dates
function formatDate(dateStr) {
    return new Date(dateStr).toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        year: 'numeric'
    });
}

// Debounce utility
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// ============== API HELPERS ==============

async function apiRequest(endpoint, options = {}) {
    const token = getToken();
    
    const headers = {
        'Content-Type': 'application/json',
        ...options.headers
    };
    
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }
    
    const response = await fetch(endpoint, {
        ...options,
        headers
    });
    
    if (!response.ok) {
        const error = await response.json().catch(() => ({ detail: 'Request failed' }));
        throw new Error(error.detail || 'Request failed');
    }
    
    return response.json();
}

