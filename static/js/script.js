// Place in static/js/script.js

document.addEventListener('DOMContentLoaded', function() {
    // Search functionality
    const searchInput = document.getElementById('searchInput');
    const searchButton = document.getElementById('searchButton');
    
    if (searchInput && searchButton) {
        // Search on button click
        searchButton.addEventListener('click', performSearch);
        
        // Search on Enter key
        searchInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                performSearch();
            }
        });
    }
    
    // Bookmark toggle functionality
    const bookmarkButtons = document.querySelectorAll('.bookmark-btn');
    bookmarkButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            const icon = this.querySelector('i');
            if (icon.classList.contains('far')) {
                icon.classList.replace('far', 'fas');
                showToast('Article bookmarked successfully!');
            } else {
                icon.classList.replace('fas', 'far');
                showToast('Article removed from bookmarks.');
            }
        });
    });
    
    // Create toast container if it doesn't exist
    if (!document.getElementById('toastContainer')) {
        const toastContainer = document.createElement('div');
        toastContainer.id = 'toastContainer';
        toastContainer.className = 'toast-container position-fixed bottom-0 end-0 p-3';
        document.body.appendChild(toastContainer);
    }
});

// Perform search
function performSearch() {
    const query = document.getElementById('searchInput').value.trim();
    if (query.length === 0) return;
    
    // Send search request to the backend
    fetch(`/search?query=${encodeURIComponent(query)}`)
        .then(response => response.json())
        .then(data => {
            if (data.length === 0) {
                showToast('No results found. Try a different search term.');
            } else {
                // In a real app, you would display results on the page
                // For now, we'll just redirect to a simulated search results page
                window.location.href = `/category/All?search=${encodeURIComponent(query)}`;
            }
        })
        .catch(error => {
            console.error('Search error:', error);
            showToast('An error occurred while searching. Please try again.');
        });
}

// Show toast notification
function showToast(message) {
    const toastContainer = document.getElementById('toastContainer');
    
    const toastElement = document.createElement('div');
    toastElement.className = 'toast show';
    toastElement.role = 'alert';
    toastElement.setAttribute('aria-live', 'assertive');
    toastElement.setAttribute('aria-atomic', 'true');
    
    toastElement.innerHTML = `
        <div class="toast-header">
            <strong class="me-auto">AI News</strong>
            <button type="button" class="btn-close" data-bs-dismiss="toast" aria-label="Close"></button>
        </div>
        <div class="toast-body">
            ${message}
        </div>
    `;
    
    toastContainer.appendChild(toastElement);
    
    // Auto-remove after 3 seconds
    setTimeout(() => {
        toastElement.classList.remove('show');
        setTimeout(() => {
            toastContainer.removeChild(toastElement);
        }, 300);
    }, 3000);
}

//toggle button disable/enable state (to prevent multiple fetch requests being sent whilst user is waiting)
/*
HOW TO USE:
    // To disable a button:
    const loginButton = document.getElementById('login-button');
    toggleButtonState(loginButton, true, 'Logging in...');

    // To re-enable it:
    toggleButtonState(loginButton, false);
*/
function toggleButtonState(button, isDisabled, loadingText = null) {
    const originalText = button.value;
    
    if (isDisabled) {
      button.disabled = true;
      if (loadingText) {
        // Store the original text as a data attribute if it's not already there
        if (!button.dataset.originalText) {
          button.dataset.originalText = originalText;
        }
        button.value = loadingText;
      }
    } else {
      button.disabled = false;
      // Restore original text if it was changed
      if (button.dataset.originalText) {
        button.value = button.dataset.originalText;
        // Clean up the data attribute
        delete button.dataset.originalText;
      }
    }
  }

  // Global lazy loading implementation
function initLazyLoading() {
    // Get all lazy images (exclude LCP images and any images with loading='eager')
    const lazyImages = document.querySelectorAll('img[data-src]:not(.featured-post-bg):not([fetchpriority="high"]):not(.lcp-element):not([loading="eager"])');
    
    // Initialize Intersection Observer
    if ('IntersectionObserver' in window) {
      const imageObserver = new IntersectionObserver(function(entries, observer) {
        entries.forEach(function(entry) {
          if (entry.isIntersecting) {
            const img = entry.target;
            if (img.dataset.src) {
              img.src = img.dataset.src;
              img.classList.add('loaded');
              imageObserver.unobserve(img);
            }
          }
        });
      }, {
        rootMargin: '100px 0px',
        threshold: 0.01
      });
      
      lazyImages.forEach(function(img) {
        imageObserver.observe(img);
      });
    } else {
      // Fallback for browsers that don't support Intersection Observer
      lazyImages.forEach(function(img) {
        if (img.dataset.src) {
          img.src = img.dataset.src;
          img.classList.add('loaded');
        }
      });
    }
    
    // Process images in article content - exclude LCP, important images, and eager loading images
    const contentImages = document.querySelectorAll('img:not([loading]):not(.featured-post-bg):not([fetchpriority="high"]):not(.lcp-element)');
    contentImages.forEach(function(img) {
      // Check again to make sure we're not overriding an eager loading image
      if (img.getAttribute('loading') !== 'eager') {
        img.setAttribute('loading', 'lazy');
      }
    });
    
    // Immediately load priority images (LCP, fetchpriority="high", and loading="eager")
    const priorityImages = document.querySelectorAll('.featured-post-bg, img[fetchpriority="high"], .lcp-element, img[loading="eager"]');
    priorityImages.forEach(function(img) {
      if (img.dataset.src) {
        img.src = img.dataset.src;
        img.removeAttribute('data-src');
      }
      img.setAttribute('loading', 'eager');
    });
    
    // Hide content placeholders after a delay
    const contentPlaceholders = document.querySelectorAll('.content-placeholder');
    if (contentPlaceholders.length > 0) {
      setTimeout(function() {
        contentPlaceholders.forEach(placeholder => {
          placeholder.style.display = 'none';
        });
      }, 800);
    }
  }
  
  // Call on DOM ready
  document.addEventListener('DOMContentLoaded', function() {
    initLazyLoading();
  });