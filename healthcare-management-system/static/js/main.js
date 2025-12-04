// Main JavaScript file for Healthcare Management System
// VULNERABLE: This file contains intentionally vulnerable code for demonstration

console.log('Healthcare Management System - JavaScript Loaded');

// Utility function to get token from localStorage
function getToken() {
    return localStorage.getItem('token');
}

// Utility function to get user from localStorage
function getUser() {
    const userStr = localStorage.getItem('user');
    return userStr ? JSON.parse(userStr) : null;
}

// VULNERABLE: No CSRF protection
async function makeAPIRequest(url, method = 'GET', data = null) {
    const options = {
        method: method,
        headers: {
            'Content-Type': 'application/json'
        }
    };
    
    const token = getToken();
    if (token) {
        options.headers['Authorization'] = 'Bearer ' + token;
    }
    
    if (data && (method === 'POST' || method === 'PUT')) {
        options.body = JSON.stringify(data);
    }
    
    try {
        const response = await fetch(url, options);
        return await response.json();
    } catch (error) {
        console.error('API Request Error:', error);
        return { error: error.message };
    }
}

// VULNERABLE: Client-side authentication check only
function checkAuthentication() {
    const user = getUser();
    const token = getToken();
    
    if (!user || !token) {
        window.location.href = '/';
        return false;
    }
    return true;
}

// Logout function
function logout() {
    // VULNERABLE: Only clearing client-side storage, no server-side invalidation
    localStorage.clear();
    sessionStorage.clear();
    window.location.href = '/';
}

// Display message function
function showMessage(elementId, message, type = 'info') {
    const element = document.getElementById(elementId);
    if (element) {
        element.innerHTML = `<p class="${type}">${message}</p>`;
        
        // Auto-hide after 5 seconds
        setTimeout(() => {
            element.innerHTML = '';
        }, 5000);
    }
}

// Format date function
function formatDate(dateString) {
    if (!dateString) return 'N/A';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric' 
    });
}

// Format time function
function formatTime(timeString) {
    if (!timeString) return 'N/A';
    return timeString;
}

// VULNERABLE: No input sanitization
function sanitizeInput(input) {
    // This function does nothing - intentionally vulnerable
    return input;
}

// Global error handler
window.addEventListener('error', function(event) {
    console.error('Global Error:', event.error);
});

// VULNERABLE: Exposing sensitive information in console
console.log('User:', getUser());
console.log('Token:', getToken());