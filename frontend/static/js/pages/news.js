/**
 * News Page Logic
 * Live news feed with verification capability
 */

document.addEventListener('DOMContentLoaded', function() {
    loadNews();
});

async function loadNews() {
    try {
        const newsContainer = document.getElementById('newsContainer') || document.querySelector('[data-news]');
        showLoading(newsContainer, 'Loading news...');

        const news = await getNews();

        if (!news || news.length === 0) {
            newsContainer.innerHTML = '<p class="text-center text-muted">No news available</p>';
            return;
        }

        const newsHTML = news.map(article => createNewsCard(article)).join('');
        newsContainer.innerHTML = newsHTML;

        // Add event listeners to verify buttons
        document.querySelectorAll('[data-verify-btn]').forEach(btn => {
            btn.addEventListener('click', function() {
                const title = this.getAttribute('data-title');
                verifyHeadline(title);
            });
        });
    } catch (error) {
        const newsContainer = document.getElementById('newsContainer') || document.querySelector('[data-news]');
        showError(newsContainer, 'Failed to load news: ' + error.message);
    }
}

function createNewsCard(article) {
    const image = article.image || 'https://via.placeholder.com/300x200?text=No+Image';
    const title = escapeForJS(article.title || 'Untitled');
    const description = escapeHTML(truncateText(article.description || '', 150));
    const link = article.link || '#';
    const published = article.published || 'Unknown date';

    return `
        <div class="card news-card mb-3 fade-up">
            <div class="row g-0">
                <div class="col-md-4">
                    <img src="${image}" class="img-fluid rounded-start" alt="${title}">
                </div>
                <div class="col-md-8">
                    <div class="card-body">
                        <h5 class="card-title">${title}</h5>
                        <p class="card-text text-muted">${description}</p>
                        <small class="text-secondary">${escapeHTML(published)}</small>
                        <div class="mt-3">
                            <a href="${link}" target="_blank" class="btn btn-sm btn-outline-primary me-2">
                                📰 Read Article
                            </a>
                            <button class="btn btn-sm btn-outline-info" data-verify-btn data-title="${title}">
                                🔍 Verify
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `;
}

function verifyHeadline(title) {
    // Store title in session for detect page
    sessionStorage.setItem('news_to_verify', title);

    // Redirect to detect page
    window.location.href = '/detect';
}

// Auto-refresh news every 5 minutes
setInterval(loadNews, 300000);
