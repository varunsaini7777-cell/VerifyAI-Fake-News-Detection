/**
 * App.js - Common Utilities
 * Shared functions used across all pages
 */

/**
 * Escape text for safe use in JavaScript strings
 * @param {string} str String to escape
 * @returns {string} Escaped string
 */
function escapeForJS(str) {
    const map = {
        '\\': '\\\\',
        '"': '\\"',
        "'": "\\'",
        '\n': '\\n',
        '\r': '\\r',
        '\t': '\\t',
        '<': '\\x3c',
        '>': '\\x3e',
    };
    return String(str).replace(/[\\"'\n\r\t<>]/g, char => map[char]);
}

/**
 * Escape HTML special characters
 * @param {string} text Text to escape
 * @returns {string} Escaped text safe for HTML
 */
function escapeHTML(text) {
    const element = document.createElement('div');
    element.textContent = text;
    return element.innerHTML;
}

/**
 * Format date to readable string
 * @param {Date|string} date Date object or ISO string
 * @returns {string} Formatted date
 */
function formatDate(date) {
    if (typeof date === 'string') {
        date = new Date(date);
    }

    const options = {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    };

    return date.toLocaleDateString('en-US', options);
}

/**
 * Format percentage value
 * @param {number} value Value 0-100
 * @returns {string} Formatted percentage
 */
function formatPercentage(value) {
    return `${Math.round(value * 100) / 100}%`;
}

/**
 * Show loading state on element
 * @param {Element} element Element to show loading
 * @param {string} message Loading message
 */
function showLoading(element, message = 'Loading...') {
    if (!element) return;

    element.innerHTML = `
        <div class="d-flex align-items-center justify-content-center p-4">
            <div class="spinner-border text-primary me-2" role="status"></div>
            <span>${escapeHTML(message)}</span>
        </div>
    `;
}

/**
 * Show error message
 * @param {Element} element Element to show error
 * @param {string} message Error message
 * @param {string} title Optional error title
 */
function showError(element, message, title = 'Error') {
    if (!element) return;

    element.innerHTML = `
        <div class="alert alert-danger" role="alert">
            <h5 class="alert-title">${escapeHTML(title)}</h5>
            <p class="mb-0">${escapeHTML(message)}</p>
        </div>
    `;
}

/**
 * Show success message
 * @param {Element} element Element to show success
 * @param {string} message Success message
 */
function showSuccess(element, message) {
    if (!element) return;

    element.innerHTML = `
        <div class="alert alert-success" role="alert">
            ✓ ${escapeHTML(message)}
        </div>
    `;
}

/**
 * Show warning message
 * @param {Element} element Element to show warning
 * @param {string} message Warning message
 */
function showWarning(element, message) {
    if (!element) return;

    element.innerHTML = `
        <div class="alert alert-warning" role="alert">
            ⚠ ${escapeHTML(message)}
        </div>
    `;
}

/**
 * Get prediction verdict color class
 * @param {string} prediction REAL, FAKE, or UNVERIFIABLE
 * @returns {string} Bootstrap color class
 */
function getVerdictColor(prediction) {
    switch (prediction.toUpperCase()) {
        case 'REAL':
            return 'success';
        case 'FAKE':
            return 'danger';
        case 'UNVERIFIABLE':
            return 'warning';
        default:
            return 'secondary';
    }
}

/**
 * Get prediction badge HTML
 * @param {string} prediction REAL, FAKE, or UNVERIFIABLE
 * @returns {string} HTML badge
 */
function getPredictionBadge(prediction) {
    const color = getVerdictColor(prediction);
    return `<span class="badge bg-${color}">${escapeHTML(prediction)}</span>`;
}

/**
 * Truncate text with ellipsis
 * @param {string} text Text to truncate
 * @param {number} maxLength Maximum length
 * @returns {string} Truncated text
 */
function truncateText(text, maxLength = 100) {
    if (text.length <= maxLength) return text;
    return text.substring(0, maxLength - 3) + '...';
}

/**
 * Copy text to clipboard
 * @param {string} text Text to copy
 * @param {Function} callback Optional callback
 */
function copyToClipboard(text, callback) {
    navigator.clipboard.writeText(text).then(() => {
        if (callback) callback(true);
    }).catch(err => {
        console.error('Copy failed:', err);
        if (callback) callback(false);
    });
}

/**
 * Debounce function
 * @param {Function} func Function to debounce
 * @param {number} delay Delay in ms
 * @returns {Function} Debounced function
 */
function debounce(func, delay = 300) {
    let timeoutId;

    return function(...args) {
        clearTimeout(timeoutId);
        timeoutId = setTimeout(() => func.apply(this, args), delay);
    };
}

/**
 * Throttle function
 * @param {Function} func Function to throttle
 * @param {number} limit Limit in ms
 * @returns {Function} Throttled function
 */
function throttle(func, limit = 300) {
    let inThrottle;

    return function(...args) {
        if (!inThrottle) {
            func.apply(this, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

/**
 * Check if element is in viewport
 * @param {Element} element Element to check
 * @returns {boolean} True if in viewport
 */
function isInViewport(element) {
    if (!element) return false;
    const rect = element.getBoundingClientRect();
    return (
        rect.top >= 0 &&
        rect.left >= 0 &&
        rect.bottom <= (window.innerHeight || document.documentElement.clientHeight) &&
        rect.right <= (window.innerWidth || document.documentElement.clientWidth)
    );
}

/**
 * Smooth scroll to element
 * @param {Element} element Element to scroll to
 * @param {object} options Scroll options
 */
function smoothScrollTo(element, options = {}) {
    if (!element) return;

    const {
        behavior = 'smooth',
        block = 'start',
        inline = 'nearest'
    } = options;

    element.scrollIntoView({ behavior, block, inline });
}
