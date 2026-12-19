/**
 * API Client Helper
 * Centralized functions for all API calls
 */

/**
 * Generic fetch wrapper with error handling
 * @param {string} method HTTP method (GET, POST, etc.)
 * @param {string} endpoint API endpoint path
 * @param {object} data Optional request body
 * @returns {Promise<object>} Response data
 */
async function fetchAPI(method, endpoint, data = null) {
    try {
        const options = {
            method: method,
            headers: {
                'Content-Type': 'application/json'
            }
        };

        if (data && (method === 'POST' || method === 'PUT')) {
            options.body = JSON.stringify(data);
        }

        const response = await fetch(endpoint, options);

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || `HTTP ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error(`API Error [${method} ${endpoint}]:`, error);
        throw error;
    }
}

/**
 * Get prediction for text
 * @param {string} text Text to analyze
 * @returns {Promise<object>} Prediction result
 */
async function getPrediction(text) {
    return fetchAPI('POST', '/api/predict', { text });
}

/**
 * Get analytics data
 * @returns {Promise<object>} Analytics data
 */
async function getAnalytics() {
    return fetchAPI('GET', '/api/analytics');
}

/**
 * Get news feed
 * @returns {Promise<array>} News articles
 */
async function getNews() {
    return fetchAPI('GET', '/api/news/latest');
}

/**
 * Save a report
 * @param {string} text Original text
 * @param {string} result Result text
 * @returns {Promise<object>} Save response
 */
async function saveReport(text, result) {
    return fetchAPI('POST', '/save_result', { text, result });
}

/**
 * Check application health
 * @returns {Promise<object>} Health status
 */
async function checkHealth() {
    return fetchAPI('GET', '/health');
}
