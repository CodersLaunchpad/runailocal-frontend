/**
 * Subscription Manager
 * Handles subscription tier features, access controls, and upgrade prompts
 */

const SubscriptionManager = {
  userTier: 'free', // Default to free
  tierFeatures: {
    free: {
      articlesPerMonth: 5,
      bookmarks: 10,
      searchQueries: 20,
      readingStats: false,
      advancedRecommendations: false,
      exportData: false,
      prioritySupport: false,
      adFree: false
    },
    premium: {
      articlesPerMonth: 100,
      bookmarks: 500,
      searchQueries: 200,
      readingStats: true,
      advancedRecommendations: true,
      exportData: true,
      prioritySupport: false,
      adFree: true
    },
    enterprise: {
      articlesPerMonth: -1, // Unlimited
      bookmarks: -1, // Unlimited
      searchQueries: -1, // Unlimited
      readingStats: true,
      advancedRecommendations: true,
      exportData: true,
      prioritySupport: true,
      adFree: true
    }
  },
  usageStats: {
    articlesRead: 0,
    bookmarksUsed: 0,
    searchQueriesUsed: 0
  },

  // Initialize subscription management
  init() {
    this.detectUserTier();
    this.loadUsageStats();
    this.setupAccessControls();
    this.setupUpgradePrompts();
    console.log('Subscription Manager initialized, tier:', this.userTier);
  },

  // Detect user's subscription tier
  detectUserTier() {
    // Method 1: Check for data attribute
    const tierElement = document.querySelector('[data-subscription-tier]');
    if (tierElement) {
      this.userTier = tierElement.dataset.subscriptionTier;
      return;
    }

    // Method 2: Check user preferences if available
    if (window.UserPreferences?.getPreference('subscriptionTier')) {
      this.userTier = window.UserPreferences.getPreference('subscriptionTier');
      return;
    }

    // Method 3: Make API call to get user info
    this.fetchUserTier();
  },

  // Fetch user tier from API
  async fetchUserTier() {
    try {
      const response = await fetch('/api/user/subscription', {
        credentials: 'include'
      });

      if (response.ok) {
        const data = await response.json();
        this.userTier = data.tier || 'free';
        this.usageStats = data.usage || this.usageStats;
      }
    } catch (error) {
      console.warn('Could not fetch subscription tier:', error);
      this.userTier = 'free'; // Default to free on error
    }
  },

  // Load usage statistics
  loadUsageStats() {
    try {
      const stored = localStorage.getItem('subscriptionUsage');
      if (stored) {
        this.usageStats = { ...this.usageStats, ...JSON.parse(stored) };
      }
    } catch (error) {
      console.warn('Could not load usage stats:', error);
    }
  },

  // Save usage statistics
  saveUsageStats() {
    try {
      localStorage.setItem('subscriptionUsage', JSON.stringify(this.usageStats));
    } catch (error) {
      console.warn('Could not save usage stats:', error);
    }
  },

  // Setup access controls throughout the application
  setupAccessControls() {
    this.setupArticleAccessControl();
    this.setupBookmarkAccessControl();
    this.setupSearchAccessControl();
    this.setupFeatureAccessControl();
  },

  // Control access to articles
  setupArticleAccessControl() {
    // Check article limits when viewing articles
    if (this.isArticlePage() && this.userTier === 'free') {
      const limit = this.tierFeatures.free.articlesPerMonth;
      
      if (this.usageStats.articlesRead >= limit) {
        this.showUpgradePrompt('articles', {
          title: 'Article Limit Reached',
          message: `You've read ${limit} articles this month. Upgrade to Premium for unlimited access.`,
          feature: 'Unlimited Articles',
          currentUsage: this.usageStats.articlesRead,
          limit: limit
        });
        return false;
      }
      
      // Track article read
      this.trackUsage('articlesRead');
      
      // Show warning when approaching limit
      if (this.usageStats.articlesRead >= limit * 0.8) {
        this.showUsageWarning('articles', this.usageStats.articlesRead, limit);
      }
    }
    
    return true;
  },

  // Control access to bookmark functionality
  setupBookmarkAccessControl() {
    document.addEventListener('click', (e) => {
      const bookmarkBtn = e.target.closest('.bookmark-btn');
      if (bookmarkBtn && !this.checkBookmarkAccess()) {
        e.preventDefault();
        e.stopPropagation();
        return false;
      }
    });
  },

  // Check bookmark access
  checkBookmarkAccess() {
    const limit = this.tierFeatures[this.userTier].bookmarks;
    
    if (limit > 0 && this.usageStats.bookmarksUsed >= limit) {
      this.showUpgradePrompt('bookmarks', {
        title: 'Bookmark Limit Reached',
        message: `You've used all ${limit} bookmarks. Upgrade for more storage.`,
        feature: this.userTier === 'free' ? '500 Bookmarks' : 'Unlimited Bookmarks',
        currentUsage: this.usageStats.bookmarksUsed,
        limit: limit
      });
      return false;
    }
    
    return true;
  },

  // Control access to search functionality
  setupSearchAccessControl() {
    document.addEventListener('submit', (e) => {
      if (this.isSearchForm(e.target) && !this.checkSearchAccess()) {
        e.preventDefault();
        return false;
      }
    });
  },

  // Check search access
  checkSearchAccess() {
    const limit = this.tierFeatures[this.userTier].searchQueries;
    
    if (limit > 0 && this.usageStats.searchQueriesUsed >= limit) {
      this.showUpgradePrompt('search', {
        title: 'Search Limit Reached',
        message: `You've used all ${limit} searches this month. Upgrade for more searches.`,
        feature: this.userTier === 'free' ? '200 Searches/month' : 'Unlimited Searches',
        currentUsage: this.usageStats.searchQueriesUsed,
        limit: limit
      });
      return false;
    }
    
    return true;
  },

  // Setup feature access controls
  setupFeatureAccessControl() {
    // Hide/disable features based on subscription tier
    this.controlReadingStats();
    this.controlDataExport();
    this.controlAdvancedFeatures();
  },

  // Control reading stats access
  controlReadingStats() {
    if (!this.tierFeatures[this.userTier].readingStats) {
      // Hide or disable reading stats
      const statsElements = document.querySelectorAll('.reading-stats, .behavior-insights');
      statsElements.forEach(el => {
        el.classList.add('premium-feature');
        this.addUpgradeOverlay(el, 'Reading Statistics');
      });
    }
  },

  // Control data export access
  controlDataExport() {
    if (!this.tierFeatures[this.userTier].exportData) {
      const exportButtons = document.querySelectorAll('.export-data, [data-action="export"]');
      exportButtons.forEach(btn => {
        btn.disabled = true;
        btn.classList.add('premium-feature');
        btn.addEventListener('click', (e) => {
          e.preventDefault();
          this.showUpgradePrompt('export', {
            title: 'Data Export - Premium Feature',
            message: 'Export your reading data and statistics with Premium.',
            feature: 'Data Export'
          });
        });
      });
    }
  },

  // Control advanced features
  controlAdvancedFeatures() {
    if (!this.tierFeatures[this.userTier].advancedRecommendations) {
      // Limit recommendation features
      const advancedRecs = document.querySelectorAll('.advanced-recommendations');
      advancedRecs.forEach(el => {
        el.classList.add('premium-feature');
        this.addUpgradeOverlay(el, 'Advanced Recommendations');
      });
    }
  },

  // Add upgrade overlay to elements
  addUpgradeOverlay(element, featureName) {
    const overlay = document.createElement('div');
    overlay.className = 'subscription-overlay';
    overlay.innerHTML = `
      <div class="subscription-overlay-content">
        <div class="subscription-overlay-icon">⭐</div>
        <h4>${featureName}</h4>
        <p>Upgrade to Premium to unlock this feature</p>
        <button class="upgrade-btn" onclick="SubscriptionManager.showUpgradeModal()">
          Upgrade Now
        </button>
      </div>
    `;

    // Position overlay
    element.style.position = 'relative';
    element.appendChild(overlay);
  },

  // Track usage
  trackUsage(type, amount = 1) {
    this.usageStats[type] = (this.usageStats[type] || 0) + amount;
    this.saveUsageStats();
    
    // Send usage tracking
    if (window.BehaviorTracker) {
      window.BehaviorTracker.sendTrackingData('subscription_usage', {
        usage_type: type,
        amount: amount,
        total_usage: this.usageStats[type],
        subscription_tier: this.userTier,
        timestamp: new Date().toISOString()
      });
    }
  },

  // Show usage warning when approaching limits
  showUsageWarning(type, current, limit) {
    const remaining = limit - current;
    const percentage = Math.round((current / limit) * 100);

    const warning = document.createElement('div');
    warning.className = 'usage-warning';
    warning.innerHTML = `
      <div class="usage-warning-content">
        <span class="usage-warning-icon">⚠️</span>
        <div class="usage-warning-text">
          <strong>Usage Warning</strong>
          <p>You've used ${current} of ${limit} ${type} (${percentage}%). Only ${remaining} remaining this month.</p>
        </div>
        <button class="usage-warning-upgrade" onclick="SubscriptionManager.showUpgradeModal()">
          Upgrade
        </button>
      </div>
    `;

    document.body.appendChild(warning);

    // Auto-remove after 10 seconds
    setTimeout(() => {
      warning.remove();
    }, 10000);
  },

  // Setup upgrade prompts
  setupUpgradePrompts() {
    // Add upgrade prompts to various elements
    this.addUpgradePromptToNavigation();
    this.addUsageMeter();
  },

  // Add upgrade prompt to navigation
  addUpgradePromptToNavigation() {
    if (this.userTier === 'free') {
      const navbar = document.querySelector('.navbar, .nav, header');
      if (navbar) {
        const upgradeBtn = document.createElement('button');
        upgradeBtn.className = 'nav-upgrade-btn';
        upgradeBtn.innerHTML = '⭐ Upgrade';
        upgradeBtn.onclick = () => this.showUpgradeModal();
        
        // Insert before profile or at the end
        const profileBtn = navbar.querySelector('.profile-toggle, .user-menu');
        if (profileBtn) {
          profileBtn.parentNode.insertBefore(upgradeBtn, profileBtn);
        } else {
          navbar.appendChild(upgradeBtn);
        }
      }
    }
  },

  // Add usage meter for current month
  addUsageMeter() {
    if (this.userTier === 'free') {
      const features = this.tierFeatures.free;
      
      let usageMeterHTML = '<div class="usage-meter"><h4>Monthly Usage</h4>';
      
      // Articles usage
      if (features.articlesPerMonth > 0) {
        const articlePercent = Math.min((this.usageStats.articlesRead / features.articlesPerMonth) * 100, 100);
        usageMeterHTML += `
          <div class="usage-item">
            <div class="usage-label">Articles: ${this.usageStats.articlesRead}/${features.articlesPerMonth}</div>
            <div class="usage-bar">
              <div class="usage-fill" style="width: ${articlePercent}%"></div>
            </div>
          </div>
        `;
      }
      
      // Bookmarks usage
      if (features.bookmarks > 0) {
        const bookmarkPercent = Math.min((this.usageStats.bookmarksUsed / features.bookmarks) * 100, 100);
        usageMeterHTML += `
          <div class="usage-item">
            <div class="usage-label">Bookmarks: ${this.usageStats.bookmarksUsed}/${features.bookmarks}</div>
            <div class="usage-bar">
              <div class="usage-fill" style="width: ${bookmarkPercent}%"></div>
            </div>
          </div>
        `;
      }
      
      usageMeterHTML += '</div>';
      
      // Add to sidebar or footer
      const sidebar = document.querySelector('.sidebar, aside');
      if (sidebar) {
        const usageMeter = document.createElement('div');
        usageMeter.innerHTML = usageMeterHTML;
        sidebar.appendChild(usageMeter);
      }
    }
  },

  // Show upgrade prompt modal
  showUpgradePrompt(type, options = {}) {
    const modal = document.createElement('div');
    modal.className = 'upgrade-prompt-modal';
    modal.innerHTML = `
      <div class="upgrade-prompt-backdrop" onclick="this.parentElement.remove()"></div>
      <div class="upgrade-prompt-content">
        <span class="upgrade-prompt-close" onclick="this.closest('.upgrade-prompt-modal').remove()">&times;</span>
        
        <div class="upgrade-prompt-header">
          <div class="upgrade-prompt-icon">⭐</div>
          <h2>${options.title || 'Upgrade Required'}</h2>
          <p>${options.message || 'This feature requires a Premium subscription.'}</p>
        </div>
        
        <div class="upgrade-prompt-feature">
          <h3>Unlock ${options.feature || 'Premium Features'}</h3>
          ${options.currentUsage !== undefined ? 
            `<div class="upgrade-usage-info">
              Current usage: ${options.currentUsage}/${options.limit}
            </div>` : ''
          }
        </div>
        
        <div class="upgrade-prompt-plans">
          <div class="upgrade-plan ${this.userTier === 'free' ? 'recommended' : ''}">
            <h4>Premium</h4>
            <div class="upgrade-price">$9.99/month</div>
            <ul>
              <li>100 articles/month</li>
              <li>500 bookmarks</li>
              <li>Reading statistics</li>
              <li>Advanced recommendations</li>
              <li>Ad-free experience</li>
            </ul>
            <button class="upgrade-btn-primary" onclick="SubscriptionManager.initiateUpgrade('premium')">
              Choose Premium
            </button>
          </div>
          
          <div class="upgrade-plan">
            <h4>Enterprise</h4>
            <div class="upgrade-price">$29.99/month</div>
            <ul>
              <li>Unlimited everything</li>
              <li>Priority support</li>
              <li>Data export</li>
              <li>Advanced analytics</li>
              <li>Team features</li>
            </ul>
            <button class="upgrade-btn-secondary" onclick="SubscriptionManager.initiateUpgrade('enterprise')">
              Choose Enterprise
            </button>
          </div>
        </div>
        
        <div class="upgrade-prompt-footer">
          <p>30-day money-back guarantee • Cancel anytime</p>
        </div>
      </div>
    `;

    document.body.appendChild(modal);
    modal.classList.add('behavior-fade-in');

    // Track upgrade prompt shown
    this.trackUpgradeEvent('prompt_shown', {
      prompt_type: type,
      current_tier: this.userTier,
      trigger: options.feature || type
    });
  },

  // Show full upgrade modal
  showUpgradeModal() {
    this.showUpgradePrompt('manual', {
      title: 'Upgrade Your Experience',
      message: 'Unlock powerful features and unlimited access with Premium.',
      feature: 'All Premium Features'
    });
  },

  // Initiate upgrade process
  initiateUpgrade(tier) {
    // Track upgrade attempt
    this.trackUpgradeEvent('upgrade_attempted', {
      target_tier: tier,
      current_tier: this.userTier
    });

    // Here you would integrate with your payment processor
    // For now, we'll just show a message
    alert(`Redirecting to ${tier} upgrade checkout...`);
    
    // In a real implementation, you might do:
    // window.location.href = `/upgrade/${tier}`;
    // Or integrate with Stripe, PayPal, etc.
  },

  // Track upgrade-related events
  trackUpgradeEvent(eventType, data) {
    if (window.BehaviorTracker) {
      window.BehaviorTracker.sendTrackingData('subscription_event', {
        event_type: eventType,
        ...data,
        timestamp: new Date().toISOString()
      });
    }
  },

  // Check if user can access a feature
  canAccessFeature(feature) {
    return this.tierFeatures[this.userTier][feature] === true ||
           this.tierFeatures[this.userTier][feature] === -1; // Unlimited
  },

  // Check if user has reached a usage limit
  hasReachedLimit(usageType) {
    const limit = this.tierFeatures[this.userTier][usageType];
    if (limit === -1) return false; // Unlimited
    return this.usageStats[usageType] >= limit;
  },

  // Get remaining usage for a feature
  getRemainingUsage(usageType) {
    const limit = this.tierFeatures[this.userTier][usageType];
    if (limit === -1) return -1; // Unlimited
    return Math.max(0, limit - (this.usageStats[usageType] || 0));
  },

  // Utility functions
  isArticlePage() {
    return window.location.pathname.includes('/article/');
  },

  isSearchForm(form) {
    return form && (
      form.role === 'search' || 
      form.classList.contains('search-form') ||
      form.querySelector('input[type="search"], input[name*="search"]')
    );
  },

  // Reset monthly usage (would typically be called by backend)
  resetMonthlyUsage() {
    this.usageStats = {
      articlesRead: 0,
      bookmarksUsed: 0,
      searchQueriesUsed: 0
    };
    this.saveUsageStats();
  }
};

// Initialize when DOM is ready
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => SubscriptionManager.init());
} else {
  SubscriptionManager.init();
}

// Global exposure
window.SubscriptionManager = SubscriptionManager;