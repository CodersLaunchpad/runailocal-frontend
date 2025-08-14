/**
 * Behavior Dashboard
 * Creates and manages the user behavior analytics dashboard
 */

const BehaviorDashboard = {
  dashboardData: null,
  updateInterval: null,

  // Initialize dashboard
  init() {
    this.createDashboardElements();
    this.loadDashboardData();
    this.setupAutoUpdate();
    console.log('Behavior Dashboard initialized');
  },

  // Create dashboard UI elements
  createDashboardElements() {
    // Create reading progress bar
    this.createReadingProgressBar();
    
    // Create reading time display
    this.createReadingTimeDisplay();
    
    // Create preference trigger button
    this.createPreferenceTrigger();
  },

  // Create reading progress bar
  createReadingProgressBar() {
    if (document.querySelector('.reading-progress')) return;

    const progressBar = document.createElement('div');
    progressBar.className = 'reading-progress';
    progressBar.style.width = '0%';
    
    document.body.appendChild(progressBar);

    // Update progress on scroll
    window.addEventListener('scroll', this.throttle(() => {
      this.updateReadingProgress(progressBar);
    }, 100), { passive: true });
  },

  // Update reading progress bar
  updateReadingProgress(progressBar) {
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
    
    const clampedPercentage = Math.max(0, Math.min(100, scrollPercentage));
    progressBar.style.width = clampedPercentage + '%';
    
    // Show/hide progress bar based on scroll
    if (clampedPercentage > 5) {
      progressBar.classList.add('visible');
    } else {
      progressBar.classList.remove('visible');
    }
  },

  // Create reading time display
  createReadingTimeDisplay() {
    if (!this.isArticlePage()) return;
    if (document.querySelector('.reading-time-display')) return;

    const readingDisplay = document.createElement('div');
    readingDisplay.className = 'reading-time-display';
    readingDisplay.innerHTML = `
      <span class="reading-time-label">Reading: </span>
      <span class="reading-time-value">0s</span>
    `;
    
    document.body.appendChild(readingDisplay);

    // Update reading time periodically
    setInterval(() => {
      this.updateReadingTimeDisplay(readingDisplay);
    }, 1000);

    // Show after a delay
    setTimeout(() => {
      readingDisplay.classList.add('visible');
    }, 3000);
  },

  // Update reading time display
  updateReadingTimeDisplay(display) {
    if (!window.BehaviorTracker?.currentReadingSession) return;

    const readingTime = window.BehaviorTracker.getReadingTime();
    const readingProgress = window.BehaviorTracker.getReadingProgress();
    
    const timeValue = display.querySelector('.reading-time-value');
    
    if (readingTime < 60) {
      timeValue.textContent = `${readingTime}s`;
    } else if (readingTime < 3600) {
      const minutes = Math.floor(readingTime / 60);
      const seconds = readingTime % 60;
      timeValue.textContent = `${minutes}m ${seconds}s`;
    } else {
      const hours = Math.floor(readingTime / 3600);
      const minutes = Math.floor((readingTime % 3600) / 60);
      timeValue.textContent = `${hours}h ${minutes}m`;
    }

    // Add progress info
    const progressText = readingProgress > 0 ? ` (${readingProgress}%)` : '';
    if (progressText) {
      timeValue.textContent += progressText;
    }
  },

  // Create preference trigger button
  createPreferenceTrigger() {
    if (document.querySelector('.preference-trigger')) return;

    const triggerButton = document.createElement('button');
    triggerButton.className = 'preference-trigger';
    triggerButton.title = 'Customize your reading experience';
    triggerButton.innerHTML = `
      <svg viewBox="0 0 24 24" fill="currentColor">
        <path d="M12,15.5A3.5,3.5 0 0,1 8.5,12A3.5,3.5 0 0,1 12,8.5A3.5,3.5 0 0,1 15.5,12A3.5,3.5 0 0,1 12,15.5M19.43,12.97C19.47,12.65 19.5,12.33 19.5,12C19.5,11.67 19.47,11.34 19.43,11.03L21.54,9.37C21.73,9.22 21.78,8.95 21.66,8.73L19.66,5.27C19.54,5.05 19.27,4.96 19.05,5.05L16.56,6.05C16.04,5.66 15.5,5.32 14.87,5.07L14.5,2.42C14.46,2.18 14.25,2 14,2H10C9.75,2 9.54,2.18 9.5,2.42L9.13,5.07C8.5,5.32 7.96,5.66 7.44,6.05L4.95,5.05C4.73,4.96 4.46,5.05 4.34,5.27L2.34,8.73C2.22,8.95 2.27,9.22 2.46,9.37L4.57,11.03C4.53,11.34 4.5,11.67 4.5,12C4.5,12.33 4.53,12.65 4.57,12.97L2.46,14.63C2.27,14.78 2.22,15.05 2.34,15.27L4.34,18.73C4.46,18.95 4.73,19.03 4.95,18.95L7.44,17.94C7.96,18.34 8.5,18.68 9.13,18.93L9.5,21.58C9.54,21.82 9.75,22 10,22H14C14.25,22 14.46,21.82 14.5,21.58L14.87,18.93C15.5,18.68 16.04,18.34 16.56,17.94L19.05,18.95C19.27,19.03 19.54,18.95 19.66,18.73L21.66,15.27C21.78,15.05 21.73,14.78 21.54,14.63L19.43,12.97Z"/>
      </svg>
    `;

    document.body.appendChild(triggerButton);

    // Add click handler
    triggerButton.addEventListener('click', () => {
      this.showPreferenceModal();
    });

    // Show after page load
    setTimeout(() => {
      triggerButton.style.opacity = '1';
    }, 2000);
  },

  // Show preference modal
  showPreferenceModal() {
    if (window.UserPreferences) {
      const modal = window.UserPreferences.createPreferenceModal();
      modal.classList.add('behavior-fade-in');
    } else {
      console.warn('UserPreferences module not loaded');
    }
  },

  // Load dashboard data from server
  async loadDashboardData() {
    if (!this.isUserAuthenticated()) return;

    try {
      const response = await fetch('/api/behavior/dashboard', {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json'
        },
        credentials: 'include'
      });

      if (response.ok) {
        this.dashboardData = await response.json();
        this.updateDashboardUI();
      }
    } catch (error) {
      console.warn('Failed to load dashboard data:', error);
    }
  },

  // Update dashboard UI with data
  updateDashboardUI() {
    if (!this.dashboardData) return;

    // Update reading stats if available
    this.updateReadingStats();
    
    // Update recommendations
    this.updateRecommendations();
    
    // Show insights
    this.showBehaviorInsights();
  },

  // Update reading statistics
  updateReadingStats() {
    if (!this.dashboardData.reading_stats) return;

    const stats = this.dashboardData.reading_stats;
    
    // Create or update stats display
    let statsContainer = document.querySelector('.reading-stats-container');
    if (!statsContainer && this.isProfilePage()) {
      statsContainer = this.createReadingStatsContainer();
    }

    if (statsContainer) {
      statsContainer.innerHTML = `
        <h3>Your Reading Statistics</h3>
        <div class="behavior-insights-stats">
          <div class="behavior-stat">
            <div class="behavior-stat-value">${stats.articles_read || 0}</div>
            <div class="behavior-stat-label">Articles Read</div>
          </div>
          <div class="behavior-stat">
            <div class="behavior-stat-value">${this.formatTime(stats.total_reading_time || 0)}</div>
            <div class="behavior-stat-label">Reading Time</div>
          </div>
          <div class="behavior-stat">
            <div class="behavior-stat-value">${Math.round(stats.average_completion || 0)}%</div>
            <div class="behavior-stat-label">Avg Completion</div>
          </div>
          <div class="behavior-stat">
            <div class="behavior-stat-value">${stats.reading_streak || 0}</div>
            <div class="behavior-stat-label">Day Streak</div>
          </div>
        </div>
      `;
    }
  },

  // Create reading stats container
  createReadingStatsContainer() {
    const container = document.createElement('div');
    container.className = 'reading-stats-container behavior-insights';
    
    // Insert into profile page if exists
    const profileContent = document.querySelector('.profile-content, .user-profile, main');
    if (profileContent) {
      profileContent.insertBefore(container, profileContent.firstChild);
    }
    
    return container;
  },

  // Update recommendations
  updateRecommendations() {
    if (!this.dashboardData.recommendations) return;

    // This would be implemented to show personalized article recommendations
    console.log('Personalized recommendations:', this.dashboardData.recommendations);
  },

  // Show behavior insights
  showBehaviorInsights() {
    if (!this.dashboardData.insights || !this.isArticlePage()) return;

    const insights = this.dashboardData.insights;
    let insightsContainer = document.querySelector('.behavior-insights-container');
    
    if (!insightsContainer) {
      insightsContainer = this.createInsightsContainer();
    }

    if (insightsContainer && insights.show_insights) {
      insightsContainer.innerHTML = `
        <div class="behavior-insights">
          <h4>📊 Your Reading Insights</h4>
          <div class="behavior-insights-stats">
            <div class="behavior-stat">
              <div class="behavior-stat-value">${insights.preferred_length || 'Medium'}</div>
              <div class="behavior-stat-label">Preferred Length</div>
            </div>
            <div class="behavior-stat">
              <div class="behavior-stat-value">${insights.best_time || '12 PM'}</div>
              <div class="behavior-stat-label">Best Reading Time</div>
            </div>
            <div class="behavior-stat">
              <div class="behavior-stat-value">${insights.top_category || 'Technology'}</div>
              <div class="behavior-stat-label">Favorite Topic</div>
            </div>
          </div>
          <p style="margin-top: 15px; opacity: 0.9; font-size: 13px;">
            ${insights.tip || 'Keep reading to get more personalized insights!'}
          </p>
        </div>
      `;
      
      insightsContainer.classList.add('behavior-slide-up');
    }
  },

  // Create insights container
  createInsightsContainer() {
    const container = document.createElement('div');
    container.className = 'behavior-insights-container';
    
    // Insert after article content
    const articleContent = document.querySelector('#article-content, .article-body');
    if (articleContent) {
      articleContent.parentNode.insertBefore(container, articleContent.nextSibling);
    }
    
    return container;
  },

  // Setup auto-update for dashboard data
  setupAutoUpdate() {
    // Update dashboard data every 5 minutes
    this.updateInterval = setInterval(() => {
      this.loadDashboardData();
    }, 5 * 60 * 1000);
  },

  // Format time for display
  formatTime(seconds) {
    if (seconds < 60) return `${seconds}s`;
    if (seconds < 3600) return `${Math.floor(seconds / 60)}m`;
    
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    return `${hours}h ${minutes}m`;
  },

  // Check if current page is an article
  isArticlePage() {
    return window.location.pathname.includes('/article/') || 
           document.querySelector('#article-content, .article-body') !== null;
  },

  // Check if current page is profile
  isProfilePage() {
    return window.location.pathname.includes('/profile') ||
           document.querySelector('.profile-content, .user-profile') !== null;
  },

  // Check if user is authenticated
  isUserAuthenticated() {
    return document.querySelector('[data-user-authenticated="true"]') !== null ||
           document.querySelector('.profile-dropdown') !== null;
  },

  // Create personalized content recommendations
  createRecommendationWidget() {
    if (!this.dashboardData?.recommendations) return;

    const widget = document.createElement('div');
    widget.className = 'recommendation-widget behavior-insights';
    widget.innerHTML = `
      <h4>🎯 Recommended for You</h4>
      <div class="recommendation-list">
        ${this.dashboardData.recommendations.map(rec => `
          <div class="recommendation-item">
            <a href="${rec.url}" class="recommendation-link">
              <h5>${rec.title}</h5>
              <p>${rec.excerpt}</p>
              <small>${rec.category} • ${rec.read_time} min read</small>
            </a>
          </div>
        `).join('')}
      </div>
    `;

    // Insert widget appropriately based on page
    const sidebar = document.querySelector('.sidebar, .aside');
    if (sidebar) {
      sidebar.appendChild(widget);
    }
  },

  // Track dashboard interactions
  trackDashboardInteraction(type, data) {
    if (window.BehaviorTracker) {
      window.BehaviorTracker.sendTrackingData('dashboard_interaction', {
        interaction_type: type,
        ...data,
        timestamp: new Date().toISOString()
      });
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

  // Cleanup when navigating away
  cleanup() {
    if (this.updateInterval) {
      clearInterval(this.updateInterval);
    }
  }
};

// Initialize when DOM is ready
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => BehaviorDashboard.init());
} else {
  BehaviorDashboard.init();
}

// Cleanup on page unload
window.addEventListener('beforeunload', () => BehaviorDashboard.cleanup());

// Global exposure
window.BehaviorDashboard = BehaviorDashboard;