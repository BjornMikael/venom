// State
let currentFilter = 'all';
let articles = [];

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadStats();
    loadArticles();
    setupFilterTabs();
});

// Load statistics
async function loadStats() {
    try {
        const response = await fetch('/api/stats');
        const stats = await response.json();

        document.getElementById('stat-total').textContent = stats.total;
        document.getElementById('stat-drafts').textContent = stats.drafts;
        document.getElementById('stat-published').textContent = stats.published;
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Load articles
async function loadArticles(filter = 'all') {
    const listElement = document.getElementById('articles-list');
    listElement.innerHTML = '<p class="loading">Loading articles...</p>';

    try {
        const url = filter === 'all' ? '/api/articles' : `/api/articles?status=${filter}`;
        const response = await fetch(url);
        articles = await response.json();

        displayArticles(articles);
    } catch (error) {
        console.error('Error loading articles:', error);
        listElement.innerHTML = '<p class="error">Error loading articles. Please try again.</p>';
    }
}

// Display articles
function displayArticles(articlesToDisplay) {
    const listElement = document.getElementById('articles-list');

    if (articlesToDisplay.length === 0) {
        listElement.innerHTML = `
            <div class="empty-state">
                <h2>No articles found</h2>
                <p>Start writing your first article!</p>
                <a href="/editor" class="btn btn-primary">Create New Article</a>
            </div>
        `;
        return;
    }

    listElement.innerHTML = articlesToDisplay.map(article => `
        <div class="article-item">
            <div>
                <a href="/editor/${article.id}" class="article-title">
                    <strong>${escapeHtml(article.title)}</strong>
                </a>
            </div>
            <div class="article-meta">
                <span class="status-badge status-${article.status}">${article.status}</span>
                ${article.author ? `<span> • By ${escapeHtml(article.author)}</span>` : ''}
                ${article.category ? `<span> • ${escapeHtml(article.category)}</span>` : ''}
                <span> • Updated ${formatDate(article.updated_at)}</span>
            </div>
            ${article.tags ? `<div class="article-meta">Tags: ${escapeHtml(article.tags)}</div>` : ''}
            <div class="article-actions">
                <a href="/editor/${article.id}" class="btn btn-secondary">Edit</a>
                ${article.wordpress_url ? `<a href="${article.wordpress_url}" target="_blank" class="btn btn-text">View on WordPress</a>` : ''}
                <button onclick="deleteArticle(${article.id})" class="btn btn-danger">Delete</button>
            </div>
        </div>
    `).join('');
}

// Setup filter tabs
function setupFilterTabs() {
    const tabs = document.querySelectorAll('.filter-tab');

    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            // Update active state
            tabs.forEach(t => t.classList.remove('active'));
            tab.classList.add('active');

            // Load filtered articles
            const filter = tab.dataset.filter;
            currentFilter = filter;
            loadArticles(filter === 'all' ? 'all' : filter);
        });
    });
}

// Delete article
async function deleteArticle(articleId) {
    if (!confirm('Are you sure you want to delete this article?')) {
        return;
    }

    try {
        const response = await fetch(`/api/articles/${articleId}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            // Reload articles and stats
            loadArticles(currentFilter);
            loadStats();
        } else {
            alert('Error deleting article');
        }
    } catch (error) {
        console.error('Error deleting article:', error);
        alert('Error deleting article');
    }
}

// Utility functions
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatDate(dateString) {
    if (!dateString) return 'Unknown';

    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now - date;
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) return 'just now';
    if (diffMins < 60) return `${diffMins} min ago`;
    if (diffHours < 24) return `${diffHours} hour${diffHours > 1 ? 's' : ''} ago`;
    if (diffDays < 7) return `${diffDays} day${diffDays > 1 ? 's' : ''} ago`;

    return date.toLocaleDateString('fi-FI');
}
