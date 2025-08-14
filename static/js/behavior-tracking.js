/**
 * Behavior Tracking System
 * Frontend integration for user behavior analytics
 */

// Configuration constants
const BEHAVIOR_CONFIG = {
  API_BASE_URL: '/api/behavior',
  SCROLL_THROTTLE: 100, // ms
  READING_THROTTLE: 1000, // ms
  BATCH_SIZE: 10,
  OFFLINE_RETRY_ATTEMPTS: 3,
  SESSION_TIMEOUT: 30 * 60 * 1000, // 30 minutes
  DEBOUNCE_DELAY: 300, // ms
};

// Global behavior tracking state
const BehaviorTracker = {
  sessionId: null,
  deviceType: null,
  currentReadingSession: null,
  eventQueue: [],
  isOnline: navigator.onLine,
  throttledEvents: new Map(),
  
  // Initialize the behavior tracking system
  init() {
    this.detectDeviceType();
    this.generateSessionId();
    this.setupEventListeners();
    this.setupOfflineSupport();
    this.startHeartbeat();
    
    console.log('Behavior Tracker initialized:', {
      sessionId: this.sessionId,
      deviceType: this.deviceType
    });
  },

  // Generate unique session ID
  generateSessionId() {
    this.sessionId = 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    
    // Store in sessionStorage for consistency across page loads
    if (typeof(Storage) !== "undefined") {
      sessionStorage.setItem('behaviorSessionId', this.sessionId);
    }
  },

  // Detect device type from user agent
  detectDeviceType() {
    const userAgent = navigator.userAgent.toLowerCase();
    
    if (/mobile|android|iphone|ipad|ipod|blackberry|iemobile|opera mini/.test(userAgent)) {
      if (/ipad|tablet/.test(userAgent) || (window.innerWidth >= 768 && window.innerWidth <= 1024)) {
        this.deviceType = 'tablet';
      } else {
        this.deviceType = 'mobile';
      }
    } else {
      this.deviceType = 'desktop';
    }
  },

  // Setup event listeners for various interactions
  setupEventListeners() {
    // Page visibility change
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) {
        this.pauseReadingSession();
      } else {
        this.resumeReadingSession();
      }
    });

    // Window unload/beforeunload
    window.addEventListener('beforeunload', () => {
      this.endCurrentReadingSession();
      this.flushEventQueue();
    });

    // Focus/blur events
    window.addEventListener('focus', () => this.resumeReadingSession());
    window.addEventListener('blur', () => this.pauseReadingSession());

    // Search form submissions
    document.addEventListener('submit', (e) => {
      if (e.target.matches('form[role="search"], .search-form, #searchForm')) {
        this.handleSearchSubmit(e);
      }
    });

    // Link clicks (for navigation tracking)
    document.addEventListener('click', (e) => {
      if (e.target.matches('a[href], a[href] *')) {
        const link = e.target.closest('a');
        this.trackLinkClick(link);
      }
    });
  },

  // Setup offline support
  setupOfflineSupport() {
    window.addEventListener('online', () => {
      this.isOnline = true;
      this.processOfflineQueue();
    });

    window.addEventListener('offline', () => {
      this.isOnline = false;
    });
  },

  // Start heartbeat to keep session alive
  startHeartbeat() {
    setInterval(() => {
      if (this.currentReadingSession && !document.hidden) {
        this.sendHeartbeat();
      }
    }, 30000); // 30 seconds
  },

  // Track article view
  trackArticleView(articleId, metadata = {}) {
    const viewData = {
      article_id: articleId,
      session_id: this.sessionId,
      device_type: this.deviceType,
      referrer: document.referrer || null,
      timestamp: new Date().toISOString(),
      viewport_width: window.innerWidth,
      viewport_height: window.innerHeight,
      user_agent: navigator.userAgent,
      ...metadata
    };

    this.sendTrackingData('view', viewData);
    
    // Start reading session for articles
    if (this.isArticlePage()) {
      this.startReadingSession(articleId);
    }
  },

  // Start reading session
  startReadingSession(articleId) {
    if (this.currentReadingSession) {
      this.endCurrentReadingSession();
    }

    this.currentReadingSession = {
      session_id: this.generateReadingSessionId(),
      article_id: articleId,
      start_time: new Date().toISOString(),
      scroll_events: [],
      interactions: [],
      pauses: [],
      max_scroll_percentage: 0,
      active_time: 0,
      last_activity: Date.now(),
      is_active: true
    };

    // Setup scroll tracking
    this.setupScrollTracking();
    
    // Setup reading time tracking
    this.setupReadingTimeTracking();

    // Send session start to backend
    this.sendReadingSessionStart();
  },

  // Generate reading session ID
  generateReadingSessionId() {
    return 'reading_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
  },

  // Setup scroll tracking with throttling
  setupScrollTracking() {
    if (!this.currentReadingSession) return;

    const throttledScrollHandler = this.throttle((e) => {
      this.handleScrollEvent(e);
    }, BEHAVIOR_CONFIG.SCROLL_THROTTLE);

    window.addEventListener('scroll', throttledScrollHandler, { passive: true });

    // Store handler for cleanup
    this.currentReadingSession.scrollHandler = throttledScrollHandler;
  },

  // Handle scroll events
  handleScrollEvent(e) {
    if (!this.currentReadingSession || !this.currentReadingSession.is_active) return;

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

    // Ensure percentage is between 0 and 100
    const clampedPercentage = Math.max(0, Math.min(100, scrollPercentage));

    // Update max scroll percentage
    if (clampedPercentage > this.currentReadingSession.max_scroll_percentage) {
      this.currentReadingSession.max_scroll_percentage = clampedPercentage;
    }

    // Record scroll event
    const scrollEvent = {
      scroll_percentage: clampedPercentage,
      direction: this.getScrollDirection(scrollTop),
      viewport_height: windowHeight,
      document_height: documentHeight,
      timestamp: new Date().toISOString()
    };

    this.currentReadingSession.scroll_events.push(scrollEvent);
    this.currentReadingSession.last_activity = Date.now();

    // Send periodic updates
    this.queueScrollUpdate(scrollEvent);
  },

  // Get scroll direction
  getScrollDirection(currentScrollTop) {
    if (!this.lastScrollTop) {
      this.lastScrollTop = currentScrollTop;
      return 'initial';
    }

    const direction = currentScrollTop > this.lastScrollTop ? 'down' : 'up';
    this.lastScrollTop = currentScrollTop;
    return direction;
  },

  // Queue scroll update
  queueScrollUpdate(scrollEvent) {
    this.addToEventQueue({
      type: 'scroll_tracking',
      data: {
        session_id: this.currentReadingSession.session_id,
        ...scrollEvent
      }
    });
  },

  // Setup reading time tracking
  setupReadingTimeTracking() {
    if (!this.currentReadingSession) return;

    this.readingTimeInterval = setInterval(() => {
      if (this.currentReadingSession && this.currentReadingSession.is_active && !document.hidden) {
        this.currentReadingSession.active_time += 1000; // Add 1 second
        this.currentReadingSession.last_activity = Date.now();
      }
    }, 1000);
  },

  // Pause reading session
  pauseReadingSession() {
    if (!this.currentReadingSession) return;

    const now = Date.now();
    const pauseDuration = now - this.currentReadingSession.last_activity;

    this.currentReadingSession.is_active = false;
    this.currentReadingSession.pauses.push({
      start_time: new Date().toISOString(),
      reason: document.hidden ? 'tab_hidden' : 'focus_lost'
    });

    // Send pause event
    this.sendReadingSessionUpdate({
      event_type: 'pause',
      pause_duration: pauseDuration
    });
  },

  // Resume reading session
  resumeReadingSession() {
    if (!this.currentReadingSession) return;

    this.currentReadingSession.is_active = true;
    this.currentReadingSession.last_activity = Date.now();

    // Update last pause with end time
    const lastPause = this.currentReadingSession.pauses[this.currentReadingSession.pauses.length - 1];
    if (lastPause && !lastPause.end_time) {
      lastPause.end_time = new Date().toISOString();
    }

    // Send resume event
    this.sendReadingSessionUpdate({
      event_type: 'resume'
    });
  },

  // End current reading session
  endCurrentReadingSession() {
    if (!this.currentReadingSession) return;

    // Calculate final metrics
    const endTime = new Date().toISOString();
    const totalTime = Math.round(this.currentReadingSession.active_time / 1000); // Convert to seconds
    const completionPercentage = this.currentReadingSession.max_scroll_percentage;

    const sessionEnd = {
      session_id: this.currentReadingSession.session_id,
      end_time: endTime,
      total_time: totalTime,
      max_scroll_percentage: this.currentReadingSession.max_scroll_percentage,
      completion_percentage: completionPercentage,
      completed: completionPercentage >= 80, // Consider 80%+ as completed
      scroll_events: this.currentReadingSession.scroll_events.length,
      interaction_count: this.currentReadingSession.interactions.length,
      pause_count: this.currentReadingSession.pauses.length
    };

    // Send session end
    this.sendReadingSessionEnd(sessionEnd);

    // Cleanup
    if (this.readingTimeInterval) {
      clearInterval(this.readingTimeInterval);
    }

    if (this.currentReadingSession.scrollHandler) {
      window.removeEventListener('scroll', this.currentReadingSession.scrollHandler);
    }

    this.currentReadingSession = null;
  },

  // Track search queries
  trackSearch(query, resultsCount = 0, metadata = {}) {
    const searchData = {
      query: query.trim(),
      results_count: resultsCount,
      session_id: this.sessionId,
      device_type: this.deviceType,
      timestamp: new Date().toISOString(),
      ...metadata
    };

    this.sendTrackingData('search', searchData);
  },

  // Handle search form submission
  handleSearchSubmit(e) {
    const form = e.target;
    const formData = new FormData(form);
    const query = formData.get('query') || formData.get('q') || formData.get('search') || '';

    if (query.trim()) {
      // Track the search - we'll get results count from the response
      this.trackSearch(query);
    }
  },

  // Track link clicks
  trackLinkClick(link) {
    if (!link) return;

    const linkData = {
      url: link.href,
      text: link.textContent.trim(),
      type: this.getLinkType(link),
      session_id: this.sessionId,
      device_type: this.deviceType,
      timestamp: new Date().toISOString()
    };

    this.sendTrackingData('link_click', linkData);
  },

  // Determine link type
  getLinkType(link) {
    const href = link.href;
    const classes = link.className;

    if (href.includes('/article/')) return 'article_link';
    if (href.includes('/category/')) return 'category_link';
    if (href.includes('/user/') || href.includes('/author/')) return 'author_link';
    if (classes.includes('bookmark')) return 'bookmark_action';
    if (classes.includes('like')) return 'like_action';
    if (classes.includes('share')) return 'share_action';
    if (link.hostname !== window.location.hostname) return 'external_link';
    
    return 'internal_link';
  },

  // Send tracking data to backend
  sendTrackingData(actionType, data) {
    const payload = {
      action_type: actionType,
      data: data
    };

    this.addToEventQueue(payload);
    this.processEventQueue();
  },

  // Send reading session start
  sendReadingSessionStart() {
    if (!this.currentReadingSession) return;

    const payload = {
      session_id: this.currentReadingSession.session_id,
      article_id: this.currentReadingSession.article_id,
      start_time: this.currentReadingSession.start_time,
      device_type: this.deviceType,
      user_session_id: this.sessionId
    };

    this.makeAPICall('/reading-session/start', payload);
  },

  // Send reading session update
  sendReadingSessionUpdate(updateData) {
    if (!this.currentReadingSession) return;

    const payload = {
      session_id: this.currentReadingSession.session_id,
      ...updateData,
      timestamp: new Date().toISOString()
    };

    this.makeAPICall(`/reading-session/${this.currentReadingSession.session_id}`, payload, 'PUT');
  },

  // Send reading session end
  sendReadingSessionEnd(sessionData) {
    const payload = sessionData;
    this.makeAPICall(`/reading-session/${sessionData.session_id}/end`, payload, 'PUT');
  },

  // Send heartbeat
  sendHeartbeat() {
    if (!this.currentReadingSession) return;

    const payload = {
      session_id: this.currentReadingSession.session_id,
      active_time: this.currentReadingSession.active_time,
      max_scroll_percentage: this.currentReadingSession.max_scroll_percentage,
      timestamp: new Date().toISOString()
    };

    this.makeAPICall('/heartbeat', payload);
  },

  // Add event to queue
  addToEventQueue(event) {
    this.eventQueue.push({
      ...event,
      timestamp: new Date().toISOString(),
      id: this.generateEventId()
    });

    // Limit queue size
    if (this.eventQueue.length > 100) {
      this.eventQueue.shift();
    }
  },

  // Generate event ID
  generateEventId() {
    return Date.now() + '_' + Math.random().toString(36).substr(2, 5);
  },

  // Process event queue
  processEventQueue() {
    if (!this.isOnline || this.eventQueue.length === 0) return;

    // Process events in batches
    const batchSize = Math.min(BEHAVIOR_CONFIG.BATCH_SIZE, this.eventQueue.length);
    const batch = this.eventQueue.splice(0, batchSize);

    if (batch.length === 1) {
      // Single event
      this.makeAPICall('/track', batch[0]);
    } else {
      // Batch events
      this.makeAPICall('/track/batch', { events: batch });
    }
  },

  // Process offline queue
  processOfflineQueue() {
    if (this.eventQueue.length > 0) {
      console.log('Processing offline queue:', this.eventQueue.length, 'events');
      this.processEventQueue();
    }
  },

  // Flush all queued events
  flushEventQueue() {
    while (this.eventQueue.length > 0) {
      this.processEventQueue();
    }
  },

  // Make API call with retry logic
  makeAPICall(endpoint, data, method = 'POST') {
    const url = BEHAVIOR_CONFIG.API_BASE_URL + endpoint;
    
    const options = {
      method: method,
      headers: {
        'Content-Type': 'application/json',
        'X-Session-ID': this.sessionId,
      },
      body: JSON.stringify(data)
    };

    return this.fetchWithRetry(url, options)
      .then(response => {
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }
        return response.json();
      })
      .catch(error => {
        console.error('Behavior tracking API error:', error);
        
        // Re-queue failed events for retry
        if (!this.isOnline) {
          this.addToEventQueue({ 
            endpoint, 
            data, 
            method,
            retryCount: (data.retryCount || 0) + 1
          });
        }
      });
  },

  // Fetch with retry logic
  async fetchWithRetry(url, options, retryCount = 0) {
    try {
      const response = await fetch(url, options);
      return response;
    } catch (error) {
      if (retryCount < BEHAVIOR_CONFIG.OFFLINE_RETRY_ATTEMPTS) {
        // Exponential backoff
        const delay = Math.pow(2, retryCount) * 1000;
        await new Promise(resolve => setTimeout(resolve, delay));
        return this.fetchWithRetry(url, options, retryCount + 1);
      }
      throw error;
    }
  },

  // Utility: Throttle function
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

  // Utility: Debounce function
  debounce(func, delay) {
    let timeoutId;
    return function(...args) {
      clearTimeout(timeoutId);
      timeoutId = setTimeout(() => func.apply(this, args), delay);
    }
  },

  // Check if current page is an article page
  isArticlePage() {
    return window.location.pathname.includes('/article/') || 
           document.querySelector('article[data-article-id]') !== null ||
           document.querySelector('.article-body, #article-content') !== null;
  },

  // Get current article ID
  getCurrentArticleId() {
    // Try to get from URL
    const pathMatch = window.location.pathname.match(/\/article\/[^\/]+\/([^\/]+)/);
    if (pathMatch) return pathMatch[1];

    // Try to get from data attribute
    const articleElement = document.querySelector('[data-article-id]');
    if (articleElement) return articleElement.dataset.articleId;

    // Try to get from meta tag
    const metaArticle = document.querySelector('meta[property="article:id"]');
    if (metaArticle) return metaArticle.content;

    return null;
  },

  // Get reading progress
  getReadingProgress() {
    if (!this.currentReadingSession) return 0;
    return this.currentReadingSession.max_scroll_percentage;
  },

  // Get reading time in seconds
  getReadingTime() {
    if (!this.currentReadingSession) return 0;
    return Math.round(this.currentReadingSession.active_time / 1000);
  }
};

// Auto-initialize when DOM is loaded
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => BehaviorTracker.init());
} else {
  BehaviorTracker.init();
}

// Global exposure for manual tracking
window.BehaviorTracker = BehaviorTracker;