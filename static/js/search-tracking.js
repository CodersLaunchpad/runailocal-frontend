/**
 * Search Tracking Module
 * Handles search query tracking and search behavior analytics
 */

const SearchTracker = {
  searchHistory: [],
  currentQuery: null,

  // Initialize search tracking
  init() {
    this.setupSearchTracking();
    this.trackSearchResults();
    console.log('Search Tracker initialized');
  },

  // Setup search form tracking
  setupSearchTracking() {
    // Track search form submissions
    document.addEventListener('submit', (e) => {
      if (this.isSearchForm(e.target)) {
        this.handleSearchSubmit(e);
      }
    });

    // Track search input interactions
    const searchInputs = document.querySelectorAll('input[type="search"], input[name*="search"], input[name*="query"], #searchInput');
    searchInputs.forEach(input => {
      this.setupSearchInputTracking(input);
    });

    // Track search button clicks
    const searchButtons = document.querySelectorAll('button[type="submit"], .search-btn, #searchButton');
    searchButtons.forEach(btn => {
      if (this.isSearchButton(btn)) {
        btn.addEventListener('click', (e) => {
          this.handleSearchButtonClick(e);
        });
      }
    });

    // Track filter/category changes in search
    const filterElements = document.querySelectorAll('.category-filter, .search-filter, select[name*="category"]');
    filterElements.forEach(filter => {
      filter.addEventListener('change', (e) => {
        this.trackSearchFilter(e);
      });
    });
  },

  // Setup individual search input tracking
  setupSearchInputTracking(input) {
    let searchTimer;
    
    // Track search input focus
    input.addEventListener('focus', () => {
      this.trackSearchInteraction('search_focus', {
        input_type: input.type,
        placeholder: input.placeholder
      });
    });

    // Track search suggestions/autocomplete interactions
    input.addEventListener('input', (e) => {
      clearTimeout(searchTimer);
      
      const query = e.target.value.trim();
      if (query.length >= 2) {
        // Debounce search tracking for performance
        searchTimer = setTimeout(() => {
          this.trackSearchInteraction('search_input', {
            query: query,
            query_length: query.length,
            partial_search: true
          });
        }, 300);
      }
    });

    // Track search clearing
    input.addEventListener('keydown', (e) => {
      if (e.key === 'Backspace' && e.target.value.length === 1) {
        this.trackSearchInteraction('search_clear', {
          method: 'backspace'
        });
      }
    });
  },

  // Check if form is a search form
  isSearchForm(form) {
    // Check form attributes
    if (form.role === 'search' || form.classList.contains('search-form') || form.id === 'searchForm') {
      return true;
    }

    // Check if form contains search inputs
    const searchInputs = form.querySelectorAll('input[type="search"], input[name*="search"], input[name*="query"]');
    return searchInputs.length > 0;
  },

  // Check if button is a search button
  isSearchButton(button) {
    const form = button.closest('form');
    if (!form) return false;

    return this.isSearchForm(form) || 
           button.classList.contains('search-btn') || 
           button.id === 'searchButton' ||
           button.textContent.toLowerCase().includes('search');
  },

  // Handle search form submission
  handleSearchSubmit(e) {
    const form = e.target;
    const formData = new FormData(form);
    
    // Extract search query from various possible field names
    const query = this.extractSearchQuery(formData);
    
    if (query && query.trim()) {
      this.trackSearch(query.trim(), form);
    }
  },

  // Handle search button clicks
  handleSearchButtonClick(e) {
    const button = e.target;
    const form = button.closest('form');
    
    if (form) {
      const formData = new FormData(form);
      const query = this.extractSearchQuery(formData);
      
      if (query && query.trim()) {
        this.trackSearchInteraction('search_button_click', {
          query: query.trim(),
          button_type: button.type || 'button'
        });
      }
    }
  },

  // Extract search query from form data
  extractSearchQuery(formData) {
    // Common search field names
    const searchFields = ['query', 'q', 'search', 'term', 'keyword', 's'];
    
    for (let field of searchFields) {
      const value = formData.get(field);
      if (value) return value;
    }
    
    // Fallback: check all form fields for likely search content
    for (let [key, value] of formData.entries()) {
      if (key.toLowerCase().includes('search') || key.toLowerCase().includes('query')) {
        return value;
      }
    }
    
    return null;
  },

  // Track search query
  trackSearch(query, form = null) {
    this.currentQuery = query;
    
    // Get search context
    const searchContext = this.getSearchContext(form);
    
    const searchData = {
      query: query,
      query_length: query.length,
      query_words: query.split(/\s+/).length,
      search_context: searchContext,
      timestamp: new Date().toISOString(),
      page_url: window.location.href,
      referrer: document.referrer || null
    };

    // Add to search history
    this.addToSearchHistory(searchData);

    // Send tracking data
    if (window.BehaviorTracker) {
      window.BehaviorTracker.trackSearch(query, 0, searchData);
    } else {
      this.sendDirectTrackingData('search', searchData);
    }

    // Setup search results tracking after a delay
    setTimeout(() => {
      this.trackSearchResults();
    }, 1000);
  },

  // Get search context information
  getSearchContext(form) {
    const context = {
      source: 'unknown',
      category: null,
      filters: {}
    };

    if (!form) return context;

    // Determine search source
    if (form.classList.contains('header-search')) {
      context.source = 'header';
    } else if (form.classList.contains('sidebar-search')) {
      context.source = 'sidebar';
    } else if (form.closest('.hero, .banner')) {
      context.source = 'hero';
    } else {
      context.source = 'page';
    }

    // Get category/filter information
    const categorySelect = form.querySelector('select[name*="category"], .category-filter');
    if (categorySelect) {
      context.category = categorySelect.value || categorySelect.textContent.trim();
    }

    // Get other filters
    const filterInputs = form.querySelectorAll('input[type="checkbox"]:checked, input[type="radio"]:checked, select');
    filterInputs.forEach(input => {
      if (input.name && input.value) {
        context.filters[input.name] = input.value;
      }
    });

    return context;
  },

  // Track search filter changes
  trackSearchFilter(e) {
    const filter = e.target;
    
    this.trackSearchInteraction('search_filter', {
      filter_name: filter.name || 'unknown',
      filter_value: filter.value,
      filter_type: filter.type || filter.tagName.toLowerCase(),
      current_query: this.currentQuery
    });
  },

  // Track search results and interactions
  trackSearchResults() {
    // Wait for results to load
    setTimeout(() => {
      this.analyzeSearchResults();
      this.setupSearchResultInteractionTracking();
    }, 500);
  },

  // Analyze and track search results
  analyzeSearchResults() {
    if (!this.currentQuery) return;

    const resultsContainer = this.findSearchResultsContainer();
    if (!resultsContainer) return;

    const results = this.extractSearchResults(resultsContainer);
    
    const resultsData = {
      query: this.currentQuery,
      results_count: results.length,
      results_type: this.getResultsType(resultsContainer),
      no_results: results.length === 0,
      first_result_title: results.length > 0 ? results[0].title : null,
      timestamp: new Date().toISOString()
    };

    this.trackSearchInteraction('search_results', resultsData);

    // Track result positioning and visibility
    this.trackResultVisibility(results);
  },

  // Find search results container
  findSearchResultsContainer() {
    const selectors = [
      '.search-results',
      '.results-container', 
      '.articles-grid',
      '.search-content',
      '[class*="result"]',
      '.category-articles',
      '.article-list'
    ];

    for (let selector of selectors) {
      const container = document.querySelector(selector);
      if (container && container.children.length > 0) {
        return container;
      }
    }

    return null;
  },

  // Extract search results information
  extractSearchResults(container) {
    const results = [];
    const resultElements = container.querySelectorAll('.article-card, .result-item, article, .post-item');

    resultElements.forEach((element, index) => {
      const titleElement = element.querySelector('h1, h2, h3, h4, .title, .post-title, .dy-post-title');
      const linkElement = element.querySelector('a[href*="/article"], a[href*="/post"]');
      
      if (titleElement || linkElement) {
        results.push({
          position: index + 1,
          title: titleElement ? titleElement.textContent.trim() : 'Unknown',
          url: linkElement ? linkElement.href : null,
          element: element
        });
      }
    });

    return results;
  },

  // Get type of results displayed
  getResultsType(container) {
    if (container.classList.contains('articles-grid')) return 'articles';
    if (container.classList.contains('user-results')) return 'users';
    if (container.classList.contains('category-results')) return 'categories';
    return 'mixed';
  },

  // Track result visibility using Intersection Observer
  trackResultVisibility(results) {
    if (!results.length) return;

    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          const result = results.find(r => r.element === entry.target);
          if (result) {
            this.trackSearchInteraction('result_viewed', {
              query: this.currentQuery,
              result_position: result.position,
              result_title: result.title,
              result_url: result.url
            });
          }
        }
      });
    }, {
      threshold: 0.5,
      rootMargin: '0px 0px -25% 0px'
    });

    results.forEach(result => {
      if (result.element) {
        observer.observe(result.element);
      }
    });
  },

  // Setup search result interaction tracking
  setupSearchResultInteractionTracking() {
    if (!this.currentQuery) return;

    // Track clicks on search results
    document.addEventListener('click', (e) => {
      const link = e.target.closest('a[href*="/article"], a[href*="/post"]');
      if (link) {
        const resultElement = link.closest('.article-card, .result-item, article');
        if (resultElement) {
          const position = this.getResultPosition(resultElement);
          
          this.trackSearchInteraction('result_click', {
            query: this.currentQuery,
            result_position: position,
            result_title: link.textContent.trim(),
            result_url: link.href,
            click_target: e.target.tagName.toLowerCase()
          });
        }
      }
    });

    // Track search result interactions (bookmark, like, etc.)
    document.addEventListener('click', (e) => {
      if (e.target.matches('.bookmark-btn, .like-btn, .share-btn')) {
        const resultElement = e.target.closest('.article-card, .result-item, article');
        if (resultElement) {
          const position = this.getResultPosition(resultElement);
          const actionType = e.target.className.includes('bookmark') ? 'bookmark' :
                            e.target.className.includes('like') ? 'like' : 'share';
          
          this.trackSearchInteraction('result_interaction', {
            query: this.currentQuery,
            result_position: position,
            interaction_type: actionType
          });
        }
      }
    });
  },

  // Get position of result element
  getResultPosition(element) {
    const container = this.findSearchResultsContainer();
    if (!container) return 0;

    const results = container.querySelectorAll('.article-card, .result-item, article');
    return Array.from(results).indexOf(element) + 1;
  },

  // Track search interactions
  trackSearchInteraction(type, data) {
    const interactionData = {
      type: type,
      ...data,
      timestamp: new Date().toISOString(),
      session_id: window.BehaviorTracker ? window.BehaviorTracker.sessionId : null
    };

    if (window.BehaviorTracker) {
      window.BehaviorTracker.sendTrackingData('search_interaction', interactionData);
    } else {
      this.sendDirectTrackingData('search_interaction', interactionData);
    }
  },

  // Add search to history
  addToSearchHistory(searchData) {
    this.searchHistory.push(searchData);
    
    // Keep only last 50 searches
    if (this.searchHistory.length > 50) {
      this.searchHistory.shift();
    }

    // Store in sessionStorage
    try {
      sessionStorage.setItem('searchHistory', JSON.stringify(this.searchHistory.slice(-10)));
    } catch (e) {
      console.warn('Could not store search history:', e);
    }
  },

  // Get search suggestions based on history
  getSearchSuggestions(partialQuery) {
    if (!partialQuery || partialQuery.length < 2) return [];

    const suggestions = this.searchHistory
      .filter(search => search.query.toLowerCase().includes(partialQuery.toLowerCase()))
      .map(search => search.query)
      .filter((query, index, arr) => arr.indexOf(query) === index) // Remove duplicates
      .slice(0, 5);

    return suggestions;
  },

  // Track popular search patterns
  getPopularSearchTerms() {
    const termCounts = {};
    
    this.searchHistory.forEach(search => {
      const terms = search.query.toLowerCase().split(/\s+/);
      terms.forEach(term => {
        if (term.length > 2) {
          termCounts[term] = (termCounts[term] || 0) + 1;
        }
      });
    });

    return Object.entries(termCounts)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 10)
      .map(([term, count]) => ({ term, count }));
  },

  // Fallback direct API call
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
      console.error('Direct search tracking failed:', error);
    });
  },

  // Clear current search context
  clearCurrentSearch() {
    this.currentQuery = null;
  }
};

// Initialize when DOM is ready
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => SearchTracker.init());
} else {
  SearchTracker.init();
}

// Global exposure
window.SearchTracker = SearchTracker;