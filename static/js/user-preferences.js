/**
 * User Preferences Management
 * Handles user preference collection, storage, and synchronization
 */

const UserPreferences = {
  preferences: null,
  isAuthenticated: false,
  defaultPreferences: {
    preferredCategories: [],
    preferredTags: [],
    dislikedCategories: [],
    dislikedTags: [],
    readingFrequency: 'weekly',
    contentLengthPreference: 'medium',
    preferredAuthors: [],
    subscriptionTier: 'free',
    emailNotifications: true,
    pushNotifications: false,
    recommendationEmails: true,
    preferredReadingTimes: [9, 12, 18], // 9am, 12pm, 6pm
    timezone: Intl.DateTimeFormat().resolvedOptions().timeZone,
    showTrending: true,
    showSimilarArticles: true,
    crossCategoryRecommendations: true,
    trackReadingBehavior: true,
    shareReadingStats: false
  },

  // Initialize preferences system
  init() {
    this.detectAuthenticationStatus();
    this.loadPreferences();
    this.setupPreferenceTracking();
    console.log('User Preferences initialized');
  },

  // Detect if user is authenticated
  detectAuthenticationStatus() {
    // Check for authentication indicators
    const authIndicators = [
      document.querySelector('.profile-dropdown'),
      document.querySelector('[data-user-authenticated="true"]'),
      document.querySelector('.user-menu'),
      document.cookie.includes('session'),
      sessionStorage.getItem('user_id'),
      localStorage.getItem('auth_token')
    ];

    this.isAuthenticated = authIndicators.some(indicator => indicator !== null);
    console.log('User authentication status:', this.isAuthenticated);
  },

  // Load preferences from various sources
  async loadPreferences() {
    if (this.isAuthenticated) {
      try {
        await this.loadServerPreferences();
      } catch (error) {
        console.warn('Failed to load server preferences:', error);
        this.loadLocalPreferences();
      }
    } else {
      this.loadLocalPreferences();
    }

    this.trackPreferencesLoaded();
  },

  // Load preferences from server
  async loadServerPreferences() {
    const response = await fetch('/api/behavior/preferences', {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json'
      },
      credentials: 'include'
    });

    if (response.ok) {
      const serverPrefs = await response.json();
      this.preferences = { ...this.defaultPreferences, ...serverPrefs };
      this.saveLocalPreferences(); // Cache locally
    } else {
      throw new Error('Failed to load server preferences');
    }
  },

  // Load preferences from local storage
  loadLocalPreferences() {
    try {
      const localPrefs = localStorage.getItem('userPreferences');
      if (localPrefs) {
        this.preferences = { ...this.defaultPreferences, ...JSON.parse(localPrefs) };
      } else {
        this.preferences = { ...this.defaultPreferences };
      }
    } catch (error) {
      console.warn('Failed to load local preferences:', error);
      this.preferences = { ...this.defaultPreferences };
    }
  },

  // Save preferences locally
  saveLocalPreferences() {
    try {
      localStorage.setItem('userPreferences', JSON.stringify(this.preferences));
    } catch (error) {
      console.warn('Failed to save local preferences:', error);
    }
  },

  // Save preferences to server
  async saveServerPreferences() {
    if (!this.isAuthenticated) return false;

    try {
      const response = await fetch('/api/behavior/preferences', {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json'
        },
        credentials: 'include',
        body: JSON.stringify(this.preferences)
      });

      return response.ok;
    } catch (error) {
      console.error('Failed to save server preferences:', error);
      return false;
    }
  },

  // Update preferences
  async updatePreferences(updates) {
    const oldPreferences = { ...this.preferences };
    this.preferences = { ...this.preferences, ...updates };

    // Save locally immediately
    this.saveLocalPreferences();

    // Try to save to server if authenticated
    if (this.isAuthenticated) {
      const saved = await this.saveServerPreferences();
      if (!saved) {
        console.warn('Failed to sync preferences to server');
      }
    }

    // Track preference changes
    this.trackPreferenceChanges(oldPreferences, updates);

    // Trigger preference change event
    this.dispatchPreferenceChangeEvent(updates);
  },

  // Get current preferences
  getPreferences() {
    return this.preferences ? { ...this.preferences } : { ...this.defaultPreferences };
  },

  // Get specific preference
  getPreference(key) {
    return this.preferences ? this.preferences[key] : this.defaultPreferences[key];
  },

  // Setup preference tracking based on user behavior
  setupPreferenceTracking() {
    this.trackCategoryInteractions();
    this.trackAuthorInteractions();
    this.trackContentLengthPreferences();
    this.trackReadingTimePatterns();
    this.trackEngagementPatterns();
  },

  // Track category interactions to infer preferences
  trackCategoryInteractions() {
    document.addEventListener('click', (e) => {
      // Track category link clicks
      const categoryLink = e.target.closest('a[href*="/category/"], .category-wrap a');
      if (categoryLink) {
        const categoryName = categoryLink.textContent.trim();
        this.inferCategoryPreference(categoryName, 'click');
      }

      // Track article clicks by category
      const articleLink = e.target.closest('a[href*="/article/"]');
      if (articleLink) {
        const categoryElement = articleLink.closest('.article-card, article')?.querySelector('.dy-category, .category-wrap');
        if (categoryElement) {
          const categoryName = categoryElement.textContent.trim();
          this.inferCategoryPreference(categoryName, 'article_click');
        }
      }
    });
  },

  // Track author interactions
  trackAuthorInteractions() {
    document.addEventListener('click', (e) => {
      // Track author link clicks
      const authorLink = e.target.closest('a[href*="/user/"], a[href*="/author/"], .author-link');
      if (authorLink) {
        const authorName = authorLink.querySelector('.dy-author-name, .author-name')?.textContent.trim() ||
                          authorLink.textContent.trim();
        this.inferAuthorPreference(authorName, 'click');
      }

      // Track follow button clicks
      const followBtn = e.target.closest('.follow-btn');
      if (followBtn) {
        const authorId = followBtn.dataset.authorId;
        const isFollowing = followBtn.classList.contains('followed');
        this.inferAuthorPreference(authorId, isFollowing ? 'follow' : 'unfollow');
      }
    });
  },

  // Track content length preferences
  trackContentLengthPreferences() {
    // Track reading completion rates for different content lengths
    if (window.ArticleTracker) {
      document.addEventListener('scroll', this.debounce(() => {
        const readingProgress = window.ArticleTracker?.getReadingProgress() || 0;
        const articleMetadata = window.ArticleTracker?.getArticleMetadata();
        
        if (articleMetadata && readingProgress > 75) {
          this.inferContentLengthPreference(articleMetadata.wordCount, readingProgress);
        }
      }, 2000));
    }
  },

  // Track reading time patterns
  trackReadingTimePatterns() {
    // Track when user is most active
    const currentHour = new Date().getHours();
    
    // Track page visits and reading sessions
    if (window.BehaviorTracker?.currentReadingSession) {
      this.inferReadingTimePreference(currentHour);
    }
  },

  // Track engagement patterns
  trackEngagementPatterns() {
    document.addEventListener('click', (e) => {
      // Track bookmark usage
      if (e.target.closest('.bookmark-btn')) {
        this.updatePreferences({ bookmarkUsage: (this.getPreference('bookmarkUsage') || 0) + 1 });
      }

      // Track like usage
      if (e.target.closest('.like-btn')) {
        this.updatePreferences({ likeUsage: (this.getPreference('likeUsage') || 0) + 1 });
      }

      // Track share usage
      if (e.target.closest('.share-btn, [data-article-slug]')) {
        this.updatePreferences({ shareUsage: (this.getPreference('shareUsage') || 0) + 1 });
      }
    });
  },

  // Infer category preferences from behavior
  inferCategoryPreference(categoryName, action) {
    if (!categoryName) return;

    const currentPrefs = this.getPreferences();
    const preferredCategories = [...(currentPrefs.preferredCategories || [])];
    
    // Add to preferred if not already there
    if (!preferredCategories.includes(categoryName)) {
      preferredCategories.push(categoryName);
      
      // Limit to top 10 preferred categories
      if (preferredCategories.length > 10) {
        preferredCategories.shift();
      }
      
      this.updatePreferences({ preferredCategories });
    }

    // Track preference inference
    this.trackPreferenceInference('category', {
      category: categoryName,
      action: action,
      inferred_preference: 'preferred'
    });
  },

  // Infer author preferences from behavior
  inferAuthorPreference(authorName, action) {
    if (!authorName) return;

    const currentPrefs = this.getPreferences();
    const preferredAuthors = [...(currentPrefs.preferredAuthors || [])];
    
    if (action === 'follow' && !preferredAuthors.includes(authorName)) {
      preferredAuthors.push(authorName);
      this.updatePreferences({ preferredAuthors });
    } else if (action === 'unfollow') {
      const index = preferredAuthors.indexOf(authorName);
      if (index > -1) {
        preferredAuthors.splice(index, 1);
        this.updatePreferences({ preferredAuthors });
      }
    }

    this.trackPreferenceInference('author', {
      author: authorName,
      action: action
    });
  },

  // Infer content length preferences
  inferContentLengthPreference(wordCount, completionRate) {
    if (!wordCount || !completionRate) return;

    let lengthCategory;
    if (wordCount < 500) lengthCategory = 'short';
    else if (wordCount < 1500) lengthCategory = 'medium';
    else lengthCategory = 'long';

    // High completion rates suggest preference for that length
    if (completionRate > 80) {
      this.trackPreferenceInference('content_length', {
        word_count: wordCount,
        length_category: lengthCategory,
        completion_rate: completionRate
      });

      // Update preference if consistently completing this length
      const currentPref = this.getPreference('contentLengthPreference');
      if (currentPref !== lengthCategory) {
        this.updatePreferences({ 
          contentLengthPreference: lengthCategory,
          contentLengthConfidence: (this.getPreference('contentLengthConfidence') || 0) + 1
        });
      }
    }
  },

  // Infer reading time preferences
  inferReadingTimePreference(hour) {
    const currentTimes = this.getPreference('preferredReadingTimes') || [];
    
    if (!currentTimes.includes(hour)) {
      const updatedTimes = [...currentTimes, hour].sort((a, b) => a - b);
      
      // Limit to 5 preferred times
      if (updatedTimes.length > 5) {
        updatedTimes.shift();
      }
      
      this.updatePreferences({ preferredReadingTimes: updatedTimes });
    }

    this.trackPreferenceInference('reading_time', {
      hour: hour,
      day_of_week: new Date().getDay()
    });
  },

  // Create preference collection modal
  createPreferenceModal() {
    const modal = document.createElement('div');
    modal.className = 'preference-modal';
    modal.innerHTML = this.getPreferenceModalHTML();
    
    document.body.appendChild(modal);
    
    // Setup modal interactions
    this.setupPreferenceModalInteractions(modal);
    
    return modal;
  },

  // Get preference modal HTML
  getPreferenceModalHTML() {
    const preferences = this.getPreferences();
    
    return `
      <div class="preference-modal-content">
        <span class="preference-close-btn">&times;</span>
        <h2>Customize Your Experience</h2>
        <div class="preference-sections">
          
          <div class="preference-section">
            <h3>Content Preferences</h3>
            <div class="preference-group">
              <label>Preferred Categories:</label>
              <div class="category-chips">
                ${this.getCategoryChipsHTML(preferences.preferredCategories)}
              </div>
            </div>
            
            <div class="preference-group">
              <label>Content Length:</label>
              <select name="contentLengthPreference">
                <option value="short" ${preferences.contentLengthPreference === 'short' ? 'selected' : ''}>Short articles (&lt;5 min read)</option>
                <option value="medium" ${preferences.contentLengthPreference === 'medium' ? 'selected' : ''}>Medium articles (5-15 min read)</option>
                <option value="long" ${preferences.contentLengthPreference === 'long' ? 'selected' : ''}>Long articles (&gt;15 min read)</option>
                <option value="any" ${preferences.contentLengthPreference === 'any' ? 'selected' : ''}>Any length</option>
              </select>
            </div>
            
            <div class="preference-group">
              <label>Reading Frequency:</label>
              <select name="readingFrequency">
                <option value="daily" ${preferences.readingFrequency === 'daily' ? 'selected' : ''}>Daily</option>
                <option value="weekly" ${preferences.readingFrequency === 'weekly' ? 'selected' : ''}>Weekly</option>
                <option value="monthly" ${preferences.readingFrequency === 'monthly' ? 'selected' : ''}>Monthly</option>
                <option value="occasional" ${preferences.readingFrequency === 'occasional' ? 'selected' : ''}>Occasional</option>
              </select>
            </div>
          </div>
          
          <div class="preference-section">
            <h3>Notifications</h3>
            <div class="preference-group">
              <label class="checkbox-label">
                <input type="checkbox" name="emailNotifications" ${preferences.emailNotifications ? 'checked' : ''}>
                <span>Email notifications</span>
              </label>
            </div>
            
            <div class="preference-group">
              <label class="checkbox-label">
                <input type="checkbox" name="recommendationEmails" ${preferences.recommendationEmails ? 'checked' : ''}>
                <span>Article recommendations via email</span>
              </label>
            </div>
            
            <div class="preference-group">
              <label class="checkbox-label">
                <input type="checkbox" name="pushNotifications" ${preferences.pushNotifications ? 'checked' : ''}>
                <span>Browser push notifications</span>
              </label>
            </div>
          </div>
          
          <div class="preference-section">
            <h3>Privacy & Data</h3>
            <div class="preference-group">
              <label class="checkbox-label">
                <input type="checkbox" name="trackReadingBehavior" ${preferences.trackReadingBehavior ? 'checked' : ''}>
                <span>Allow reading behavior tracking for personalization</span>
              </label>
            </div>
            
            <div class="preference-group">
              <label class="checkbox-label">
                <input type="checkbox" name="shareReadingStats" ${preferences.shareReadingStats ? 'checked' : ''}>
                <span>Share reading statistics publicly</span>
              </label>
            </div>
          </div>
          
          <div class="preference-section">
            <h3>Display Options</h3>
            <div class="preference-group">
              <label class="checkbox-label">
                <input type="checkbox" name="showTrending" ${preferences.showTrending ? 'checked' : ''}>
                <span>Show trending articles</span>
              </label>
            </div>
            
            <div class="preference-group">
              <label class="checkbox-label">
                <input type="checkbox" name="showSimilarArticles" ${preferences.showSimilarArticles ? 'checked' : ''}>
                <span>Show similar articles</span>
              </label>
            </div>
            
            <div class="preference-group">
              <label class="checkbox-label">
                <input type="checkbox" name="crossCategoryRecommendations" ${preferences.crossCategoryRecommendations ? 'checked' : ''}>
                <span>Show recommendations from other categories</span>
              </label>
            </div>
          </div>
        </div>
        
        <div class="preference-actions">
          <button class="btn-secondary cancel-preferences">Cancel</button>
          <button class="btn-primary save-preferences">Save Preferences</button>
        </div>
      </div>
      <div class="preference-modal-backdrop"></div>
    `;
  },

  // Get category chips HTML
  getCategoryChipsHTML(selectedCategories) {
    const availableCategories = this.getAvailableCategories();
    
    return availableCategories.map(category => `
      <div class="category-chip ${selectedCategories.includes(category) ? 'selected' : ''}" 
           data-category="${category}">
        ${category}
      </div>
    `).join('');
  },

  // Get available categories from page content
  getAvailableCategories() {
    const categories = new Set();
    
    // Extract from category elements
    document.querySelectorAll('.dy-category, .category-wrap, .category-name').forEach(el => {
      const category = el.textContent.trim();
      if (category) categories.add(category);
    });
    
    // Add default categories if none found
    if (categories.size === 0) {
      return ['Technology', 'Science', 'AI & Machine Learning', 'Programming', 'Data Science', 'Business', 'News'];
    }
    
    return Array.from(categories).sort();
  },

  // Setup preference modal interactions
  setupPreferenceModalInteractions(modal) {
    // Close button
    modal.querySelector('.preference-close-btn').addEventListener('click', () => {
      modal.remove();
    });

    // Backdrop click
    modal.querySelector('.preference-modal-backdrop').addEventListener('click', () => {
      modal.remove();
    });

    // Category chips
    modal.querySelectorAll('.category-chip').forEach(chip => {
      chip.addEventListener('click', () => {
        chip.classList.toggle('selected');
      });
    });

    // Cancel button
    modal.querySelector('.cancel-preferences').addEventListener('click', () => {
      modal.remove();
    });

    // Save button
    modal.querySelector('.save-preferences').addEventListener('click', () => {
      this.saveModalPreferences(modal);
      modal.remove();
    });
  },

  // Save preferences from modal
  saveModalPreferences(modal) {
    const formData = new FormData(modal.querySelector('.preference-sections'));
    const newPreferences = {};

    // Get form values
    formData.forEach((value, key) => {
      if (value === 'on') {
        newPreferences[key] = true;
      } else {
        newPreferences[key] = value;
      }
    });

    // Get unchecked checkboxes (they don't appear in FormData)
    modal.querySelectorAll('input[type="checkbox"]').forEach(checkbox => {
      if (!checkbox.checked) {
        newPreferences[checkbox.name] = false;
      }
    });

    // Get selected categories
    const selectedCategories = Array.from(modal.querySelectorAll('.category-chip.selected'))
      .map(chip => chip.dataset.category);
    newPreferences.preferredCategories = selectedCategories;

    this.updatePreferences(newPreferences);
  },

  // Track preference-related events
  trackPreferencesLoaded() {
    this.trackPreferenceEvent('preferences_loaded', {
      has_preferences: this.preferences !== null,
      is_authenticated: this.isAuthenticated,
      preference_count: this.preferences ? Object.keys(this.preferences).length : 0
    });
  },

  trackPreferenceChanges(oldPrefs, newPrefs) {
    const changes = {};
    Object.keys(newPrefs).forEach(key => {
      if (oldPrefs[key] !== newPrefs[key]) {
        changes[key] = {
          old: oldPrefs[key],
          new: newPrefs[key]
        };
      }
    });

    this.trackPreferenceEvent('preferences_updated', {
      changed_fields: Object.keys(changes),
      change_count: Object.keys(changes).length,
      changes: changes
    });
  },

  trackPreferenceInference(type, data) {
    this.trackPreferenceEvent('preference_inferred', {
      inference_type: type,
      ...data
    });
  },

  trackPreferenceEvent(eventType, data) {
    if (window.BehaviorTracker) {
      window.BehaviorTracker.sendTrackingData('user_preference', {
        event_type: eventType,
        ...data,
        timestamp: new Date().toISOString()
      });
    }
  },

  // Dispatch custom event when preferences change
  dispatchPreferenceChangeEvent(updates) {
    const event = new CustomEvent('preferencesChanged', {
      detail: {
        updates: updates,
        preferences: this.getPreferences()
      }
    });
    
    document.dispatchEvent(event);
  },

  // Utility functions
  debounce(func, delay) {
    let timeoutId;
    return function(...args) {
      clearTimeout(timeoutId);
      timeoutId = setTimeout(() => func.apply(this, args), delay);
    };
  }
};

// Initialize when DOM is ready
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => UserPreferences.init());
} else {
  UserPreferences.init();
}

// Global exposure
window.UserPreferences = UserPreferences;