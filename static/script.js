/**
 * Voice Assistant Dashboard — Client-Side JavaScript
 * 
 * Handles all UI interactions, API calls, dynamic DOM updates,
 * tab navigation, and toast notifications.
 */

// ─── Configuration ──────────────────────────────────────────────────────────────
const API_BASE = window.location.origin;

// ─── DOM Elements ───────────────────────────────────────────────────────────────
const elements = {
    // Status
    statusDot: document.getElementById('status-dot'),
    statusText: document.getElementById('status-text'),

    // Tabs
    tabButtons: document.querySelectorAll('.tab-btn'),
    tabPanels: document.querySelectorAll('.tab-panel'),

    // Assistant
    chatMessages: document.getElementById('chat-messages'),
    commandInput: document.getElementById('command-input'),
    btnSend: document.getElementById('btn-send'),
    btnMic: document.getElementById('btn-mic'),

    // Weather
    weatherCityInput: document.getElementById('weather-city-input'),
    btnWeatherSearch: document.getElementById('btn-weather-search'),
    weatherResult: document.getElementById('weather-result'),
    cityChips: document.querySelectorAll('.city-chip'),

    // News
    categoryChips: document.querySelectorAll('.category-chip'),
    newsGrid: document.getElementById('news-grid'),

    // Reminders
    reminderTitle: document.getElementById('reminder-title'),
    reminderDate: document.getElementById('reminder-date'),
    reminderTime: document.getElementById('reminder-time'),
    btnAddReminder: document.getElementById('btn-add-reminder'),
    remindersList: document.getElementById('reminders-list'),

    // History
    historyList: document.getElementById('history-list'),

    // Toast
    toastContainer: document.getElementById('toast-container'),
};


// ─── Initialization ─────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    initTabs();
    initAssistant();
    initWeather();
    initNews();
    initReminders();
    checkServerHealth();

    // Set default date to today
    const today = new Date().toISOString().split('T')[0];
    elements.reminderDate.value = today;

    // Set default time to next hour
    const now = new Date();
    now.setHours(now.getHours() + 1, 0, 0, 0);
    elements.reminderTime.value = now.toTimeString().slice(0, 5);
});


// ─── Server Health Check ────────────────────────────────────────────────────────
async function checkServerHealth() {
    try {
        const response = await fetch(`${API_BASE}/health`);
        if (response.ok) {
            elements.statusDot.classList.add('connected');
            elements.statusDot.classList.remove('error');
            elements.statusText.textContent = 'Connected';
        } else {
            throw new Error('Server unhealthy');
        }
    } catch (error) {
        elements.statusDot.classList.add('error');
        elements.statusDot.classList.remove('connected');
        elements.statusText.textContent = 'Disconnected';
    }
}


// ─── Tab Navigation ─────────────────────────────────────────────────────────────
function initTabs() {
    elements.tabButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const tabId = btn.dataset.tab;

            // Update buttons
            elements.tabButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            // Update panels
            elements.tabPanels.forEach(p => p.classList.remove('active'));
            document.getElementById(`panel-${tabId}`).classList.add('active');

            // Load data for certain tabs
            if (tabId === 'reminders') loadReminders();
            if (tabId === 'history') loadHistory();
        });
    });
}


// ─── Assistant Chat ─────────────────────────────────────────────────────────────
function initAssistant() {
    // Send on button click
    elements.btnSend.addEventListener('click', sendCommand);

    // Send on Enter key
    elements.commandInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendCommand();
        }
    });

    // Microphone button
    elements.btnMic.addEventListener('click', activateMicrophone);
}

async function sendCommand() {
    const command = elements.commandInput.value.trim();
    if (!command) return;

    // Add user bubble
    addChatBubble(command, 'user');
    elements.commandInput.value = '';

    // Show loading
    const loadingId = addLoadingBubble();

    try {
        const response = await fetch(`${API_BASE}/voice-command`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ command }),
        });

        removeElement(loadingId);

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Request failed');
        }

        const data = await response.json();
        addChatBubble(data.response_text, 'bot');

    } catch (error) {
        removeElement(loadingId);
        addChatBubble(`Sorry, something went wrong: ${error.message}`, 'bot');
        showToast(error.message, 'error');
    }
}

async function activateMicrophone() {
    const btn = elements.btnMic;

    if (btn.classList.contains('listening')) return;

    btn.classList.add('listening');
    addChatBubble('🎤 Listening...', 'bot');

    try {
        const response = await fetch(`${API_BASE}/voice-listen`, {
            method: 'POST',
        });

        btn.classList.remove('listening');

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Microphone failed');
        }

        const data = await response.json();

        if (data.intent !== 'error') {
            // Show what was heard
            addChatBubble(`🎤 "${data.data?.transcription_engine ? 'Heard' : 'Command'}: ${data.response_text.split('\n')[0]}"`, 'user');
        }
        addChatBubble(data.response_text, 'bot');

    } catch (error) {
        btn.classList.remove('listening');
        addChatBubble(`Microphone error: ${error.message}`, 'bot');
        showToast('Microphone not available. Use text input instead.', 'warning');
    }
}

function addChatBubble(text, type) {
    const bubble = document.createElement('div');
    bubble.className = `chat-bubble ${type}`;

    const avatar = document.createElement('div');
    avatar.className = 'bubble-avatar';
    avatar.textContent = type === 'user' ? '👤' : '🤖';

    const content = document.createElement('div');
    content.className = 'bubble-content';

    // Convert newlines to paragraphs
    const lines = text.split('\n').filter(l => l.trim());
    lines.forEach(line => {
        const p = document.createElement('p');
        p.textContent = line;
        content.appendChild(p);
    });

    bubble.appendChild(avatar);
    bubble.appendChild(content);
    elements.chatMessages.appendChild(bubble);

    // Scroll to bottom
    elements.chatMessages.scrollTop = elements.chatMessages.scrollHeight;

    return bubble;
}

function addLoadingBubble() {
    const id = 'loading-' + Date.now();
    const bubble = document.createElement('div');
    bubble.className = 'chat-bubble bot';
    bubble.id = id;

    bubble.innerHTML = `
        <div class="bubble-avatar">🤖</div>
        <div class="bubble-content">
            <div class="loading-bubble">
                <span></span><span></span><span></span>
            </div>
        </div>
    `;

    elements.chatMessages.appendChild(bubble);
    elements.chatMessages.scrollTop = elements.chatMessages.scrollHeight;
    return id;
}


// ─── Weather ────────────────────────────────────────────────────────────────────
function initWeather() {
    elements.btnWeatherSearch.addEventListener('click', () => {
        const city = elements.weatherCityInput.value.trim();
        if (city) fetchWeather(city);
    });

    elements.weatherCityInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            const city = elements.weatherCityInput.value.trim();
            if (city) fetchWeather(city);
        }
    });

    elements.cityChips.forEach(chip => {
        chip.addEventListener('click', () => {
            const city = chip.dataset.city;
            elements.weatherCityInput.value = city;
            fetchWeather(city);
        });
    });
}

async function fetchWeather(city) {
    elements.weatherResult.innerHTML = `
        <div class="weather-placeholder">
            <div class="spinner"></div>
            <p>Fetching weather for ${city}...</p>
        </div>
    `;

    try {
        const response = await fetch(`${API_BASE}/weather/${encodeURIComponent(city)}`);

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to fetch weather');
        }

        const data = await response.json();
        renderWeatherCard(data);
        showToast(`Weather loaded for ${data.city}`, 'success');

    } catch (error) {
        elements.weatherResult.innerHTML = `
            <div class="weather-placeholder">
                <p style="color: var(--color-error);">❌ ${error.message}</p>
            </div>
        `;
        showToast(error.message, 'error');
    }
}

function renderWeatherCard(data) {
    elements.weatherResult.innerHTML = `
        <div class="weather-card">
            <div class="weather-card-header">
                <div>
                    <div class="weather-city">${data.city}</div>
                    <div class="weather-desc">${data.description}</div>
                </div>
                <div class="weather-temp-big">${data.temperature}°</div>
            </div>
            <div class="weather-stats">
                <div class="weather-stat">
                    <div class="weather-stat-label">Feels Like</div>
                    <div class="weather-stat-value">${data.feels_like}°C</div>
                </div>
                <div class="weather-stat">
                    <div class="weather-stat-label">Humidity</div>
                    <div class="weather-stat-value">${data.humidity}%</div>
                </div>
                <div class="weather-stat">
                    <div class="weather-stat-label">Wind Speed</div>
                    <div class="weather-stat-value">${data.wind_speed} m/s</div>
                </div>
            </div>
        </div>
    `;
}


// ─── News ───────────────────────────────────────────────────────────────────────
function initNews() {
    elements.categoryChips.forEach(chip => {
        chip.addEventListener('click', () => {
            elements.categoryChips.forEach(c => c.classList.remove('active'));
            chip.classList.add('active');
            fetchNews(chip.dataset.category);
        });
    });

    // Load general news on init
    fetchNews('');
}

async function fetchNews(category) {
    elements.newsGrid.innerHTML = `
        <div class="news-placeholder">
            <div class="spinner"></div>
            <p>Loading headlines...</p>
        </div>
    `;

    try {
        const url = category
            ? `${API_BASE}/news?category=${encodeURIComponent(category)}`
            : `${API_BASE}/news`;

        const response = await fetch(url);

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to fetch news');
        }

        const data = await response.json();
        renderNewsArticles(data.articles);

    } catch (error) {
        elements.newsGrid.innerHTML = `
            <div class="news-placeholder">
                <p style="color: var(--color-error);">❌ ${error.message}</p>
            </div>
        `;
        showToast(error.message, 'error');
    }
}

function renderNewsArticles(articles) {
    if (!articles || articles.length === 0) {
        elements.newsGrid.innerHTML = `
            <div class="news-placeholder">
                <p>No articles found for this category.</p>
            </div>
        `;
        return;
    }

    elements.newsGrid.innerHTML = articles.map((article, i) => `
        <a href="${article.url}" target="_blank" rel="noopener noreferrer" class="news-article" style="animation-delay: ${i * 0.08}s">
            <div class="news-article-number">${i + 1}</div>
            <div class="news-article-body">
                <div class="news-article-title">${escapeHtml(article.title)}</div>
                ${article.description ? `<div class="news-article-desc">${escapeHtml(article.description)}</div>` : ''}
                <div class="news-article-meta">
                    <span class="news-source-badge">${escapeHtml(article.source)}</span>
                    <span>${formatDate(article.published_at)}</span>
                </div>
            </div>
        </a>
    `).join('');
}


// ─── Reminders ──────────────────────────────────────────────────────────────────
function initReminders() {
    elements.btnAddReminder.addEventListener('click', createReminder);
    loadReminders();
}

async function createReminder() {
    const title = elements.reminderTitle.value.trim();
    const date = elements.reminderDate.value;
    const time = elements.reminderTime.value;

    if (!title) {
        showToast('Please enter a reminder title.', 'warning');
        elements.reminderTitle.focus();
        return;
    }

    if (!date || !time) {
        showToast('Please select both date and time.', 'warning');
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/reminders`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ title, date, time }),
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to create reminder');
        }

        elements.reminderTitle.value = '';
        showToast('Reminder created successfully!', 'success');
        loadReminders();

    } catch (error) {
        showToast(error.message, 'error');
    }
}

async function loadReminders() {
    try {
        const response = await fetch(`${API_BASE}/reminders`);

        if (!response.ok) throw new Error('Failed to load reminders');

        const reminders = await response.json();
        renderReminders(reminders);

    } catch (error) {
        elements.remindersList.innerHTML = `
            <div class="weather-placeholder">
                <p style="color: var(--color-error);">❌ ${error.message}</p>
            </div>
        `;
    }
}

function renderReminders(reminders) {
    if (!reminders || reminders.length === 0) {
        elements.remindersList.innerHTML = `
            <div class="weather-placeholder">
                <p>No reminders yet. Create one above!</p>
            </div>
        `;
        return;
    }

    elements.remindersList.innerHTML = reminders.map(r => `
        <div class="reminder-item" data-id="${r.id}">
            <div class="reminder-icon">📌</div>
            <div class="reminder-details">
                <div class="reminder-title">${escapeHtml(r.title)}</div>
                <div class="reminder-datetime">📅 ${r.date} &nbsp;•&nbsp; 🕐 ${r.time}</div>
            </div>
            <span class="reminder-status ${r.status}">${r.status}</span>
            <button class="btn-delete" onclick="deleteReminder('${r.id}')" title="Delete reminder">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>
                </svg>
            </button>
        </div>
    `).join('');
}

async function deleteReminder(id) {
    try {
        const response = await fetch(`${API_BASE}/reminders/${id}`, {
            method: 'DELETE',
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to delete');
        }

        showToast('Reminder deleted.', 'success');
        loadReminders();

    } catch (error) {
        showToast(error.message, 'error');
    }
}

// Make deleteReminder globally accessible for onclick handlers
window.deleteReminder = deleteReminder;


// ─── History ────────────────────────────────────────────────────────────────────
async function loadHistory() {
    try {
        const response = await fetch(`${API_BASE}/history?limit=50`);

        if (!response.ok) throw new Error('Failed to load history');

        const data = await response.json();
        renderHistory(data.conversations);

    } catch (error) {
        elements.historyList.innerHTML = `
            <div class="history-placeholder">
                <p style="color: var(--color-error);">❌ ${error.message}</p>
            </div>
        `;
    }
}

function renderHistory(conversations) {
    if (!conversations || conversations.length === 0) {
        elements.historyList.innerHTML = `
            <div class="history-placeholder">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="64" height="64">
                    <circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>
                </svg>
                <p>No conversation history yet. Start chatting with the assistant!</p>
            </div>
        `;
        return;
    }

    elements.historyList.innerHTML = conversations.map(c => `
        <div class="history-item">
            <div class="history-item-header">
                <span class="history-intent-badge">${c.intent}</span>
                <span class="history-timestamp">${formatDate(c.timestamp)}</span>
            </div>
            <div class="history-command">👤 ${escapeHtml(c.user_command)}</div>
            <div class="history-response">🤖 ${escapeHtml(c.response)}</div>
        </div>
    `).join('');
}


// ─── Toast Notifications ────────────────────────────────────────────────────────
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;

    elements.toastContainer.appendChild(toast);

    // Auto-remove after 4 seconds
    setTimeout(() => {
        toast.style.animation = 'toastOut 0.3s ease forwards';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}


// ─── Utility Functions ──────────────────────────────────────────────────────────
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatDate(dateStr) {
    if (!dateStr) return '';
    try {
        const date = new Date(dateStr);
        if (isNaN(date.getTime())) return dateStr;
        return date.toLocaleString('en-IN', {
            day: 'numeric',
            month: 'short',
            year: 'numeric',
            hour: '2-digit',
            minute: '2-digit',
        });
    } catch {
        return dateStr;
    }
}

function removeElement(id) {
    const el = document.getElementById(id);
    if (el) el.remove();
}
