// dropdown.js - Handle profile dropdown toggle functionality

document.addEventListener('DOMContentLoaded', function() {
    // Get the dropdown toggle and dropdown list elements
    const dropdownToggle = document.querySelector('.profile-toggle');
    const dropdownList = document.querySelector('.profile-dropdown');
    
    if (dropdownToggle && dropdownList) {
      // Add click event listener to toggle the dropdown
      dropdownToggle.addEventListener('click', function(e) {
        e.preventDefault();
        
        // Toggle the 'w--open' class on both elements
        dropdownToggle.classList.toggle('w--open');
        dropdownList.classList.toggle('w--open');
        
        // Update aria-expanded attribute for accessibility
        const isExpanded = dropdownList.classList.contains('w--open');
        dropdownToggle.setAttribute('aria-expanded', isExpanded);
      });
      
      // Close dropdown when clicking outside
      document.addEventListener('click', function(e) {
        if (!dropdownToggle.contains(e.target) && !dropdownList.contains(e.target)) {
          dropdownToggle.classList.remove('w--open');
          dropdownList.classList.remove('w--open');
          dropdownToggle.setAttribute('aria-expanded', 'false');
        }
      });
      
      // Add keyboard accessibility
      dropdownToggle.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          dropdownToggle.click();
        }
      });
    }
  });