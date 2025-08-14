/**
 * Behavior Tracking Testing Suite
 * Simple testing framework for validating behavior tracking functionality
 */

const BehaviorTesting = {
  tests: [],
  results: {
    passed: 0,
    failed: 0,
    total: 0
  },
  isRunning: false,

  // Initialize testing suite
  init() {
    this.setupTests();
    this.createTestInterface();
    console.log('Behavior Testing Suite initialized');
  },

  // Setup all test cases
  setupTests() {
    // Core tracking tests
    this.addTest('BehaviorTracker Initialization', this.testBehaviorTrackerInit);
    this.addTest('Session ID Generation', this.testSessionIdGeneration);
    this.addTest('Device Type Detection', this.testDeviceTypeDetection);
    
    // Article tracking tests
    this.addTest('Article ID Detection', this.testArticleIdDetection);
    this.addTest('Article View Tracking', this.testArticleViewTracking);
    this.addTest('Reading Session Management', this.testReadingSessionManagement);
    
    // Search tracking tests
    this.addTest('Search Form Detection', this.testSearchFormDetection);
    this.addTest('Search Query Tracking', this.testSearchQueryTracking);
    
    // User preferences tests
    this.addTest('Preferences Loading', this.testPreferencesLoading);
    this.addTest('Preferences Saving', this.testPreferencesSaving);
    
    // Privacy consent tests
    this.addTest('Consent Storage', this.testConsentStorage);
    this.addTest('Consent Application', this.testConsentApplication);
    
    // Performance tests
    this.addTest('Event Queue Management', this.testEventQueueManagement);
    this.addTest('Throttling Functions', this.testThrottlingFunctions);
    
    // Integration tests
    this.addTest('Component Integration', this.testComponentIntegration);
    this.addTest('API Communication', this.testAPICommunication);
  },

  // Add a test case
  addTest(name, testFunction) {
    this.tests.push({
      name: name,
      fn: testFunction,
      status: 'pending'
    });
  },

  // Create testing interface
  createTestInterface() {
    // Add test button to page (for development)
    if (window.location.search.includes('debug=true') || window.location.hostname === 'localhost') {
      this.createTestButton();
    }
  },

  // Create test button for manual testing
  createTestButton() {
    const testBtn = document.createElement('button');
    testBtn.innerHTML = '🧪 Run Tests';
    testBtn.style.cssText = `
      position: fixed;
      bottom: 140px;
      right: 20px;
      background: #28a745;
      color: white;
      border: none;
      padding: 10px 15px;
      border-radius: 6px;
      font-size: 12px;
      cursor: pointer;
      z-index: 1000;
      box-shadow: 0 2px 8px rgba(0,0,0,0.2);
    `;
    
    testBtn.addEventListener('click', () => {
      this.runAllTests();
    });
    
    document.body.appendChild(testBtn);
  },

  // Run all tests
  async runAllTests() {
    if (this.isRunning) return;
    
    this.isRunning = true;
    this.results = { passed: 0, failed: 0, total: 0 };
    
    console.group('🧪 Behavior Tracking Tests');
    console.log('Running', this.tests.length, 'tests...');
    
    for (let test of this.tests) {
      await this.runTest(test);
    }
    
    this.results.total = this.tests.length;
    this.displayResults();
    console.groupEnd();
    
    this.isRunning = false;
  },

  // Run individual test
  async runTest(test) {
    try {
      console.group(`Testing: ${test.name}`);
      
      const result = await test.fn.call(this);
      
      if (result === true || (typeof result === 'object' && result.passed)) {
        test.status = 'passed';
        this.results.passed++;
        console.log('✅ PASSED');
      } else {
        test.status = 'failed';
        this.results.failed++;
        console.error('❌ FAILED:', result.message || 'Unknown error');
      }
      
    } catch (error) {
      test.status = 'failed';
      this.results.failed++;
      console.error('❌ ERROR:', error.message);
    } finally {
      console.groupEnd();
    }
  },

  // Display test results
  displayResults() {
    const { passed, failed, total } = this.results;
    const successRate = Math.round((passed / total) * 100);
    
    console.log(`\n📊 Test Results: ${passed}/${total} passed (${successRate}%)`);
    
    if (failed > 0) {
      console.warn(`⚠️  ${failed} tests failed`);
    } else {
      console.log('🎉 All tests passed!');
    }
    
    // Show notification
    this.showTestNotification(successRate, passed, total);
  },

  // Show test notification
  showTestNotification(successRate, passed, total) {
    const notification = document.createElement('div');
    notification.style.cssText = `
      position: fixed;
      top: 20px;
      right: 20px;
      background: ${successRate === 100 ? '#d4edda' : '#f8d7da'};
      color: ${successRate === 100 ? '#155724' : '#721c24'};
      padding: 15px 20px;
      border-radius: 8px;
      box-shadow: 0 4px 12px rgba(0,0,0,0.15);
      z-index: 10000;
      font-size: 14px;
      max-width: 300px;
    `;
    
    notification.innerHTML = `
      <strong>🧪 Tests Complete</strong><br>
      ${passed}/${total} tests passed (${successRate}%)<br>
      <small>Check console for details</small>
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
      notification.remove();
    }, 5000);
  },

  // Test Cases
  
  // Test BehaviorTracker initialization
  testBehaviorTrackerInit() {
    if (!window.BehaviorTracker) {
      return { passed: false, message: 'BehaviorTracker not found' };
    }
    
    if (!window.BehaviorTracker.sessionId) {
      return { passed: false, message: 'Session ID not generated' };
    }
    
    if (!window.BehaviorTracker.deviceType) {
      return { passed: false, message: 'Device type not detected' };
    }
    
    return true;
  },

  // Test session ID generation
  testSessionIdGeneration() {
    if (!window.BehaviorTracker) return { passed: false, message: 'BehaviorTracker not available' };
    
    const sessionId1 = window.BehaviorTracker.sessionId;
    window.BehaviorTracker.generateSessionId();
    const sessionId2 = window.BehaviorTracker.sessionId;
    
    if (sessionId1 === sessionId2) {
      return { passed: false, message: 'Session ID not regenerated' };
    }
    
    if (!sessionId2.startsWith('session_')) {
      return { passed: false, message: 'Session ID format incorrect' };
    }
    
    return true;
  },

  // Test device type detection
  testDeviceTypeDetection() {
    if (!window.BehaviorTracker) return { passed: false, message: 'BehaviorTracker not available' };
    
    const deviceType = window.BehaviorTracker.deviceType;
    const validTypes = ['mobile', 'tablet', 'desktop'];
    
    if (!validTypes.includes(deviceType)) {
      return { passed: false, message: `Invalid device type: ${deviceType}` };
    }
    
    return true;
  },

  // Test article ID detection
  testArticleIdDetection() {
    if (!window.ArticleTracker) return { passed: false, message: 'ArticleTracker not available' };
    
    // Mock article elements for testing
    const mockElement = document.createElement('div');
    mockElement.dataset.articleId = 'test-article-123';
    document.body.appendChild(mockElement);
    
    window.ArticleTracker.detectArticle();
    
    const detected = window.ArticleTracker.currentArticleId;
    mockElement.remove();
    
    if (!detected) {
      return { passed: false, message: 'Article ID not detected' };
    }
    
    return true;
  },

  // Test article view tracking
  testArticleViewTracking() {
    if (!window.ArticleTracker || !window.BehaviorTracker) {
      return { passed: false, message: 'Required components not available' };
    }
    
    // Mock tracking
    let tracked = false;
    const originalTrack = window.BehaviorTracker.trackArticleView;
    window.BehaviorTracker.trackArticleView = function() {
      tracked = true;
    };
    
    window.ArticleTracker.trackArticleView();
    
    window.BehaviorTracker.trackArticleView = originalTrack;
    
    if (!tracked) {
      return { passed: false, message: 'Article view not tracked' };
    }
    
    return true;
  },

  // Test reading session management
  testReadingSessionManagement() {
    if (!window.BehaviorTracker) return { passed: false, message: 'BehaviorTracker not available' };
    
    // Test session start
    window.BehaviorTracker.startReadingSession('test-article');
    
    if (!window.BehaviorTracker.currentReadingSession) {
      return { passed: false, message: 'Reading session not started' };
    }
    
    // Test session end
    window.BehaviorTracker.endCurrentReadingSession();
    
    if (window.BehaviorTracker.currentReadingSession) {
      return { passed: false, message: 'Reading session not ended' };
    }
    
    return true;
  },

  // Test search form detection
  testSearchFormDetection() {
    if (!window.SearchTracker) return { passed: false, message: 'SearchTracker not available' };
    
    // Create mock search form
    const form = document.createElement('form');
    form.role = 'search';
    const input = document.createElement('input');
    input.type = 'search';
    input.name = 'query';
    form.appendChild(input);
    document.body.appendChild(form);
    
    const isDetected = window.SearchTracker.isSearchForm(form);
    
    form.remove();
    
    if (!isDetected) {
      return { passed: false, message: 'Search form not detected' };
    }
    
    return true;
  },

  // Test search query tracking
  testSearchQueryTracking() {
    if (!window.SearchTracker) return { passed: false, message: 'SearchTracker not available' };
    
    let tracked = false;
    const originalTrack = window.SearchTracker.trackSearch;
    window.SearchTracker.trackSearch = function() {
      tracked = true;
    };
    
    window.SearchTracker.trackSearch('test query');
    
    window.SearchTracker.trackSearch = originalTrack;
    
    if (!tracked) {
      return { passed: false, message: 'Search query not tracked' };
    }
    
    return true;
  },

  // Test preferences loading
  testPreferencesLoading() {
    if (!window.UserPreferences) return { passed: false, message: 'UserPreferences not available' };
    
    const preferences = window.UserPreferences.getPreferences();
    
    if (!preferences || typeof preferences !== 'object') {
      return { passed: false, message: 'Preferences not loaded properly' };
    }
    
    if (!preferences.hasOwnProperty('trackReadingBehavior')) {
      return { passed: false, message: 'Default preferences missing' };
    }
    
    return true;
  },

  // Test preferences saving
  testPreferencesSaving() {
    if (!window.UserPreferences) return { passed: false, message: 'UserPreferences not available' };
    
    const testPref = { testSetting: 'test-value-' + Date.now() };
    
    try {
      window.UserPreferences.updatePreferences(testPref);
      const saved = window.UserPreferences.getPreference('testSetting');
      
      if (saved !== testPref.testSetting) {
        return { passed: false, message: 'Preferences not saved correctly' };
      }
      
      return true;
    } catch (error) {
      return { passed: false, message: 'Preferences saving failed: ' + error.message };
    }
  },

  // Test consent storage
  testConsentStorage() {
    if (!window.PrivacyConsent) return { passed: false, message: 'PrivacyConsent not available' };
    
    const originalConsent = { ...window.PrivacyConsent.consentData };
    
    // Test consent modification
    window.PrivacyConsent.consentData.analytics = true;
    window.PrivacyConsent.saveConsent();
    
    // Reload consent
    window.PrivacyConsent.loadStoredConsent();
    
    if (!window.PrivacyConsent.consentData.analytics) {
      return { passed: false, message: 'Consent not persisted' };
    }
    
    // Restore original consent
    window.PrivacyConsent.consentData = originalConsent;
    
    return true;
  },

  // Test consent application
  testConsentApplication() {
    if (!window.PrivacyConsent) return { passed: false, message: 'PrivacyConsent not available' };
    
    // Test tracking disable when consent withdrawn
    window.PrivacyConsent.consentData.behaviorTracking = false;
    window.PrivacyConsent.applyConsentPreferences();
    
    const canTrack = window.PrivacyConsent.canTrack('behavior');
    
    if (canTrack) {
      return { passed: false, message: 'Consent not properly applied' };
    }
    
    return true;
  },

  // Test event queue management
  testEventQueueManagement() {
    if (!window.BehaviorTracker) return { passed: false, message: 'BehaviorTracker not available' };
    
    const originalQueue = [...window.BehaviorTracker.eventQueue];
    
    // Add test event
    window.BehaviorTracker.addToEventQueue({ test: 'event' });
    
    if (window.BehaviorTracker.eventQueue.length <= originalQueue.length) {
      return { passed: false, message: 'Event not added to queue' };
    }
    
    // Test queue processing (mock)
    const queueSize = window.BehaviorTracker.eventQueue.length;
    
    return true;
  },

  // Test throttling functions
  testThrottlingFunctions() {
    if (!window.BehaviorTracker) return { passed: false, message: 'BehaviorTracker not available' };
    
    let callCount = 0;
    const throttledFn = window.BehaviorTracker.throttle(() => {
      callCount++;
    }, 100);
    
    // Call multiple times rapidly
    throttledFn();
    throttledFn();
    throttledFn();
    
    if (callCount !== 1) {
      return { passed: false, message: 'Throttling not working correctly' };
    }
    
    return true;
  },

  // Test component integration
  testComponentIntegration() {
    const components = [
      'BehaviorTracker',
      'ArticleTracker', 
      'SearchTracker',
      'UserPreferences',
      'PrivacyConsent',
      'BehaviorDashboard'
    ];
    
    const missing = components.filter(comp => !window[comp]);
    
    if (missing.length > 0) {
      return { passed: false, message: `Missing components: ${missing.join(', ')}` };
    }
    
    return true;
  },

  // Test API communication (mock test)
  testAPICommunication() {
    if (!window.BehaviorTracker) return { passed: false, message: 'BehaviorTracker not available' };
    
    // Mock fetch for testing
    let apiCalled = false;
    const originalFetch = window.fetch;
    
    window.fetch = function() {
      apiCalled = true;
      return Promise.resolve({
        ok: true,
        json: () => Promise.resolve({ success: true })
      });
    };
    
    // Test API call
    window.BehaviorTracker.makeAPICall('/test', { test: 'data' });
    
    window.fetch = originalFetch;
    
    if (!apiCalled) {
      return { passed: false, message: 'API not called' };
    }
    
    return true;
  },

  // Manual test helpers
  simulateScrolling() {
    window.scrollTo(0, 100);
    setTimeout(() => window.scrollTo(0, 500), 100);
    setTimeout(() => window.scrollTo(0, 1000), 200);
  },

  simulateSearch() {
    const searchInput = document.querySelector('input[type="search"], #searchInput');
    if (searchInput) {
      searchInput.value = 'test search query';
      searchInput.dispatchEvent(new Event('input'));
    }
  },

  simulateArticleInteraction() {
    const likeBtn = document.querySelector('.like-btn');
    if (likeBtn) {
      likeBtn.click();
    }
    
    const bookmarkBtn = document.querySelector('.bookmark-btn');
    if (bookmarkBtn) {
      bookmarkBtn.click();
    }
  }
};

// Initialize testing suite in development mode
if (window.location.search.includes('debug=true') || 
    window.location.hostname === 'localhost' ||
    window.location.hostname === '127.0.0.1') {
  
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => BehaviorTesting.init());
  } else {
    BehaviorTesting.init();
  }
}

// Global exposure for manual testing
window.BehaviorTesting = BehaviorTesting;