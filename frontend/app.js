// API Base URL
const API_BASE = 'http://localhost:8000';

// DOM Elements
const fileInput = document.getElementById('fileInput');
const uploadArea = document.getElementById('uploadArea');
const uploadProgress = document.getElementById('uploadProgress');
const progressFill = document.getElementById('progressFill');
const progressText = document.getElementById('progressText');
const queryInput = document.getElementById('queryInput');
const sendButton = document.getElementById('sendButton');
const chatMessages = document.getElementById('chatMessages');
const documentList = document.getElementById('documentList');
const docCount = document.getElementById('docCount');
const chunkCount = document.getElementById('chunkCount');
const apiKeyInput = document.getElementById('apiKeyInput');
const saveApiKeyButton = document.getElementById('saveApiKey');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadApiKey();
    loadDocuments();
    loadStats();
    setupEventListeners();
});

// Setup Event Listeners
function setupEventListeners() {
    // Upload area click
    uploadArea.addEventListener('click', () => fileInput.click());

    // File input change
    fileInput.addEventListener('change', handleFileSelect);

    // Drag and drop
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('drag-over');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('drag-over');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('drag-over');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileUpload(files[0]);
        }
    });

    // Send message
    sendButton.addEventListener('click', handleSendMessage);
    queryInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSendMessage();
        }
    });

    // Save API key
    saveApiKeyButton.addEventListener('click', saveApiKey);
}

// API Key Management
function loadApiKey() {
    const apiKey = localStorage.getItem('openrouter_api_key');
    if (apiKey) {
        apiKeyInput.value = apiKey;
    }
}

function saveApiKey() {
    const apiKey = apiKeyInput.value.trim();
    if (apiKey) {
        localStorage.setItem('openrouter_api_key', apiKey);
        showNotification('API key saved successfully!', 'success');
    } else {
        showNotification('Please enter a valid API key', 'error');
    }
}

// File Handling
function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        handleFileUpload(file);
    }
}

async function handleFileUpload(file) {
    // Validate file type
    const allowedTypes = ['.pdf', '.docx', '.txt'];
    const fileExt = '.' + file.name.split('.').pop().toLowerCase();

    if (!allowedTypes.includes(fileExt)) {
        showNotification('Please upload PDF, DOCX, or TXT files only', 'error');
        return;
    }

    // Show progress
    uploadProgress.style.display = 'block';
    progressFill.style.width = '0%';
    progressText.textContent = 'Uploading...';

    const formData = new FormData();
    formData.append('file', file);

    try {
        // Simulate progress
        let progress = 0;
        const progressInterval = setInterval(() => {
            progress += 10;
            if (progress <= 90) {
                progressFill.style.width = progress + '%';
            }
        }, 200);

        const response = await fetch(`${API_BASE}/upload`, {
            method: 'POST',
            body: formData
        });

        clearInterval(progressInterval);
        progressFill.style.width = '100%';

        const data = await response.json();

        if (response.ok) {
            progressText.textContent = 'Upload complete!';
            showNotification(`${file.name} uploaded successfully!`, 'success');

            // Reload documents and stats
            await loadDocuments();
            await loadStats();

            // Reset after delay
            setTimeout(() => {
                uploadProgress.style.display = 'none';
                fileInput.value = '';
            }, 2000);
        } else {
            throw new Error(data.detail || 'Upload failed');
        }
    } catch (error) {
        console.error('Upload error:', error);
        showNotification('Upload failed: ' + error.message, 'error');
        uploadProgress.style.display = 'none';
    }
}

// Document Management
async function loadDocuments() {
    try {
        const response = await fetch(`${API_BASE}/documents`);
        const data = await response.json();

        if (data.success && data.documents.length > 0) {
            renderDocuments(data.documents);
        } else {
            documentList.innerHTML = '<p class="empty-state">No documents uploaded yet</p>';
        }
    } catch (error) {
        console.error('Error loading documents:', error);
    }
}

function renderDocuments(documents) {
    documentList.innerHTML = '';

    documents.forEach(doc => {
        const docEl = document.createElement('div');
        docEl.className = 'document-item';

        const uploadDate = new Date(doc.upload_time).toLocaleDateString();

        docEl.innerHTML = `
            <div class="document-name">${doc.filename}</div>
            <div class="document-meta">
                <span>${uploadDate}</span>
                <button class="delete-button" onclick="deleteDocument('${doc.doc_id}')">Delete</button>
            </div>
        `;

        documentList.appendChild(docEl);
    });
}

async function deleteDocument(docId) {
    if (!confirm('Are you sure you want to delete this document?')) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/documents/${docId}`, {
            method: 'DELETE'
        });

        const data = await response.json();

        if (response.ok) {
            showNotification('Document deleted successfully', 'success');
            await loadDocuments();
            await loadStats();
        } else {
            throw new Error(data.detail || 'Delete failed');
        }
    } catch (error) {
        console.error('Delete error:', error);
        showNotification('Delete failed: ' + error.message, 'error');
    }
}

// Stats
async function loadStats() {
    try {
        const response = await fetch(`${API_BASE}/stats`);
        const data = await response.json();

        if (data.success) {
            docCount.textContent = data.stats.total_documents;
            chunkCount.textContent = data.stats.total_chunks;
        }
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Chat Functionality
async function handleSendMessage() {
    const query = queryInput.value.trim();

    if (!query) {
        return;
    }

    // Check API key
    const apiKey = localStorage.getItem('openrouter_api_key');
    if (!apiKey) {
        showNotification('Please save your OpenRouter API key first', 'error');
        return;
    }

    // Clear input
    queryInput.value = '';

    // Remove welcome message if present
    const welcomeMsg = chatMessages.querySelector('.welcome-message');
    if (welcomeMsg) {
        welcomeMsg.remove();
    }

    // Add user message
    addMessage(query, 'user');

    // Disable input while processing
    sendButton.disabled = true;
    queryInput.disabled = true;

    // Add loading indicator
    const loadingId = addLoadingMessage();

    try {
        // Set API key in environment (via backend .env file)
        // For now, we'll pass it in the request or use the .env file

        const response = await fetch(`${API_BASE}/query`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                query: query,
                n_results: 5
            })
        });

        const data = await response.json();

        // Remove loading indicator
        removeLoadingMessage(loadingId);

        if (response.ok) {
            addMessage(data.answer, 'assistant', data.sources);
        } else {
            throw new Error(data.detail || 'Query failed');
        }
    } catch (error) {
        console.error('Query error:', error);
        removeLoadingMessage(loadingId);
        addMessage('Sorry, I encountered an error: ' + error.message, 'assistant');
        showNotification('Query failed: ' + error.message, 'error');
    } finally {
        // Re-enable input
        sendButton.disabled = false;
        queryInput.disabled = false;
        queryInput.focus();
    }
}

function addMessage(text, type, sources = null) {
    const messageEl = document.createElement('div');
    messageEl.className = `message ${type}-message`;

    const avatar = type === 'user' ? '👤' : '🤖';

    let sourcesHtml = '';
    if (sources && sources.length > 0) {
        sourcesHtml = `
            <div class="message-sources">
                <div class="sources-title">📚 Sources:</div>
                ${sources.map((source, idx) => `
                    <div class="source-item">
                        <span class="source-filename">${source.filename}</span> - Chunk ${source.chunk_id}
                    </div>
                `).join('')}
            </div>
        `;
    }

    messageEl.innerHTML = `
        <div class="message-avatar">${avatar}</div>
        <div class="message-content">
            <div class="message-text">${text}</div>
            ${sourcesHtml}
        </div>
    `;

    chatMessages.appendChild(messageEl);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function addLoadingMessage() {
    const loadingId = 'loading-' + Date.now();
    const messageEl = document.createElement('div');
    messageEl.className = 'message assistant-message';
    messageEl.id = loadingId;

    messageEl.innerHTML = `
        <div class="message-avatar">🤖</div>
        <div class="message-content">
            <div class="message-text">
                <div class="loading-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                </div>
            </div>
        </div>
    `;

    chatMessages.appendChild(messageEl);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    return loadingId;
}

function removeLoadingMessage(loadingId) {
    const loadingEl = document.getElementById(loadingId);
    if (loadingEl) {
        loadingEl.remove();
    }
}

// Notifications
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${type === 'success' ? 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)' :
            type === 'error' ? 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)' :
                'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'};
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 12px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.37);
        z-index: 1000;
        animation: slideIn 0.3s ease-out;
        max-width: 300px;
        font-size: 0.9rem;
    `;
    notification.textContent = message;

    document.body.appendChild(notification);

    // Remove after 3 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease-out';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Make deleteDocument available globally
window.deleteDocument = deleteDocument;
