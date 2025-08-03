// Theme Management System
class ThemeManager {
  constructor() {
    this.currentTheme = this.getStoredTheme() || 'light';
    this.init();
  }

  init() {
    // Apply initial theme
    this.applyTheme(this.currentTheme);
    
    // Set up event listeners
    this.setupEventListeners();
    
    // Update icons based on current theme
    this.updateIcons();
  }

  getStoredTheme() {
    try {
      return localStorage.getItem('theme');
    } catch (e) {
      console.warn('localStorage not available, using default theme');
      return null;
    }
  }

  storeTheme(theme) {
    try {
      localStorage.setItem('theme', theme);
    } catch (e) {
      console.warn('localStorage not available, theme not persisted');
    }
  }

  applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    this.currentTheme = theme;
    this.storeTheme(theme);
    this.updateIcons();
  }

  toggleTheme() {
    const newTheme = this.currentTheme === 'light' ? 'dark' : 'light';
    this.applyTheme(newTheme);
  }

  updateIcons() {
    const desktopIcon = document.getElementById('theme-icon');
    const mobileIcon = document.getElementById('mobile-theme-icon');
    
    const iconPath = this.currentTheme === 'light' 
      ? '/static/icons/moon.svg' 
      : '/static/icons/sun.svg';
    
    if (desktopIcon) {
      desktopIcon.src = iconPath;
      desktopIcon.alt = this.currentTheme === 'light' ? 'Switch to dark mode' : 'Switch to light mode';
    }
    
    if (mobileIcon) {
      mobileIcon.src = iconPath;
      mobileIcon.alt = this.currentTheme === 'light' ? 'Switch to dark mode' : 'Switch to light mode';
    }
  }

  setupEventListeners() {
    // Desktop theme toggle
    const desktopToggle = document.getElementById('theme-toggle');
    if (desktopToggle) {
      desktopToggle.addEventListener('click', () => this.toggleTheme());
    }

    // Mobile theme toggle
    const mobileToggle = document.getElementById('mobile-theme-toggle');
    if (mobileToggle) {
      mobileToggle.addEventListener('click', () => this.toggleTheme());
    }

    // Listen for system theme changes
    if (window.matchMedia) {
      const mediaQuery = window.matchMedia('(prefers-color-scheme: dark)');
      mediaQuery.addListener((e) => {
        // Only auto-switch if user hasn't manually set a theme
        if (!this.getStoredTheme()) {
          this.applyTheme(e.matches ? 'dark' : 'light');
        }
      });
    }
  }
}

// Initialize theme manager when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
  window.themeManager = new ThemeManager();
});

// Export for potential external use
if (typeof module !== 'undefined' && module.exports) {
  module.exports = ThemeManager;
}