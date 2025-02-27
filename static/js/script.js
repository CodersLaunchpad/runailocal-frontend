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