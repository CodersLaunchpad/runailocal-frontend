/**
 * Privacy Consent Manager
 * Handles GDPR compliance, user consent, and privacy controls
 */

const PrivacyConsent = {
  consentData: {
    essential: true, // Always true, cannot be disabled
    analytics: null, // null = not decided, true/false = user choice
    marketing: null,
    personalization: null,
    behaviorTracking: null
  },
  consentGiven: false,
  consentVersion: '1.0',
  consentTimestamp: null,

  // Initialize privacy consent system
  init() {
    this.loadStoredConsent();
    this.checkConsentRequired();
    this.setupPrivacyControls();
    this.integrateWithTracking();
    console.log('Privacy Consent Manager initialized');
  },

  // Load stored consent preferences
  loadStoredConsent() {
    try {
      const stored = localStorage.getItem('privacyConsent');
      if (stored) {
        const data = JSON.parse(stored);
        this.consentData = { ...this.consentData, ...data.consent };
        this.consentVersion = data.version || this.consentVersion;
        this.consentTimestamp = data.timestamp;
        this.consentGiven = data.given || false;
      }
    } catch (error) {
      console.warn('Could not load stored consent:', error);
    }
  },

  // Save consent preferences
  saveConsent() {
    const consentRecord = {
      consent: this.consentData,
      version: this.consentVersion,
      timestamp: new Date().toISOString(),
      given: this.consentGiven,
      userAgent: navigator.userAgent,
      ipHash: null // Would be set by backend for compliance
    };

    try {
      localStorage.setItem('privacyConsent', JSON.stringify(consentRecord));
    } catch (error) {
      console.warn('Could not save consent:', error);
    }

    // Send to backend for compliance record
    this.sendConsentToServer(consentRecord);
  },

  // Send consent record to server
  async sendConsentToServer(consentRecord) {
    try {
      await fetch('/api/privacy/consent', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(consentRecord),
        credentials: 'include'
      });
    } catch (error) {
      console.warn('Could not send consent to server:', error);
    }
  },

  // Check if consent banner should be shown
  checkConsentRequired() {
    // Show consent if no previous consent given or version changed
    if (!this.consentGiven || this.needsConsentUpdate()) {
      this.showConsentBanner();
    } else {
      this.applyConsentPreferences();
    }
  },

  // Check if consent needs to be updated (new version, expired, etc.)
  needsConsentUpdate() {
    if (!this.consentTimestamp) return true;
    
    // Check if consent is older than 1 year
    const consentAge = Date.now() - new Date(this.consentTimestamp).getTime();
    const oneYear = 365 * 24 * 60 * 60 * 1000;
    
    return consentAge > oneYear;
  },

  // Show consent banner
  showConsentBanner() {
    // Check if banner already exists
    if (document.querySelector('.privacy-consent-banner')) return;

    const banner = document.createElement('div');
    banner.className = 'privacy-consent-banner';
    banner.innerHTML = this.getConsentBannerHTML();
    
    document.body.appendChild(banner);
    
    // Setup banner interactions
    this.setupConsentBannerInteractions(banner);
    
    // Animate in
    setTimeout(() => banner.classList.add('visible'), 100);
  },

  // Get consent banner HTML
  getConsentBannerHTML() {
    return `
      <div class="consent-banner-content">
        <div class="consent-banner-text">
          <h3>🍪 Your Privacy Matters</h3>
          <p>We use cookies and similar technologies to enhance your reading experience, provide personalized content, and analyze our traffic. You can choose which types of data collection you're comfortable with.</p>
        </div>
        
        <div class="consent-banner-actions">
          <button class="consent-btn consent-btn-customize" data-action="customize">
            Customize Settings
          </button>
          <button class="consent-btn consent-btn-accept-all" data-action="accept-all">
            Accept All
          </button>
          <button class="consent-btn consent-btn-essential" data-action="essential-only">
            Essential Only
          </button>
        </div>
      </div>
      
      <div class="consent-banner-details">
        <a href="/privacy-policy" target="_blank">Privacy Policy</a>
        <span class="consent-separator">•</span>
        <a href="/cookie-policy" target="_blank">Cookie Policy</a>
        <span class="consent-separator">•</span>
        <button class="consent-link-btn" data-action="manage-consent">Manage Preferences</button>
      </div>
    `;
  },

  // Setup consent banner interactions
  setupConsentBannerInteractions(banner) {
    banner.addEventListener('click', (e) => {
      const action = e.target.dataset.action;
      
      switch (action) {
        case 'accept-all':
          this.acceptAllConsent();
          this.removeConsentBanner(banner);
          break;
          
        case 'essential-only':
          this.acceptEssentialOnly();
          this.removeConsentBanner(banner);
          break;
          
        case 'customize':
        case 'manage-consent':
          this.showConsentModal();
          break;
      }
    });
  },

  // Accept all consent options
  acceptAllConsent() {
    this.consentData = {
      essential: true,
      analytics: true,
      marketing: true,
      personalization: true,
      behaviorTracking: true
    };
    
    this.consentGiven = true;
    this.consentTimestamp = new Date().toISOString();
    this.saveConsent();
    this.applyConsentPreferences();
    
    this.trackConsentEvent('consent_accepted_all');
  },

  // Accept only essential cookies
  acceptEssentialOnly() {
    this.consentData = {
      essential: true,
      analytics: false,
      marketing: false,
      personalization: false,
      behaviorTracking: false
    };
    
    this.consentGiven = true;
    this.consentTimestamp = new Date().toISOString();
    this.saveConsent();
    this.applyConsentPreferences();
    
    this.trackConsentEvent('consent_essential_only');
  },

  // Show detailed consent modal
  showConsentModal() {
    const modal = document.createElement('div');
    modal.className = 'privacy-consent-modal';
    modal.innerHTML = this.getConsentModalHTML();
    
    document.body.appendChild(modal);
    this.setupConsentModalInteractions(modal);
    
    modal.classList.add('behavior-fade-in');
  },

  // Get consent modal HTML
  getConsentModalHTML() {
    return `
      <div class="consent-modal-backdrop"></div>
      <div class="consent-modal-content">
        <span class="consent-modal-close">&times;</span>
        
        <div class="consent-modal-header">
          <h2>Privacy Preferences</h2>
          <p>Control how your data is used to personalize your experience. You can change these settings at any time.</p>
        </div>
        
        <div class="consent-modal-body">
          <div class="consent-category">
            <div class="consent-category-header">
              <div class="consent-category-info">
                <h3>Essential Cookies</h3>
                <p>Required for basic site functionality and security. These cannot be disabled.</p>
              </div>
              <div class="consent-toggle-container">
                <input type="checkbox" class="consent-toggle" checked disabled>
                <label>Always Active</label>
              </div>
            </div>
          </div>
          
          <div class="consent-category">
            <div class="consent-category-header">
              <div class="consent-category-info">
                <h3>Analytics & Performance</h3>
                <p>Help us understand how you use our site to improve performance and user experience.</p>
                <div class="consent-category-details">
                  <strong>What we collect:</strong> Page views, time spent reading, device information, referrer data
                </div>
              </div>
              <div class="consent-toggle-container">
                <input type="checkbox" class="consent-toggle" id="analytics-consent" 
                       ${this.consentData.analytics ? 'checked' : ''}>
                <label for="analytics-consent">Enable</label>
              </div>
            </div>
          </div>
          
          <div class="consent-category">
            <div class="consent-category-header">
              <div class="consent-category-info">
                <h3>Personalization</h3>
                <p>Personalize content recommendations and remember your preferences.</p>
                <div class="consent-category-details">
                  <strong>What we collect:</strong> Reading preferences, liked articles, bookmarks, search history
                </div>
              </div>
              <div class="consent-toggle-container">
                <input type="checkbox" class="consent-toggle" id="personalization-consent"
                       ${this.consentData.personalization ? 'checked' : ''}>
                <label for="personalization-consent">Enable</label>
              </div>
            </div>
          </div>
          
          <div class="consent-category">
            <div class="consent-category-header">
              <div class="consent-category-info">
                <h3>Behavior Tracking</h3>
                <p>Track detailed reading behavior for advanced personalization and insights.</p>
                <div class="consent-category-details">
                  <strong>What we collect:</strong> Scroll patterns, reading speed, time spent on sections, interaction data
                </div>
              </div>
              <div class="consent-toggle-container">
                <input type="checkbox" class="consent-toggle" id="behavior-consent"
                       ${this.consentData.behaviorTracking ? 'checked' : ''}>
                <label for="behavior-consent">Enable</label>
              </div>
            </div>
          </div>
          
          <div class="consent-category">
            <div class="consent-category-header">
              <div class="consent-category-info">
                <h3>Marketing & Communications</h3>
                <p>Receive newsletter updates and personalized marketing communications.</p>
                <div class="consent-category-details">
                  <strong>What we collect:</strong> Email preferences, communication history, engagement metrics
                </div>
              </div>
              <div class="consent-toggle-container">
                <input type="checkbox" class="consent-toggle" id="marketing-consent"
                       ${this.consentData.marketing ? 'checked' : ''}>
                <label for="marketing-consent">Enable</label>
              </div>
            </div>
          </div>
        </div>
        
        <div class="consent-modal-footer">
          <button class="consent-btn consent-btn-secondary" data-action="cancel">
            Cancel
          </button>
          <button class="consent-btn consent-btn-primary" data-action="save">
            Save Preferences
          </button>
        </div>
      </div>
    `;
  },

  // Setup consent modal interactions
  setupConsentModalInteractions(modal) {
    // Close button
    const closeBtn = modal.querySelector('.consent-modal-close');
    closeBtn.addEventListener('click', () => modal.remove());

    // Backdrop click
    const backdrop = modal.querySelector('.consent-modal-backdrop');
    backdrop.addEventListener('click', () => modal.remove());

    // Action buttons
    modal.addEventListener('click', (e) => {
      const action = e.target.dataset.action;
      
      if (action === 'cancel') {
        modal.remove();
      } else if (action === 'save') {
        this.saveModalConsent(modal);
        modal.remove();
      }
    });
  },

  // Save consent from modal
  saveModalConsent(modal) {
    const analytics = modal.querySelector('#analytics-consent').checked;
    const personalization = modal.querySelector('#personalization-consent').checked;
    const behaviorTracking = modal.querySelector('#behavior-consent').checked;
    const marketing = modal.querySelector('#marketing-consent').checked;

    this.consentData = {
      essential: true,
      analytics,
      personalization,
      behaviorTracking,
      marketing
    };

    this.consentGiven = true;
    this.consentTimestamp = new Date().toISOString();
    this.saveConsent();
    this.applyConsentPreferences();

    // Remove consent banner if visible
    const banner = document.querySelector('.privacy-consent-banner');
    if (banner) {
      this.removeConsentBanner(banner);
    }

    this.trackConsentEvent('consent_customized', this.consentData);
    
    // Show confirmation
    this.showConsentConfirmation();
  },

  // Remove consent banner
  removeConsentBanner(banner) {
    banner.classList.add('consent-banner-hiding');
    setTimeout(() => banner.remove(), 300);
  },

  // Show consent confirmation
  showConsentConfirmation() {
    const notification = document.createElement('div');
    notification.className = 'consent-notification';
    notification.innerHTML = `
      <div class="consent-notification-content">
        <span class="consent-notification-icon">✓</span>
        <span>Privacy preferences saved successfully</span>
      </div>
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
      notification.classList.add('visible');
    }, 100);
    
    setTimeout(() => {
      notification.classList.remove('visible');
      setTimeout(() => notification.remove(), 300);
    }, 3000);
  },

  // Apply consent preferences to tracking systems
  applyConsentPreferences() {
    // Configure behavior tracker based on consent
    if (window.BehaviorTracker) {
      window.BehaviorTracker.consentSettings = {
        canTrack: this.consentData.behaviorTracking || false,
        canPersonalize: this.consentData.personalization || false,
        canAnalyze: this.consentData.analytics || false
      };

      // Disable tracking if no consent
      if (!this.consentData.behaviorTracking) {
        window.BehaviorTracker.endCurrentReadingSession();
        window.BehaviorTracker.eventQueue = [];
      }
    }

    // Configure user preferences based on consent
    if (window.UserPreferences) {
      const trackingPref = this.consentData.behaviorTracking;
      window.UserPreferences.updatePreferences({
        trackReadingBehavior: trackingPref
      });
    }

    // Disable/enable Google Analytics or other third-party trackers
    this.configureThirdPartyTrackers();
  },

  // Configure third-party tracking services
  configureThirdPartyTrackers() {
    // Google Analytics
    if (typeof gtag !== 'undefined') {
      gtag('consent', 'update', {
        'analytics_storage': this.consentData.analytics ? 'granted' : 'denied',
        'ad_storage': this.consentData.marketing ? 'granted' : 'denied',
        'personalization_storage': this.consentData.personalization ? 'granted' : 'denied'
      });
    }

    // Google Tag Manager
    if (window.dataLayer) {
      window.dataLayer.push({
        event: 'consent_update',
        analytics_consent: this.consentData.analytics,
        marketing_consent: this.consentData.marketing,
        personalization_consent: this.consentData.personalization
      });
    }
  },

  // Setup privacy controls throughout the application
  setupPrivacyControls() {
    this.addPrivacyControlsToSettings();
    this.addDataExportControls();
    this.addDataDeletionControls();
  },

  // Add privacy controls to user settings
  addPrivacyControlsToSettings() {
    // This would integrate with the user settings page
    // to allow users to manage their privacy preferences
  },

  // Add data export functionality (GDPR compliance)
  addDataExportControls() {
    const exportBtn = document.querySelector('.export-data-btn');
    if (exportBtn) {
      exportBtn.addEventListener('click', () => {
        this.initiateDataExport();
      });
    }
  },

  // Add data deletion controls (GDPR right to be forgotten)
  addDataDeletionControls() {
    const deleteBtn = document.querySelector('.delete-data-btn');
    if (deleteBtn) {
      deleteBtn.addEventListener('click', () => {
        this.showDataDeletionModal();
      });
    }
  },

  // Initiate data export
  async initiateDataExport() {
    try {
      const response = await fetch('/api/privacy/export-data', {
        method: 'POST',
        credentials: 'include'
      });

      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'my-data-export.json';
        a.click();
        window.URL.revokeObjectURL(url);
      }
    } catch (error) {
      console.error('Data export failed:', error);
    }
  },

  // Show data deletion confirmation modal
  showDataDeletionModal() {
    const modal = document.createElement('div');
    modal.className = 'data-deletion-modal';
    modal.innerHTML = `
      <div class="modal-backdrop"></div>
      <div class="modal-content">
        <h2>Delete All Data</h2>
        <p>This will permanently delete all your data including:</p>
        <ul>
          <li>Reading history and preferences</li>
          <li>Bookmarks and saved articles</li>
          <li>Account information</li>
          <li>All tracking and behavior data</li>
        </ul>
        <p><strong>This action cannot be undone.</strong></p>
        <div class="modal-actions">
          <button class="btn-secondary" onclick="this.closest('.data-deletion-modal').remove()">
            Cancel
          </button>
          <button class="btn-danger" onclick="PrivacyConsent.confirmDataDeletion()">
            Delete All Data
          </button>
        </div>
      </div>
    `;
    
    document.body.appendChild(modal);
  },

  // Confirm and execute data deletion
  async confirmDataDeletion() {
    if (confirm('Are you absolutely sure? This will delete ALL your data and cannot be undone.')) {
      try {
        const response = await fetch('/api/privacy/delete-data', {
          method: 'DELETE',
          credentials: 'include'
        });

        if (response.ok) {
          // Clear local storage
          localStorage.clear();
          sessionStorage.clear();
          
          // Redirect to goodbye page
          window.location.href = '/data-deleted';
        }
      } catch (error) {
        console.error('Data deletion failed:', error);
        alert('Data deletion failed. Please contact support.');
      }
    }
  },

  // Integrate with existing tracking systems
  integrateWithTracking() {
    // Override tracking functions to check consent first
    this.wrapTrackingFunctions();
  },

  // Wrap tracking functions to respect consent
  wrapTrackingFunctions() {
    // Wrap BehaviorTracker methods
    if (window.BehaviorTracker) {
      const originalTrack = window.BehaviorTracker.sendTrackingData;
      window.BehaviorTracker.sendTrackingData = (type, data) => {
        if (this.canTrack(type)) {
          return originalTrack.call(window.BehaviorTracker, type, data);
        }
      };
    }
  },

  // Check if tracking is allowed for specific type
  canTrack(trackingType) {
    switch (trackingType) {
      case 'view':
      case 'interaction':
        return this.consentData.analytics;
      
      case 'behavior':
      case 'reading_session':
      case 'scroll_tracking':
        return this.consentData.behaviorTracking;
      
      case 'search':
        return this.consentData.analytics;
      
      case 'user_preference':
        return this.consentData.personalization;
      
      default:
        return this.consentData.analytics;
    }
  },

  // Track consent-related events
  trackConsentEvent(eventType, data = {}) {
    // Only track if basic analytics consent is given
    if (this.consentData.analytics) {
      fetch('/api/privacy/consent-event', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          event_type: eventType,
          ...data,
          timestamp: new Date().toISOString()
        }),
        credentials: 'include'
      }).catch(error => {
        console.warn('Failed to track consent event:', error);
      });
    }
  },

  // Get current consent status
  getConsentStatus() {
    return {
      given: this.consentGiven,
      data: { ...this.consentData },
      timestamp: this.consentTimestamp,
      version: this.consentVersion
    };
  },

  // Withdraw consent (GDPR right)
  withdrawConsent() {
    this.consentData = {
      essential: true,
      analytics: false,
      marketing: false,
      personalization: false,
      behaviorTracking: false
    };
    
    this.saveConsent();
    this.applyConsentPreferences();
    this.trackConsentEvent('consent_withdrawn');
    
    // Show confirmation
    alert('All consent has been withdrawn. Only essential cookies will be used.');
  }
};

// Initialize when DOM is ready
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => PrivacyConsent.init());
} else {
  PrivacyConsent.init();
}

// Global exposure
window.PrivacyConsent = PrivacyConsent;