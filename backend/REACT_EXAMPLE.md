# React Integration Example

## Complete React Component Examples

### 1. Blog Generator Component

```jsx
import React, { useState } from 'react';

const API_BASE = 'http://localhost:8000';

function BlogGenerator() {
  const [topic, setTopic] = useState('');
  const [domain, setDomain] = useState('ml');
  const [subtopics, setSubtopics] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const domains = [
    { id: 'ml', label: 'Machine Learning' },
    { id: 'dl', label: 'Deep Learning' },
    { id: 'nlp', label: 'Natural Language Processing' },
    { id: 'cv', label: 'Computer Vision' },
    { id: 'genai', label: 'Generative AI' },
    { id: 'statistics', label: 'Statistics' },
    { id: 'ainews', label: 'AI News' }
  ];

  const handleGenerate = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await fetch(`${API_BASE}/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          topic,
          domain,
          subtopics: subtopics || null,
          dry_run: false
        })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || 'Generation failed');
      }

      if (data.success) {
        setResult(data.article);
      } else {
        throw new Error(data.error || 'Unknown error');
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="blog-generator">
      <h2>Generate AI Blog Article</h2>
      
      <form onSubmit={handleGenerate}>
        <div className="form-group">
          <label>Domain:</label>
          <select 
            value={domain} 
            onChange={(e) => setDomain(e.target.value)}
            required
          >
            {domains.map(d => (
              <option key={d.id} value={d.id}>{d.label}</option>
            ))}
          </select>
        </div>

        <div className="form-group">
          <label>Topic:</label>
          <input
            type="text"
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            placeholder="e.g., Neural Networks Explained"
            required
            minLength={3}
          />
        </div>

        <div className="form-group">
          <label>Subtopics (optional):</label>
          <input
            type="text"
            value={subtopics}
            onChange={(e) => setSubtopics(e.target.value)}
            placeholder="e.g., backpropagation, activation functions"
          />
        </div>

        <button type="submit" disabled={loading}>
          {loading ? 'Generating... (30-60s)' : 'Generate Blog'}
        </button>
      </form>

      {error && (
        <div className="error">
          <strong>Error:</strong> {error}
        </div>
      )}

      {result && (
        <div className="result">
          <h3>✅ Blog Generated Successfully!</h3>
          <p><strong>Title:</strong> {result.title}</p>
          <p><strong>Slug:</strong> {result.slug}</p>
          <p><strong>Date:</strong> {result.date}</p>
          <p><strong>Read Time:</strong> {result.read_time}</p>
          <p><strong>Description:</strong> {result.description}</p>
          <a href={`/blog/${result.domain}/${result.slug}`}>
            View Article →
          </a>
        </div>
      )}
    </div>
  );
}

export default BlogGenerator;
```

---

### 2. Blog List Component

```jsx
import React, { useState, useEffect } from 'react';

const API_BASE = 'http://localhost:8000';

function BlogList({ domain = null }) {
  const [blogs, setBlogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [sortOrder, setSortOrder] = useState('newest');

  useEffect(() => {
    fetchBlogs();
  }, [domain, sortOrder]);

  const fetchBlogs = async () => {
    setLoading(true);
    setError(null);

    try {
      const params = new URLSearchParams();
      if (domain) params.append('domain', domain);
      params.append('sort', sortOrder);

      const response = await fetch(`${API_BASE}/blogs?${params}`);
      const data = await response.json();

      if (!response.ok) {
        throw new Error('Failed to fetch blogs');
      }

      setBlogs(data.blogs);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div>Loading blogs...</div>;
  if (error) return <div>Error: {error}</div>;

  return (
    <div className="blog-list">
      <div className="header">
        <h2>{domain ? `${domain.toUpperCase()} Blogs` : 'All Blogs'}</h2>
        <select 
          value={sortOrder} 
          onChange={(e) => setSortOrder(e.target.value)}
        >
          <option value="newest">Newest First</option>
          <option value="oldest">Oldest First</option>
        </select>
      </div>

      <div className="blogs">
        {blogs.length === 0 ? (
          <p>No blogs found.</p>
        ) : (
          blogs.map(blog => (
            <div key={blog.id} className="blog-card">
              <span className="category">{blog.category.toUpperCase()}</span>
              <h3>{blog.title}</h3>
              <p>{blog.description}</p>
              <div className="meta">
                <span>{blog.date}</span>
                <span>{blog.readTime}</span>
              </div>
              <a href={`/blog/${blog.category}/${blog.id.split('/').pop().replace('.md', '')}`}>
                Read More →
              </a>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

export default BlogList;
```

---

### 3. Blog Detail Component

```jsx
import React, { useState, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';

const API_BASE = 'http://localhost:8000';

function BlogDetail({ domain, slug }) {
  const [blog, setBlog] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchBlog();
  }, [domain, slug]);

  const fetchBlog = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch(`${API_BASE}/blog/${domain}/${slug}`);
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || 'Blog not found');
      }

      setBlog(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div>Loading article...</div>;
  if (error) return <div>Error: {error}</div>;
  if (!blog) return <div>Blog not found</div>;

  return (
    <article className="blog-detail">
      <header>
        <span className="category">{blog.metadata.category.toUpperCase()}</span>
        <h1>{blog.metadata.title}</h1>
        <div className="meta">
          <span>{blog.metadata.date}</span>
          <span>{blog.metadata.readTime}</span>
        </div>
        <p className="description">{blog.metadata.description}</p>
      </header>

      <div className="content">
        <ReactMarkdown>{blog.content}</ReactMarkdown>
      </div>

      <footer>
        <div className="tags">
          {blog.metadata.tags?.map(tag => (
            <span key={tag} className="tag">{tag}</span>
          ))}
        </div>
      </footer>
    </article>
  );
}

export default BlogDetail;
```

---

### 4. Statistics Dashboard

```jsx
import React, { useState, useEffect } from 'react';

const API_BASE = 'http://localhost:8000';

function StatsDashboard() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const response = await fetch(`${API_BASE}/stats`);
      const data = await response.json();
      setStats(data);
    } catch (err) {
      console.error('Failed to fetch stats:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div>Loading stats...</div>;
  if (!stats) return null;

  return (
    <div className="stats-dashboard">
      <h2>Blog Statistics</h2>
      
      <div className="stat-card">
        <h3>{stats.total_articles}</h3>
        <p>Total Articles</p>
      </div>

      <div className="domain-stats">
        <h3>Articles by Domain</h3>
        {Object.entries(stats.by_domain).map(([domain, count]) => (
          <div key={domain} className="domain-stat">
            <span>{domain.toUpperCase()}</span>
            <span>{count}</span>
          </div>
        ))}
      </div>

      {stats.latest_article && (
        <div className="latest">
          <h3>Latest Article</h3>
          <p>{stats.latest_article.title}</p>
          <small>{stats.latest_article.date}</small>
        </div>
      )}
    </div>
  );
}

export default StatsDashboard;
```

---

### 5. Custom Hook for API Calls

```jsx
import { useState, useEffect } from 'react';

const API_BASE = 'http://localhost:8000';

// Custom hook for fetching blogs
export function useBlogs(domain = null, limit = null, sort = 'newest') {
  const [blogs, setBlogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchBlogs = async () => {
      setLoading(true);
      setError(null);

      try {
        const params = new URLSearchParams();
        if (domain) params.append('domain', domain);
        if (limit) params.append('limit', limit);
        params.append('sort', sort);

        const response = await fetch(`${API_BASE}/blogs?${params}`);
        const data = await response.json();

        if (!response.ok) throw new Error('Failed to fetch');
        setBlogs(data.blogs);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    fetchBlogs();
  }, [domain, limit, sort]);

  return { blogs, loading, error };
}

// Custom hook for fetching single blog
export function useBlog(domain, slug) {
  const [blog, setBlog] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchBlog = async () => {
      setLoading(true);
      setError(null);

      try {
        const response = await fetch(`${API_BASE}/blog/${domain}/${slug}`);
        const data = await response.json();

        if (!response.ok) throw new Error(data.error);
        setBlog(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    if (domain && slug) fetchBlog();
  }, [domain, slug]);

  return { blog, loading, error };
}

// Usage in component:
function MyComponent() {
  const { blogs, loading, error } = useBlogs('ml', 10, 'newest');
  
  if (loading) return <div>Loading...</div>;
  if (error) return <div>Error: {error}</div>;
  
  return (
    <div>
      {blogs.map(blog => (
        <div key={blog.id}>{blog.title}</div>
      ))}
    </div>
  );
}
```

---

### 6. API Service Module

```javascript
// services/api.js

const API_BASE = 'http://localhost:8000';

class BlogAPI {
  async generateBlog(topic, domain, subtopics = null, dryRun = false) {
    const response = await fetch(`${API_BASE}/generate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ topic, domain, subtopics, dry_run: dryRun })
    });

    const data = await response.json();
    
    if (!response.ok) {
      throw new Error(data.error || 'Generation failed');
    }

    return data;
  }

  async getAllBlogs(domain = null, limit = null, sort = 'newest') {
    const params = new URLSearchParams();
    if (domain) params.append('domain', domain);
    if (limit) params.append('limit', limit);
    params.append('sort', sort);

    const response = await fetch(`${API_BASE}/blogs?${params}`);
    const data = await response.json();

    if (!response.ok) {
      throw new Error('Failed to fetch blogs');
    }

    return data;
  }

  async getBlog(domain, slug) {
    const response = await fetch(`${API_BASE}/blog/${domain}/${slug}`);
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || 'Blog not found');
    }

    return data;
  }

  async getStats() {
    const response = await fetch(`${API_BASE}/stats`);
    return response.json();
  }

  async getDomains() {
    const response = await fetch(`${API_BASE}/domains`);
    return response.json();
  }
}

export default new BlogAPI();

// Usage:
import BlogAPI from './services/api';

async function example() {
  // Generate blog
  const result = await BlogAPI.generateBlog('Neural Networks', 'ml');
  console.log(result.article);

  // Get blogs
  const blogs = await BlogAPI.getAllBlogs('ml', 10);
  console.log(blogs.blogs);

  // Get single blog
  const blog = await BlogAPI.getBlog('ml', 'neural-networks');
  console.log(blog.content);
}
```

---

## Installation

```bash
npm install react-markdown
# or
yarn add react-markdown
```

## Environment Variables

Create `.env.local`:

```env
REACT_APP_API_BASE=http://localhost:8000
```

Then use:

```javascript
const API_BASE = process.env.REACT_APP_API_BASE || 'http://localhost:8000';
```

---

## Complete App Example

```jsx
// App.js
import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import BlogGenerator from './components/BlogGenerator';
import BlogList from './components/BlogList';
import BlogDetail from './components/BlogDetail';
import StatsDashboard from './components/StatsDashboard';

function App() {
  return (
    <BrowserRouter>
      <div className="app">
        <nav>
          <a href="/">Home</a>
          <a href="/generate">Generate</a>
          <a href="/stats">Stats</a>
        </nav>

        <Routes>
          <Route path="/" element={<BlogList />} />
          <Route path="/generate" element={<BlogGenerator />} />
          <Route path="/stats" element={<StatsDashboard />} />
          <Route path="/blog/:domain/:slug" element={
            <BlogDetail />
          } />
        </Routes>
      </div>
    </BrowserRouter>
  );
}

export default App;
```

---

**Now you have complete React integration examples! 🎉**
