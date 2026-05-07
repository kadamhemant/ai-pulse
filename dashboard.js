// AI Pulse Dashboard
// Multi-source AI learning feed: Hacker News + NewsAPI + arXiv + Medium

let allNews = [];
let activeSection = 'all';
let activeSource = 'all';

async function fetchLiveData() {
  const cacheBust = `?t=${Date.now()}`;
  try {
    const res = await fetch(`data/news.json${cacheBust}`, { cache: 'no-store' });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    allNews = await res.json();
    console.log(`✅ Loaded ${allNews.length} AI updates`);
    return true;
  } catch (err) {
    console.error('❌ Failed to load:', err);
    return false;
  }
}

const SECTION_LABELS = {
  'claude': 'Claude',
  'coding': 'AI Coding',
  'agents': 'AI Agents',
  'breakthroughs': 'Breakthrough'
};

const SECTION_EMOJIS = {
  'claude': '🤖',
  'coding': '💻',
  'agents': '🚀',
  'breakthroughs': '🧠'
};

const SOURCE_LABELS = {
  'hackernews': 'HN',
  'newsapi': 'News',
  'arxiv': 'arXiv',
  'medium': 'Medium'
};

function formatDate(timestamp) {
  if (!timestamp) return '';
  const date = new Date(timestamp);
  const now = new Date();
  const diffMs = now - date;
  const diffMins = Math.floor(diffMs / 60000);
  const diffHours = Math.floor(diffMs / 3600000);
  const diffDays = Math.floor(diffMs / 86400000);

  if (diffMins < 1) return 'just now';
  if (diffMins < 60) return `${diffMins}m ago`;
  if (diffHours < 24) return `${diffHours}h ago`;
  if (diffDays < 7) return `${diffDays}d ago`;
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
}

function escapeHtml(str) {
  if (str === null || str === undefined) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

function getFiltered() {
  let filtered = allNews;
  if (activeSection !== 'all') {
    filtered = filtered.filter(n => n.section === activeSection);
  }
  if (activeSource !== 'all') {
    filtered = filtered.filter(n => n.source_type === activeSource);
  }
  return filtered;
}

function renderNews() {
  const container = document.getElementById('newsGrid');
  const emptyState = document.getElementById('emptyState');
  const filtered = getFiltered();

  if (filtered.length === 0) {
    container.innerHTML = '';
    emptyState.classList.remove('hidden');
    return;
  }

  emptyState.classList.add('hidden');
  container.innerHTML = '';

  filtered.forEach((item, idx) => {
    const card = document.createElement('article');
    card.className = 'news-card';
    card.style.animation = `fadeInUp 0.4s ease ${idx * 0.03}s backwards`;

    const articleUrl = item.url || '#';
    const imageHtml = item.image
      ? `<div class="news-image"><img src="${escapeHtml(item.image)}" alt="" loading="lazy" onerror="this.parentElement.innerHTML='<div class=\\'news-image-placeholder\\'>${SECTION_EMOJIS[item.section] || '🤖'}</div>'"></div>`
      : `<div class="news-image"><div class="news-image-placeholder">${SECTION_EMOJIS[item.section] || '🤖'}</div></div>`;

    card.innerHTML = `
      ${imageHtml}
      <div class="news-body">
        <div class="news-meta">
          <span class="news-tag ${escapeHtml(item.section || '')}">${escapeHtml(SECTION_LABELS[item.section] || 'AI')}</span>
          <span class="source-badge ${escapeHtml(item.source_type || '')}">${escapeHtml(SOURCE_LABELS[item.source_type] || 'Source')}</span>
          <span class="news-source">${escapeHtml(item.source || '')}</span>
        </div>
        <h3 class="news-title">
          <a href="${escapeHtml(articleUrl)}" target="_blank" rel="noopener noreferrer">
            ${escapeHtml(item.title || 'Untitled')}
          </a>
        </h3>
        <p class="news-excerpt">${escapeHtml(item.excerpt || '')}</p>
        <div class="news-footer">
          <span class="news-date">${escapeHtml(formatDate(item.timestamp))}</span>
          <a href="${escapeHtml(articleUrl)}" target="_blank" rel="noopener noreferrer" class="news-read-more">
            Read more →
          </a>
        </div>
      </div>
    `;

    container.appendChild(card);
  });

  console.log(`📰 Rendered ${filtered.length} stories (section: ${activeSection}, source: ${activeSource})`);
}

function renderHighlight() {
  if (allNews.length === 0) return;

  // Pick highlight: prefer HN top stories, fall back to most recent
  const candidates = allNews.filter(n => n.source_type === 'hackernews' && n.score) ||
                     allNews;

  let highlight;
  if (candidates.length > 0 && candidates[0].score) {
    highlight = candidates.reduce((a, b) => (a.score || 0) > (b.score || 0) ? a : b);
  } else {
    highlight = allNews[0];
  }

  if (!highlight) return;

  const elem = document.getElementById('highlightContent');
  elem.href = highlight.url || '#';
  elem.querySelector('.highlight-title').textContent = highlight.title || '';
  const meta = [];
  if (highlight.source) meta.push(highlight.source);
  if (highlight.source_type) meta.push(SOURCE_LABELS[highlight.source_type]);
  if (highlight.timestamp) meta.push(formatDate(highlight.timestamp));
  elem.querySelector('.highlight-meta').textContent = meta.join(' · ');
}

function updateStats() {
  document.getElementById('totalArticles').textContent = allNews.length;
  const sources = new Set(allNews.map(n => n.source).filter(Boolean));
  document.getElementById('totalSources').textContent = sources.size;
}

function updateLastUpdateTime() {
  const now = new Date();
  document.getElementById('lastUpdate').textContent =
    `Updated ${now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })}`;
}

async function refreshData() {
  const btn = document.querySelector('.refresh-btn');
  btn.classList.add('loading');

  const success = await fetchLiveData();
  if (success) {
    renderNews();
    renderHighlight();
    updateStats();
    updateLastUpdateTime();
  }

  setTimeout(() => btn.classList.remove('loading'), 500);
}

// Section chip handlers
document.querySelectorAll('.chip').forEach(chip => {
  chip.addEventListener('click', () => {
    document.querySelectorAll('.chip').forEach(c => c.classList.remove('active'));
    chip.classList.add('active');
    activeSection = chip.dataset.section;
    renderNews();
  });
});

// Source chip handlers
document.querySelectorAll('.source-chip').forEach(chip => {
  chip.addEventListener('click', () => {
    document.querySelectorAll('.source-chip').forEach(c => c.classList.remove('active'));
    chip.classList.add('active');
    activeSource = chip.dataset.source;
    renderNews();
  });
});

// Initialize
document.addEventListener('DOMContentLoaded', async () => {
  console.log('🤖 AI Pulse initializing...');

  await fetchLiveData();
  renderHighlight();
  renderNews();
  updateStats();
  updateLastUpdateTime();

  // Auto-refresh every 5 minutes
  setInterval(async () => {
    console.log('🔄 Auto-refresh');
    await fetchLiveData();
    renderHighlight();
    renderNews();
    updateStats();
    updateLastUpdateTime();
  }, 300000);
});

// Card animation styles
const style = document.createElement('style');
style.textContent = `
  @keyframes fadeInUp {
    from { opacity: 0; transform: translateY(12px); }
    to { opacity: 1; transform: translateY(0); }
  }
`;
document.head.appendChild(style);
