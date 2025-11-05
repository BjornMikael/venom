// State
let articleId = null;
let isNewArticle = true;
let autoSaveInterval = null;
let easyMDE = null;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    articleId = document.getElementById('article-id').value;
    isNewArticle = !articleId;

    initMarkdownEditor();
    setupEventListeners();
    setupAutoSave();
});

// Initialize Markdown Editor
function initMarkdownEditor() {
    easyMDE = new EasyMDE({
        element: document.getElementById('content'),
        autofocus: true,
        spellChecker: false,
        autosave: {
            enabled: false // We handle autosave ourselves
        },
        placeholder: 'Start writing your article in markdown...',
        status: ['lines', 'words', 'cursor'],
        toolbar: [
            'bold', 'italic', 'heading', '|',
            'quote', 'unordered-list', 'ordered-list', '|',
            'link', 'image', '|',
            'preview', 'side-by-side', 'fullscreen', '|',
            'guide'
        ]
    });
}

// Setup event listeners
function setupEventListeners() {
    document.getElementById('save-btn').addEventListener('click', saveArticle);
    document.getElementById('save-draft-btn').addEventListener('click', saveToDrive);
    document.getElementById('publish-btn').addEventListener('click', openPublishModal);

    // Publish modal
    const publishModal = document.getElementById('publish-modal');
    document.getElementById('confirm-publish-btn').addEventListener('click', publishArticle);
    document.getElementById('cancel-publish-btn').addEventListener('click', () => {
        publishModal.classList.remove('active');
    });

    // Schedule option
    document.querySelectorAll('input[name="publish-type"]').forEach(radio => {
        radio.addEventListener('change', (e) => {
            const scheduleGroup = document.getElementById('schedule-date-group');
            scheduleGroup.style.display = e.target.value === 'future' ? 'block' : 'none';
        });
    });
}

// Setup auto-save
function setupAutoSave() {
    // Auto-save every 2 minutes
    autoSaveInterval = setInterval(() => {
        if (!isNewArticle) {
            saveArticle(true);
        }
    }, 120000); // 2 minutes
}

// Save article
async function saveArticle(silent = false) {
    const title = document.getElementById('title').value.trim();
    const content = easyMDE.value();
    const author = document.getElementById('author').value.trim();
    const category = document.getElementById('category').value.trim();
    const tags = document.getElementById('tags').value.trim();

    if (!title) {
        if (!silent) alert('Please enter a title');
        return;
    }

    const data = {
        title,
        content,
        author,
        category,
        tags
    };

    try {
        let response;

        if (isNewArticle) {
            // Create new article
            response = await fetch('/api/articles', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            if (result.success) {
                articleId = result.article.id;
                isNewArticle = false;

                // Update URL without reloading
                window.history.replaceState({}, '', `/editor/${articleId}`);

                if (!silent) {
                    showNotification('Article created!', 'success');
                }
            }
        } else {
            // Update existing article
            response = await fetch(`/api/articles/${articleId}`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });

            if (response.ok) {
                if (!silent) {
                    showNotification('Article saved!', 'success');
                }
            }
        }
    } catch (error) {
        console.error('Error saving article:', error);
        if (!silent) {
            showNotification('Error saving article', 'error');
        }
    }
}

// Save to Google Drive
async function saveToDrive() {
    if (isNewArticle) {
        await saveArticle();
    }

    if (!articleId) {
        alert('Please save the article first');
        return;
    }

    const btn = document.getElementById('save-draft-btn');
    btn.disabled = true;
    btn.textContent = '☁️ Saving...';

    try {
        const response = await fetch(`/api/articles/${articleId}/save-draft`, {
            method: 'POST'
        });

        const result = await response.json();

        if (result.success) {
            showNotification('Draft saved to Google Drive!', 'success');
            btn.textContent = '☁️ Saved to Drive';
            setTimeout(() => {
                btn.textContent = '☁️ Save to Drive';
                btn.disabled = false;
            }, 2000);
        } else {
            throw new Error(result.error);
        }
    } catch (error) {
        console.error('Error saving to Drive:', error);
        showNotification('Error saving to Google Drive', 'error');
        btn.textContent = '☁️ Save to Drive';
        btn.disabled = false;
    }
}

// Open publish modal
function openPublishModal() {
    if (isNewArticle) {
        saveArticle().then(() => {
            document.getElementById('publish-modal').classList.add('active');
        });
    } else {
        document.getElementById('publish-modal').classList.add('active');
    }
}

// Publish article
async function publishArticle() {
    if (!articleId) {
        alert('Please save the article first');
        return;
    }

    const publishType = document.querySelector('input[name="publish-type"]:checked').value;
    let data = { status: publishType };

    if (publishType === 'future') {
        const scheduleDate = document.getElementById('schedule-date').value;
        if (!scheduleDate) {
            alert('Please select a schedule date');
            return;
        }
        data.scheduled_for = new Date(scheduleDate).toISOString();
    }

    const btn = document.getElementById('confirm-publish-btn');
    btn.disabled = true;
    btn.textContent = 'Publishing...';

    try {
        const response = await fetch(`/api/articles/${articleId}/publish`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (result.success) {
            showNotification('Article published to WordPress!', 'success');
            document.getElementById('publish-modal').classList.remove('active');

            // Reload page to show updated status
            setTimeout(() => {
                window.location.reload();
            }, 1000);
        } else {
            throw new Error(result.error);
        }
    } catch (error) {
        console.error('Error publishing article:', error);
        showNotification('Error publishing to WordPress: ' + error.message, 'error');
        btn.textContent = 'Publish';
        btn.disabled = false;
    }
}

// Show notification
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;

    // Add styles
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 1rem 1.5rem;
        background: ${type === 'success' ? '#27ae60' : type === 'error' ? '#e74c3c' : '#3498db'};
        color: white;
        border-radius: 6px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        z-index: 10000;
        animation: slideIn 0.3s ease-out;
    `;

    document.body.appendChild(notification);

    // Remove after 3 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease-in';
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 3000);
}

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(400px);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(400px);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// Clean up on page unload
window.addEventListener('beforeunload', () => {
    if (autoSaveInterval) {
        clearInterval(autoSaveInterval);
    }
});
