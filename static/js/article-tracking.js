/**
 * Article Tracking Module
 * Handles automatic article view tracking and reading analytics
 */

const ArticleTracker = {
  currentArticleId: null,
  viewTracked: false,

  // Initialize article tracking
  init() {
    this.detectArticle();
    this.setupArticleTracking();
    console.log('Article Tracker initialized');
  },

  // Detect if we're on an article page and get article ID
  detectArticle() {
    // Method 1: Try to get from URL pattern
    const pathMatch = window.location.pathname.match(/\/article\/[^\/]+\/([^\/]+)/);
    if (pathMatch) {
      this.currentArticleId = pathMatch[1];
      return;
    }

    // Method 2: Try to get from data attributes
    const articleElement = document.querySelector('[data-article-id]');
    if (articleElement) {
      this.currentArticleId = articleElement.dataset.articleId;
      return;
    }

    // Method 3: Try to get from button/link attributes (like bookmark buttons)
    const bookmarkBtn = document.querySelector('.bookmark-btn[data-article-id]');
    if (bookmarkBtn) {
      this.currentArticleId = bookmarkBtn.dataset.articleId;
      return;
    }

    // Method 4: Try to get from like buttons
    const likeBtn = document.querySelector('.like-btn[data-article-id]');
    if (likeBtn) {
      this.currentArticleId = likeBtn.dataset.articleId;
      return;
    }

    // Method 5: Try to parse from script tags or meta tags
    const scripts = document.querySelectorAll('script');
    for (let script of scripts) {
      if (script.textContent.includes('articleId') || script.textContent.includes('article_id')) {
        const match = script.textContent.match(/(?:articleId|article_id)['"]?\s*[:=]\s*['"]?(\w+)/);
        if (match) {
          this.currentArticleId = match[1];
          return;
        }
      }
    }

    console.log('Could not detect article ID');
  },

  // Setup article-specific tracking
  setupArticleTracking() {
    if (!this.currentArticleId) return;

    // Track article view immediately
    this.trackArticleView();

    // Setup interaction tracking
    this.setupInteractionTracking();
    
    // Setup scroll-based reading tracking
    this.setupReadingTracking();
  },

  // Track article view
  trackArticleView() {
    if (this.viewTracked || !this.currentArticleId) return;

    const viewData = {
      article_id: this.currentArticleId,
      url: window.location.href,
      title: document.title,
      referrer: document.referrer || null,
      timestamp: new Date().toISOString()
    };

    // Use main behavior tracker if available
    if (window.BehaviorTracker) {
      window.BehaviorTracker.trackArticleView(this.currentArticleId, viewData);
    } else {
      // Fallback direct API call
      this.sendDirectTrackingData('view', viewData);
    }

    this.viewTracked = true;
    console.log('Article view tracked:', this.currentArticleId);
  },

  // Setup interaction tracking for article-specific elements
  setupInteractionTracking() {
    // Track bookmark interactions
    const bookmarkBtns = document.querySelectorAll('.bookmark-btn');
    bookmarkBtns.forEach(btn => {
      btn.addEventListener('click', (e) => {
        this.trackInteraction('bookmark', {
          article_id: btn.dataset.articleId || this.currentArticleId,
          action: btn.classList.contains('active') ? 'remove' : 'add'
        });
      });
    });

    // Track like interactions
    const likeBtns = document.querySelectorAll('.like-btn');
    likeBtns.forEach(btn => {
      btn.addEventListener('click', (e) => {
        this.trackInteraction('like', {
          article_id: btn.dataset.articleId || this.currentArticleId,
          action: btn.classList.contains('active') ? 'unlike' : 'like'
        });
      });
    });

    // Track share interactions
    const shareBtns = document.querySelectorAll('[data-article-slug], .share-btn');
    shareBtns.forEach(btn => {
      btn.addEventListener('click', (e) => {
        this.trackInteraction('share', {
          article_id: this.currentArticleId,
          share_type: 'button_click'
        });
      });
    });

    // Track comment interactions
    const commentForms = document.querySelectorAll('.comment-form, form[action*="comment"]');
    commentForms.forEach(form => {
      form.addEventListener('submit', (e) => {
        this.trackInteraction('comment', {
          article_id: this.currentArticleId,
          action: 'submit'
        });
      });
    });

    // Track follow author interactions
    const followBtns = document.querySelectorAll('.follow-btn');
    followBtns.forEach(btn => {
      btn.addEventListener('click', (e) => {
        this.trackInteraction('follow_author', {
          article_id: this.currentArticleId,
          author_id: btn.dataset.authorId,
          action: btn.classList.contains('followed') ? 'unfollow' : 'follow'
        });
      });
    });
  },

  // Setup reading-specific tracking
  setupReadingTracking() {
    // Track time spent on different sections
    this.trackReadingSections();
    
    // Track reading speed estimation
    this.setupReadingSpeedTracking();

    // Track engagement signals
    this.setupEngagementTracking();
  },

  // Track reading sections (paragraphs, headers, etc.)
  trackReadingSections() {
    const articleContent = document.querySelector('#article-content, .article-body, .post-content');
    if (!articleContent) return;

    // Create intersection observer for content sections
    const sectionObserver = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          const sectionData = {
            article_id: this.currentArticleId,
            section_type: entry.target.tagName.toLowerCase(),
            section_text: entry.target.textContent.substring(0, 100), // First 100 chars
            section_position: this.getSectionPosition(entry.target),
            timestamp: new Date().toISOString()
          };
          
          this.trackInteraction('section_view', sectionData);
        }
      });
    }, {
      threshold: 0.5,
      rootMargin: '0px 0px -50% 0px'
    });

    // Observe paragraphs and headers
    const sections = articleContent.querySelectorAll('p, h1, h2, h3, h4, h5, h6, blockquote, pre, ul, ol');
    sections.forEach(section => {
      sectionObserver.observe(section);
    });
  },

  // Get section position within article
  getSectionPosition(element) {
    const articleContent = document.querySelector('#article-content, .article-body, .post-content');
    if (!articleContent) return 0;

    const allSections = articleContent.querySelectorAll('p, h1, h2, h3, h4, h5, h6, blockquote, pre, ul, ol');
    return Array.from(allSections).indexOf(element) + 1;
  },

  // Setup reading speed tracking
  setupReadingSpeedTracking() {
    const articleContent = document.querySelector('#article-content, .article-body, .post-content');
    if (!articleContent) return;

    // Estimate word count
    const wordCount = this.estimateWordCount(articleContent.textContent);
    
    // Track reading milestones (25%, 50%, 75%, 100%)
    let readingStartTime = Date.now();
    let milestones = [25, 50, 75, 100];
    let trackedMilestones = new Set();

    const scrollHandler = () => {
      const scrollPercentage = this.getScrollPercentage();
      
      milestones.forEach(milestone => {
        if (scrollPercentage >= milestone && !trackedMilestones.has(milestone)) {
          trackedMilestones.add(milestone);
          
          const timeSpent = Date.now() - readingStartTime;
          const wordsRead = Math.round((wordCount * milestone) / 100);
          const readingSpeed = Math.round((wordsRead / (timeSpent / 1000)) * 60); // WPM

          this.trackInteraction('reading_milestone', {
            article_id: this.currentArticleId,
            percentage: milestone,
            time_spent: timeSpent,
            words_read: wordsRead,
            reading_speed_wpm: readingSpeed,
            timestamp: new Date().toISOString()
          });
        }
      });
    };

    // Throttle scroll handler
    const throttledScrollHandler = this.throttle(scrollHandler, 500);
    window.addEventListener('scroll', throttledScrollHandler, { passive: true });
  },

  // Setup engagement tracking (text selection, copying, etc.)
  setupEngagementTracking() {
    const articleContent = document.querySelector('#article-content, .article-body, .post-content');
    if (!articleContent) return;

    // Track text selection
    document.addEventListener('selectionchange', () => {
      const selection = window.getSelection();
      if (selection.rangeCount > 0 && selection.toString().trim().length > 5) {
        const selectedText = selection.toString().trim();
        if (articleContent.contains(selection.anchorNode)) {
          this.trackInteraction('text_selection', {
            article_id: this.currentArticleId,
            selected_text: selectedText.substring(0, 200), // Limit to 200 chars
            selection_length: selectedText.length,
            timestamp: new Date().toISOString()
          });
        }
      }
    });

    // Track copy events
    document.addEventListener('copy', (e) => {
      const selectedText = window.getSelection().toString();
      if (selectedText && articleContent.contains(window.getSelection().anchorNode)) {
        this.trackInteraction('text_copy', {
          article_id: this.currentArticleId,
          copied_text: selectedText.substring(0, 200),
          copied_length: selectedText.length,
          timestamp: new Date().toISOString()
        });
      }
    });

    // Track right-click context menu
    articleContent.addEventListener('contextmenu', (e) => {
      this.trackInteraction('context_menu', {
        article_id: this.currentArticleId,
        element_type: e.target.tagName.toLowerCase(),
        timestamp: new Date().toISOString()
      });
    });
  },

  // Track specific interactions
  trackInteraction(type, data) {
    const interactionData = {
      type: type,
      article_id: this.currentArticleId,
      ...data,
      timestamp: new Date().toISOString()
    };

    // Use main behavior tracker if available
    if (window.BehaviorTracker) {
      window.BehaviorTracker.sendTrackingData('interaction', interactionData);
    } else {
      // Fallback direct API call
      this.sendDirectTrackingData('interaction', interactionData);
    }
  },

  // Estimate word count from text
  estimateWordCount(text) {
    return text.trim().split(/\s+/).length;
  },

  // Get current scroll percentage
  getScrollPercentage() {
    const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
    const documentHeight = Math.max(
      document.body.scrollHeight,
      document.body.offsetHeight,
      document.documentElement.clientHeight,
      document.documentElement.scrollHeight,
      document.documentElement.offsetHeight
    );
    const windowHeight = window.innerHeight;
    const scrollPercentage = Math.round((scrollTop / (documentHeight - windowHeight)) * 100);
    return Math.max(0, Math.min(100, scrollPercentage));
  },

  // Throttle utility
  throttle(func, limit) {
    let inThrottle;
    return function() {
      const args = arguments;
      const context = this;
      if (!inThrottle) {
        func.apply(context, args);
        inThrottle = true;
        setTimeout(() => inThrottle = false, limit);
      }
    }
  },

  // Fallback direct API call when main tracker is not available
  sendDirectTrackingData(type, data) {
    fetch('/api/behavior/track', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        action_type: type,
        data: data
      })
    }).catch(error => {
      console.error('Direct tracking failed:', error);
    });
  },

  // Get current article metadata
  getArticleMetadata() {
    return {
      id: this.currentArticleId,
      title: document.title,
      url: window.location.href,
      category: document.querySelector('.dy-category')?.textContent || null,
      author: document.querySelector('.dy-author-name')?.textContent || null,
      readTime: document.querySelector('.dy-read-time-count')?.textContent || null,
      wordCount: this.estimateWordCount(
        document.querySelector('#article-content, .article-body')?.textContent || ''
      )
    };
  }
};

// Auto-initialize when DOM is loaded
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => ArticleTracker.init());
} else {
  ArticleTracker.init();
}

// Global exposure
window.ArticleTracker = ArticleTracker;