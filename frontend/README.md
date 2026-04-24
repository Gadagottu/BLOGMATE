# BlogBoard Frontend

A beautiful, modern frontend for the BlogBoard AI blog generation platform.

## Features

✨ **Modern Design**
- Clean, minimalist interface
- Smooth animations and transitions
- Dark/Light theme toggle
- Fully responsive

🎨 **Beautiful Blog Display**
- Grid layout with cards
- Category filtering
- Sort by date
- Modal for full article view
- Markdown rendering

🚀 **Blog Generation**
- Interactive form
- Real-time feedback
- Loading states
- Success/Error notifications

📊 **Statistics Dashboard**
- Total articles count
- Articles by domain
- Animated counters

## Quick Start

### 1. Start the FastAPI Backend

```bash
# From project root
start_api.bat  # Windows
# or
./start_api.sh  # Linux/Mac
```

The API should be running at http://localhost:8000

### 2. Serve the Frontend

**Option 1: Python HTTP Server (Recommended)**
```bash
# From project root
python -m http.server 8080 --directory frontend
```

**Option 2: Node.js HTTP Server**
```bash
npm install -g http-server
http-server frontend -p 8080
```

**Option 3: VS Code Live Server**
- Install "Live Server" extension
- Right-click `frontend/index.html`
- Select "Open with Live Server"

### 3. Open in Browser

Navigate to: http://localhost:8080

## Project Structure

```
frontend/
├── index.html          # Main HTML file
├── styles.css          # All styles
├── app.js              # JavaScript logic
└── README.md           # This file
```

## Configuration

The API base URL is configured in `app.js`:

```javascript
const API_BASE = 'http://localhost:8000';
```

If your API is running on a different port, update this value.

## Features Walkthrough

### Home Section
- Hero with animated stats
- Quick navigation buttons
- Platform overview

### Categories Section
- 7 domain categories
- Click to filter blogs
- Shows article count per category

### Blogs Section
- Grid of blog cards
- Filter by domain
- Sort by date (newest/oldest)
- Click card to view full article

### Generate Section
- Form to create new articles
- Domain selection
- Topic input
- Optional subtopics
- Dry-run mode for testing
- Real-time generation feedback

### Stats Section
- Total articles
- Breakdown by domain
- Animated counters

### Blog Modal
- Full article view
- Markdown rendering
- Syntax highlighting
- Smooth animations

## Theme Toggle

Click the sun/moon icon in the navbar to switch between light and dark themes. Your preference is saved in localStorage.

## API Integration

The frontend connects to these API endpoints:

- `GET /stats` - Platform statistics
- `GET /domains` - Available domains
- `GET /blogs` - All blogs (with filters)
- `GET /blog/{domain}/{slug}` - Single blog
- `POST /generate` - Generate new blog

## Customization

### Colors

Edit CSS variables in `styles.css`:

```css
:root {
    --accent-primary: #667eea;
    --accent-secondary: #764ba2;
    /* ... more colors */
}
```

### Domain Colors

```css
--color-ml: #7c6af7;
--color-dl: #4fc8b8;
--color-nlp: #e879a0;
/* ... etc */
```

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers

## Dependencies

- **marked.js** - Markdown parsing (loaded from CDN)
- **Google Fonts** - Inter & Playfair Display

## Troubleshooting

### API Connection Issues

**Error: Failed to fetch**
- Make sure FastAPI backend is running
- Check API_BASE URL in app.js
- Check browser console for CORS errors

**Solution:**
```bash
# Start the API
start_api.bat

# Verify it's running
curl http://localhost:8000/health
```

### No Blogs Showing

**Issue:** Empty state or "No articles found"

**Solution:** Generate a test blog first
```bash
python blogboard/run.py --domain ml --topic "Test Article"
```

### Styling Issues

**Issue:** Styles not loading

**Solution:** 
- Clear browser cache
- Check browser console for errors
- Verify styles.css is in same directory as index.html

## Performance

- Lazy loading for images
- Debounced filter changes
- Optimized animations
- Minimal dependencies

## Accessibility

- Semantic HTML
- ARIA labels
- Keyboard navigation
- Focus indicators
- Color contrast (WCAG AA)

## Mobile Responsive

- Breakpoint at 768px
- Touch-friendly buttons
- Optimized layouts
- Smooth scrolling

## Future Enhancements

- [ ] Search functionality
- [ ] Pagination
- [ ] Bookmarks/Favorites
- [ ] Share buttons
- [ ] Reading progress bar
- [ ] Comments section
- [ ] Related articles

## License

Same as main BlogBoard project (MIT)

---

**Enjoy your beautiful new frontend! 🎉**
