# Behavior Tracking System

A comprehensive frontend behavior tracking system that provides deep insights into user reading patterns, preferences, and engagement. This system is GDPR-compliant and includes advanced privacy controls.

## 🚀 Features

### Core Tracking
- **Automatic Article View Tracking** - Tracks when users view articles with session management
- **Reading Session Management** - Comprehensive reading analytics including time, scroll depth, and completion
- **Search Query Tracking** - Monitors search behavior and result interactions
- **User Interaction Tracking** - Tracks likes, bookmarks, shares, and other engagements

### Advanced Analytics
- **Scroll Depth Analysis** - Real-time scroll tracking with throttling
- **Reading Speed Calculation** - Estimates words per minute and reading patterns  
- **Content Section Tracking** - Monitors which parts of articles users engage with most
- **Device-Specific Analytics** - Separate tracking for mobile, tablet, and desktop users

### Personalization
- **Smart Preferences** - Automatically infers user preferences from behavior
- **Content Recommendations** - Personalized article suggestions based on reading history
- **Category Learning** - Discovers preferred topics and content types
- **Reading Time Optimization** - Learns when users are most active

### Privacy & Compliance
- **GDPR Compliant** - Full consent management system
- **Granular Privacy Controls** - Users can control exactly what data is collected
- **Data Export/Deletion** - Right to data portability and erasure
- **Consent Versioning** - Tracks consent changes over time

## 📁 File Structure

```
static/
├── js/
│   ├── behavior-tracking.js      # Core tracking infrastructure
│   ├── article-tracking.js       # Article-specific tracking
│   ├── search-tracking.js        # Search behavior analytics
│   ├── user-preferences.js       # Preference management
│   ├── privacy-consent.js        # GDPR compliance system
│   ├── behavior-dashboard.js     # Analytics dashboard
│   └── behavior-testing.js       # Testing suite
└── css/
    └── behavior-tracking.css     # All styling for components
```

## 🔧 Setup & Installation

### 1. Include Scripts in Base Template

The system is already integrated into `templates/layout/base.html`:

```html
<!-- Behavior Tracking Scripts -->
<script src="{{ url_for('static', filename='js/privacy-consent.js') }}"></script>
<script src="{{ url_for('static', filename='js/behavior-tracking.js') }}"></script>
<script src="{{ url_for('static', filename='js/article-tracking.js') }}"></script>
<script src="{{ url_for('static', filename='js/search-tracking.js') }}"></script>
<script src="{{ url_for('static', filename='js/user-preferences.js') }}"></script>
<script src="{{ url_for('static', filename='js/behavior-dashboard.js') }}"></script>

<!-- CSS -->
<link href="{{ url_for('static', filename='css/behavior-tracking.css') }}" rel="stylesheet">
```

### 2. Backend API Endpoints Required

The frontend expects these API endpoints:

```
POST /api/behavior/track                    # General event tracking
POST /api/behavior/view/{article_id}        # Article view tracking
POST /api/behavior/reading-session/start    # Start reading session
PUT  /api/behavior/reading-session/{id}     # Update reading session
POST /api/behavior/scroll-tracking          # Scroll depth updates
POST /api/behavior/reading-time             # Reading time tracking
GET  /api/behavior/preferences              # Get user preferences
PUT  /api/behavior/preferences              # Update preferences
GET  /api/behavior/dashboard                # Analytics dashboard data
POST /api/privacy/consent                   # GDPR consent recording
POST /api/privacy/export-data               # Data export (GDPR)
DELETE /api/privacy/delete-data             # Data deletion (GDPR)
```

### 3. HTML Data Attributes

For automatic detection, add these attributes to your templates:

```html
<!-- Article pages -->
<article data-article-id="{{ article.id }}">
  <!-- Article content -->
</article>

<!-- User authentication status -->
<div data-user-authenticated="true" style="display:none;"></div>

<!-- Subscription tier -->
<div data-subscription-tier="{{ user.subscription_tier }}" style="display:none;"></div>
```

## 📊 Core Components

### BehaviorTracker (behavior-tracking.js)

The main tracking engine that coordinates all behavior collection.

```javascript
// Initialize tracking
BehaviorTracker.init();

// Track custom events
BehaviorTracker.sendTrackingData('custom_event', {
  action: 'button_click',
  element: 'newsletter_signup'
});

// Get current session info
const session = BehaviorTracker.currentReadingSession;
const readingTime = BehaviorTracker.getReadingTime();
const progress = BehaviorTracker.getReadingProgress();
```

### ArticleTracker (article-tracking.js)

Specialized tracking for article pages with detailed reading analytics.

```javascript
// Get article metadata
const metadata = ArticleTracker.getArticleMetadata();

// Manual article tracking
ArticleTracker.trackInteraction('highlight', {
  text: 'selected text',
  position: 42
});
```

### SearchTracker (search-tracking.js)

Comprehensive search behavior analytics.

```javascript
// Track search manually
SearchTracker.trackSearch('AI machine learning', 15); // query, results count

// Get search suggestions
const suggestions = SearchTracker.getSearchSuggestions('AI');

// Clear search context
SearchTracker.clearCurrentSearch();
```

### UserPreferences (user-preferences.js)

Smart preference management with automatic inference.

```javascript
// Get all preferences
const prefs = UserPreferences.getPreferences();

// Update preferences
UserPreferences.updatePreferences({
  preferredCategories: ['Technology', 'AI'],
  readingFrequency: 'daily'
});

// Show preference modal
UserPreferences.createPreferenceModal();

// Listen for changes
document.addEventListener('preferencesChanged', (e) => {
  console.log('Preferences updated:', e.detail.updates);
});
```

### PrivacyConsent (privacy-consent.js)

GDPR-compliant consent management system.

```javascript
// Check consent status
const status = PrivacyConsent.getConsentStatus();

// Check if tracking is allowed
const canTrack = PrivacyConsent.canTrack('behavior');

// Withdraw all consent
PrivacyConsent.withdrawConsent();

// Show consent modal
PrivacyConsent.showConsentModal();
```

### BehaviorDashboard (behavior-dashboard.js)

Visual analytics and insights dashboard.

```javascript
// Load dashboard data
BehaviorDashboard.loadDashboardData();

// Show personalized insights
BehaviorDashboard.showBehaviorInsights();

// Track dashboard interactions
BehaviorDashboard.trackDashboardInteraction('chart_click', {
  chart_type: 'reading_time'
});
```

## 🧪 Testing

### Running Tests

The system includes a comprehensive testing suite:

```javascript
// Run all tests (development mode only)
BehaviorTesting.runAllTests();

// Run specific test
BehaviorTesting.runTest('BehaviorTracker Initialization');

// Simulate user interactions for testing
BehaviorTesting.simulateScrolling();
BehaviorTesting.simulateSearch();
BehaviorTesting.simulateArticleInteraction();
```

### Debug Mode

Enable debug mode by adding `?debug=true` to any URL or running on localhost. This will:

- Show the test runner button
- Enable detailed console logging  
- Display additional debug information
- Add the testing interface

## 🎨 UI Components

### Privacy Consent Banner

Automatically appears for new users or when consent needs updating:

- Customizable consent options
- GDPR-compliant data collection descriptions
- Granular privacy controls
- Mobile-responsive design

### User Preferences Modal

Accessible via the floating settings button:

- Category preferences with visual chips
- Reading habits configuration  
- Notification preferences
- Privacy controls

### Reading Progress Indicator

Shows reading progress on article pages:

- Animated progress bar at top of page
- Reading time display (bottom right)
- Scroll percentage indicator
- Session activity tracking

### Behavior Analytics Dashboard

Displays personalized reading insights:

- Reading statistics
- Content preferences
- Engagement patterns
- Achievement tracking

## ⚙️ Configuration

### Tracking Configuration

Modify `BEHAVIOR_CONFIG` in `behavior-tracking.js`:

```javascript
const BEHAVIOR_CONFIG = {
  API_BASE_URL: '/api/behavior',     // API endpoint base
  SCROLL_THROTTLE: 100,              // Scroll event throttle (ms)
  READING_THROTTLE: 1000,            // Reading time throttle (ms)  
  BATCH_SIZE: 10,                    // Event batch size
  OFFLINE_RETRY_ATTEMPTS: 3,         // Retry attempts when offline
  SESSION_TIMEOUT: 30 * 60 * 1000,   // Session timeout (30 minutes)
  DEBOUNCE_DELAY: 300                // Debounce delay (ms)
};
```

### Privacy Settings

Configure privacy defaults in `privacy-consent.js`:

```javascript
const defaultConsent = {
  essential: true,        // Always required
  analytics: null,        // null = ask user
  marketing: null,        // null = ask user  
  personalization: null,  // null = ask user
  behaviorTracking: null  // null = ask user
};
```

### Preference Defaults

Set default user preferences in `user-preferences.js`:

```javascript
const defaultPreferences = {
  preferredCategories: [],
  contentLengthPreference: 'medium',
  readingFrequency: 'weekly',
  emailNotifications: true,
  trackReadingBehavior: true
  // ... more defaults
};
```

## 📡 Data Collection

### Automatic Collection

The system automatically tracks:

- **Page Views**: URL, referrer, device type, timestamp
- **Reading Sessions**: Start/end times, scroll depth, reading speed
- **Search Queries**: Query text, results count, filters used
- **User Interactions**: Likes, bookmarks, shares, comments
- **Navigation**: Link clicks, time on page, exit points

### Data Format

All tracking data follows this structure:

```javascript
{
  action_type: 'view',           // Event type
  data: {                        // Event-specific data
    article_id: 'abc123',
    session_id: 'session_xyz',
    device_type: 'desktop',
    timestamp: '2024-01-15T10:30:00Z'
  }
}
```

### Batching & Performance

- Events are batched to reduce API calls
- Offline support with automatic retry
- Throttled scroll and resize events
- Background processing to avoid blocking UI

## 🔒 Privacy & GDPR Compliance

### Consent Management

- **Granular Consent**: Users choose specific data types
- **Consent Versioning**: Track consent changes over time  
- **Easy Withdrawal**: One-click consent withdrawal
- **Audit Trail**: Complete consent history logging

### Data Rights

- **Right to Access**: Users can view all their data
- **Right to Export**: Download data in JSON format
- **Right to Delete**: Complete data erasure 
- **Right to Rectify**: Update incorrect data

### Data Minimization

- Only collect data with explicit consent
- Automatic data retention policies
- Anonymous tracking for non-authenticated users
- Pseudonymization of sensitive data

## 🚀 Performance Optimizations

### Client-Side

- **Throttling**: Prevents excessive event firing
- **Debouncing**: Groups rapid successive events  
- **Lazy Loading**: Components load on demand
- **Memory Management**: Automatic cleanup of old data
- **Offline Queue**: Events cached when offline

### Network

- **Request Batching**: Multiple events in single request
- **Compression**: Gzipped payloads where supported
- **Retry Logic**: Exponential backoff for failed requests
- **Circuit Breaker**: Prevents cascading failures

## 📈 Analytics Insights

### Reading Behavior

- Average reading time per article
- Completion rates by content length  
- Most engaged content sections
- Reading speed patterns
- Device-specific behavior differences

### Content Performance  

- Most popular articles and categories
- Content engagement metrics
- Search query trends
- User journey analysis
- Conversion funnel tracking

### Personalization Data

- Individual preference profiles
- Content recommendation accuracy
- A/B test performance
- User segmentation data
- Predictive behavior models

## 🛠️ Troubleshooting

### Common Issues

**Tracking Not Working**
- Check browser console for errors
- Verify API endpoints are responding
- Ensure user consent is properly given
- Check network connectivity

**Performance Issues**  
- Review throttling configuration
- Check event queue size limits
- Monitor memory usage
- Verify cleanup functions are running

**Privacy Consent Problems**
- Clear localStorage and test fresh
- Check consent modal appears correctly
- Verify consent data is saving
- Test consent withdrawal flow

### Debug Information

Enable debug mode to see:
- Detailed event logging
- API request/response data
- Consent status information
- Performance metrics
- Test runner results

### Browser Compatibility

**Supported Browsers:**
- Chrome 90+
- Firefox 88+  
- Safari 14+
- Edge 90+

**Required APIs:**
- IntersectionObserver (with polyfill fallback)
- LocalStorage
- Fetch API
- WebFont API (optional)

## 🔄 Updates & Maintenance

### Version Control

Track consent version numbers when making changes:

```javascript
consentVersion: '1.1', // Update when privacy policy changes
```

### Data Migration

When updating data structures:

1. Create migration functions
2. Test with existing user data
3. Provide fallback for old formats
4. Update consent version if needed

### Performance Monitoring

Monitor these metrics:

- Event processing time
- API response times  
- Memory usage growth
- Error rates
- User opt-out rates

## 📞 Support

For issues or questions:

1. Check the browser console for error messages
2. Test in debug mode (`?debug=true`)
3. Run the test suite (`BehaviorTesting.runAllTests()`)
4. Review the API endpoint responses
5. Check GDPR consent status

---

*This behavior tracking system provides comprehensive user analytics while maintaining strict privacy standards and GDPR compliance. All tracking is consensual and transparent to users.*