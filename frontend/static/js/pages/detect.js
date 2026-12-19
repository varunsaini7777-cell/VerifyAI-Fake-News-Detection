/**
 * Detect Page Logic
 * Main prediction/verification workspace
 */

document.addEventListener('DOMContentLoaded', function() {
    const form = document.querySelector('form') || {};
    const verifyBtn = document.querySelector('[onclick*="checkNews"]') || document.getElementById('verifyBtn');
    const clearBtn = document.querySelector('[onclick*="clearText"]') || document.getElementById('clearBtn');
    const textarea = document.querySelector('textarea');

    if (verifyBtn) {
        verifyBtn.addEventListener('click', checkNews);
    }

    if (clearBtn) {
        clearBtn.addEventListener('click', clearText);
    }
});

async function checkNews() {
    const textarea = document.querySelector('textarea');
    if (!textarea) return;

    const text = textarea.value.trim();

    if (!text) {
        showError(
            document.querySelector('[data-error]') || document.body,
            'Please enter some text to verify'
        );
        return;
    }

    // Trigger UI animation
    startUI();

    try {
        showLoading(
            document.querySelector('[data-results]') || document.body,
            'Analyzing...'
        );

        const response = await getPrediction(text);

        // Update verdict
        const verdictEl = document.querySelector('[data-verdict]');
        if (verdictEl) {
            const color = getVerdictColor(response.prediction);
            verdictEl.innerHTML = `<span class="badge bg-${color}">${escapeHTML(response.prediction)}</span>`;
        }

        // Animate confidence bar
        const confBar = document.querySelector('div[style*="width"]');
        if (confBar) {
            animateConfidenceBar(confBar, response.confidence);
        }

        // Update results display
        displayResults(response);

        // Animate story elements
        const storyContainer = document.querySelector('.story-timeline');
        if (storyContainer) {
            animateStoryLine(storyContainer, 150);
        }
    } catch (error) {
        showError(
            document.querySelector('[data-results]') || document.body,
            'Verification failed: ' + error.message
        );
    }
}

function displayResults(response) {
    const resultsContainer = document.querySelector('[data-results]');
    if (!resultsContainer) return;

    const color = getVerdictColor(response.prediction);
    const confidencePercent = Math.round(response.confidence);

    let verifiedHTML = '';
    if (response.verified_online && response.verified_source) {
        verifiedHTML = `
            <div class="alert alert-info">
                <strong>Verified Source:</strong>
                <a href="${escapeHTML(response.verified_source)}" target="_blank">
                    ${truncateText(response.verified_source, 60)}
                </a>
            </div>
        `;
    }

    resultsContainer.innerHTML = `
        <div class="card">
            <div class="card-body">
                <h5 class="card-title">Verdict</h5>
                <div class="mb-3">
                    <span class="badge bg-${color} mb-2">${escapeHTML(response.prediction)}</span>
                </div>

                <div class="mb-3">
                    <label>Confidence: ${confidencePercent}%</label>
                    <div class="progress">
                        <div class="progress-bar bg-${color}" style="width: 0%"></div>
                    </div>
                </div>

                ${verifiedHTML}

                ${response.reason ? `<p class="text-muted">${escapeHTML(response.reason)}</p>` : ''}

                <button class="btn btn-primary btn-sm" onclick="saveThisReport()">
                    💾 Save Report
                </button>
            </div>
        </div>
    `;
}

function startUI() {
    const textarea = document.querySelector('textarea');
    const rightPanel = document.querySelector('[data-results]');

    if (textarea) {
        textarea.style.maxWidth = '45%';
        textarea.style.transition = 'max-width 0.3s ease';
    }

    if (rightPanel) {
        slideInPanel(rightPanel);
    }
}

function clearText() {
    const textarea = document.querySelector('textarea');
    const results = document.querySelector('[data-results]');

    if (textarea) {
        textarea.value = '';
        textarea.style.maxWidth = '100%';
        textarea.focus();
    }

    if (results) {
        results.innerHTML = '';
    }
}

function saveThisReport() {
    const textarea = document.querySelector('textarea');
    const verdict = document.querySelector('[data-verdict]');

    if (!textarea || !verdict) return;

    const text = textarea.value.trim();
    const result = verdict.textContent.trim();

    if (!text || !result) {
        showWarning(document.body, 'No prediction to save');
        return;
    }

    saveReport(text, result).then(response => {
        showSuccess(document.body, 'Report saved successfully!');
        clearText();
    }).catch(error => {
        showError(document.body, 'Failed to save report: ' + error.message);
    });
}

function searchOnline() {
    const textarea = document.querySelector('textarea');
    if (!textarea) return;

    const text = textarea.value.trim();
    if (!text) {
        showWarning(document.body, 'Please enter text to search');
        return;
    }

    const searchUrl = `https://www.google.com/search?q=${encodeURIComponent(text)}`;
    window.open(searchUrl, '_blank');
}
