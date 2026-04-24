// ============================================================================
// BlogBoard Frontend - Main JavaScript
// ============================================================================

const API_BASE = 'http://localhost:8000';

// ============================================================================
// State Management
// ============================================================================

const state = {
    blogs: [],
    stats: null,
    currentDomain: '',
    currentSort: 'newest',
    theme: localStorage.getItem('theme') || 'light'
};

// ============================================================================
// Initialization
// ============================================================================

document.addEventListener('DOMContentLoaded', () => {
    initTheme();
    initEventListeners();
    loadInitialData();
});

function initTheme() {
    document.documentElement.setAttribute('data-theme', state.theme);
}

function initEventListeners() {
    // Theme toggle
    document.getElementById('themeToggle').addEventListener('click', toggleTheme);
    
    // Navigation
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const target = link.getAttribute('href').substring(1);
            scrollToSection(target);
            updateActiveNav(link);
        });
    });
    
    // Filters
    document.getElementById('domainFilter').addEventListener('change', handleFilterChange);
    document.getElementById('sortOrder').addEventListener('change', handleFilterChange);
    
    // Generate form
    document.getElementById('generateForm').addEventListener('submit', handleGenerate);
}

async function loadInitialData() {
    await Promise.all([
        loadStats(),
        loadBlogs(),
        loadCategories()
    ]);
}

// ============================================================================
// Theme
// ============================================================================

function toggleTheme() {
    state.theme = state.theme === 'light' ? 'dark' : 'light';
    document.documentElement.setAttribute('data-theme', state.theme);
    localStorage.setItem('theme', state.theme);
}

// ============================================================================
// Navigation
// ============================================================================

function scrollToSection(sectionId) {
    const section = document.getElementById(sectionId);
    if (section) {
        section.scrollIntoView({ behavior: 'smooth' });
    }
}

function updateActiveNav(activeLink) {
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
    });
    activeLink.classList.add('active');
}

// ============================================================================
// API Calls
// ============================================================================

async function apiCall(endpoint, options = {}) {
    try {
        const response = await fetch(`${API_BASE}${endpoint}`, {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            }
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'API request failed');
        }
        
        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        showToast(error.message, 'error');
        throw error;
    }
}

// ============================================================================
// Stats
// ============================================================================

async function loadStats() {
    try {
        const stats = await apiCall('/stats');
        state.stats = stats;
        renderStats(stats);
        updateHeroStats(stats);
    } catch (error) {
        console.error('Failed to load stats:', error);
    }
}

function updateHeroStats(stats) {
    const totalBlogsEl = document.getElementById('totalBlogs');
    if (totalBlogsEl) {
        animateNumber(totalBlogsEl, 0, stats.total_articles, 1000);
    }
}

function renderStats(stats) {
    const statsGrid = document.getElementById('statsGrid');
    
    const html = `
        <div class="stat-card">
            <div class="stat-card-value">${stats.total_articles}</div>
            <div class="stat-card-label">Total Articles</div>
        </div>
        ${Object.entries(stats.by_domain).map(([domain, count]) => `
            <div class="stat-card">
                <div class="stat-card-value">${count}</div>
                <div class="stat-card-label">${getDomainLabel(domain)}</div>
            </div>
        `).join('')}
    `;
    
    statsGrid.innerHTML = html;
}

// ============================================================================
// Categories
// ============================================================================

async function loadCategories() {
    try {
        const { domains } = await apiCall('/domains');
        renderCategories(domains);
    } catch (error) {
        console.error('Failed to load categories:', error);
    }
}

function renderCategories(domains) {
    const grid = document.getElementById('categoriesGrid');
    
    const icons = {
        ml: '🧠',
        dl: '🔬',
        nlp: '📝',
        cv: '👁️',
        genai: '✨',
        statistics: '📊',
        ainews: '📡'
    };
    
    const html = domains.map(domain => {
        const count = state.stats?.by_domain[domain.id] || 0;
        return `
            <div class="category-card" onclick="filterByDomain('${domain.id}')">
                <div class="category-icon">${icons[domain.id] || '📚'}</div>
                <div class="category-name">${domain.label}</div>
                <div class="category-count">${count} article${count !== 1 ? 's' : ''}</div>
            </div>
        `;
    }).join('');
    
    grid.innerHTML = html;
}

function filterByDomain(domain) {
    state.currentDomain = domain;
    document.getElementById('domainFilter').value = domain;
    loadBlogs();
    scrollToSection('blogs');
}

// ============================================================================
// Blogs
// ============================================================================

async function loadBlogs() {
    const blogsGrid = document.getElementById('blogsGrid');
    blogsGrid.innerHTML = '<div class="loading"><div class="spinner"></div><p>Loading articles...</p></div>';
    
    try {
        const params = new URLSearchParams();
        if (state.currentDomain) params.append('domain', state.currentDomain);
        params.append('sort', state.currentSort);
        
        const data = await apiCall(`/blogs?${params}`);
        state.blogs = data.blogs;
        renderBlogs(data.blogs);
    } catch (error) {
        blogsGrid.innerHTML = '<div class="empty-state">Failed to load blogs. Please try again.</div>';
    }
}

function renderBlogs(blogs) {
    const blogsGrid = document.getElementById('blogsGrid');
    
    if (blogs.length === 0) {
        blogsGrid.innerHTML = '<div class="empty-state">No articles found. Generate one to get started!</div>';
        return;
    }
    
    const html = blogs.map(blog => `
        <div class="blog-card" onclick="openBlog('${blog.category}', '${getSlugFromId(blog.id)}')">
            <div class="blog-card-header">
                <span class="blog-domain ${blog.category}">${blog.category.toUpperCase()}</span>
                <span class="blog-read-time">${blog.readTime}</span>
            </div>
            <div class="blog-card-body">
                <h3 class="blog-title">${blog.title}</h3>
                <p class="blog-description">${blog.description}</p>
                <div class="blog-meta">
                    <span>${formatDate(blog.date)}</span>
                    <span>→</span>
                </div>
            </div>
        </div>
    `).join('');
    
    blogsGrid.innerHTML = html;
}

function handleFilterChange() {
    state.currentDomain = document.getElementById('domainFilter').value;
    state.currentSort = document.getElementById('sortOrder').value;
    loadBlogs();
}

// ============================================================================
// Blog Modal
// ============================================================================

async function openBlog(domain, slug) {
    const modal = document.getElementById('blogModal');
    const content = document.getElementById('blogContent');
    
    modal.classList.add('active');
    content.innerHTML = '<div class="loading"><div class="spinner"></div><p>Loading article...</p></div>';
    
    try {
        const blog = await apiCall(`/blog/${domain}/${slug}`);
        renderBlogContent(blog);
    } catch (error) {
        content.innerHTML = '<div class="empty-state">Failed to load article.</div>';
    }
}

function renderBlogContent(blog) {
    const content = document.getElementById('blogContent');
    
    const html = `
        <div class="blog-header">
            <span class="blog-domain ${blog.metadata.category}">${blog.metadata.category.toUpperCase()}</span>
            <h1>${blog.metadata.title}</h1>
            <div class="blog-meta">
                <span>${formatDate(blog.metadata.date)}</span>
                <span>•</span>
                <span>${blog.metadata.readTime}</span>
            </div>
            <p class="blog-description">${blog.metadata.description}</p>
        </div>
        <div class="blog-body">
            ${marked.parse(blog.content)}
        </div>
    `;
    
    content.innerHTML = html;
}

function closeBlogModal() {
    document.getElementById('blogModal').classList.remove('active');
}

// ============================================================================
// Generate Blog
// ============================================================================

async function handleGenerate(e) {
    e.preventDefault();
    
    const form = e.target;
    const formData = new FormData(form);
    const btn = document.getElementById('generateBtn');
    const resultDiv = document.getElementById('generateResult');
    
    const data = {
        topic: formData.get('topic'),
        domain: formData.get('domain'),
        subtopics: formData.get('subtopics') || null,
        dry_run: formData.get('dryRun') === 'true'
    };
    
    // Update button state
    btn.disabled = true;
    btn.classList.add('btn-loading');
    resultDiv.style.display = 'none';
    
    try {
        showToast('Generating article... This may take 30-60 seconds', 'info');
        
        const result = await apiCall('/generate', {
            method: 'POST',
            body: JSON.stringify(data)
        });
        
        if (result.success) {
            showGenerateSuccess(result.article);
            form.reset();
            // Reload blogs to show new article
            await loadBlogs();
            await loadStats();
        } else {
            showGenerateError(result.error);
        }
    } catch (error) {
        showGenerateError(error.message);
    } finally {
        btn.disabled = false;
        btn.classList.remove('btn-loading');
    }
}

function showGenerateSuccess(article) {
    const resultDiv = document.getElementById('generateResult');
    resultDiv.className = 'generate-result result-success';
    resultDiv.style.display = 'block';
    
    resultDiv.innerHTML = `
        <h3>✅ Article Generated Successfully!</h3>
        <p><strong>Title:</strong> ${article.title}</p>
        <p><strong>Domain:</strong> ${article.domain.toUpperCase()}</p>
        <p><strong>Read Time:</strong> ${article.read_time}</p>
        <p><strong>Date:</strong> ${article.date}</p>
        ${article.description ? `<p><strong>Description:</strong> ${article.description}</p>` : ''}
        <button class="btn btn-primary" onclick="openBlog('${article.domain}', '${article.slug}')">
            View Article →
        </button>
    `;
    
    showToast('Article generated successfully!', 'success');
    scrollToSection('generate');
}

function showGenerateError(error) {
    const resultDiv = document.getElementById('generateResult');
    resultDiv.className = 'generate-result result-error';
    resultDiv.style.display = 'block';
    
    resultDiv.innerHTML = `
        <h3>❌ Generation Failed</h3>
        <p>${error}</p>
    `;
    
    showToast('Failed to generate article', 'error');
}

// ============================================================================
// Toast Notifications
// ============================================================================

function showToast(message, type = 'info') {
    const container = document.getElementById('toastContainer');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    
    container.appendChild(toast);
    
    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 5000);
}

// ============================================================================
// Utility Functions
// ============================================================================

function formatDate(dateStr) {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

function getSlugFromId(id) {
    // Extract slug from "blogs/domain/slug.md"
    return id.split('/').pop().replace('.md', '');
}

function getDomainLabel(domain) {
    const labels = {
        ml: 'Machine Learning',
        dl: 'Deep Learning',
        nlp: 'NLP',
        cv: 'Computer Vision',
        genai: 'Generative AI',
        statistics: 'Statistics',
        ainews: 'AI News'
    };
    return labels[domain] || domain.toUpperCase();
}

function animateNumber(element, start, end, duration) {
    const range = end - start;
    const increment = range / (duration / 16);
    let current = start;
    
    const timer = setInterval(() => {
        current += increment;
        if (current >= end) {
            element.textContent = end;
            clearInterval(timer);
        } else {
            element.textContent = Math.floor(current);
        }
    }, 16);
}

// ============================================================================
// Global Functions (called from HTML)
// ============================================================================

window.scrollToSection = scrollToSection;
window.filterByDomain = filterByDomain;
window.openBlog = openBlog;
window.closeBlogModal = closeBlogModal;
