/**
 * Initialize pagination for admin tables
 * @param {Object} options Configuration options for pagination
 * @param {string} options.containerId The ID of the table container
 * @param {string} options.tableSelector Selector for the table
 * @param {number} options.itemsPerPage Number of items per page
 * @param {Array} options.items Array of items/rows to paginate
 * @param {function} options.renderRow Function to render a row
 */
function initPagination(options) {
    const {
      containerId,
      tableSelector,
      itemsPerPage = 10,
      items = [],
      renderRow,
      searchFields = [],
    } = options;
  
    // Store the original items for filtering
    const container = document.getElementById(containerId);
    if (!container) return;
  
    // Store pagination state in a data attribute
    container.dataset.currentPage = "1";
    container.dataset.itemsPerPage = itemsPerPage.toString();
    container.dataset.totalItems = items.length.toString();
  
    // Store items in window object with unique key for this container
    window[`paginationItems_${containerId}`] = [...items];
    
    // Also store the render function in the window object
    window[`renderRowFunc_${containerId}`] = renderRow;
  
    // Find the table body
    const tableBody = container.querySelector(`${tableSelector} tbody`);
    if (!tableBody) return;
  
    // Render the initial page
    renderPage(containerId);
  
    // Initialize search functionality if search fields are provided
    if (searchFields.length > 0) {
      const searchInput = container.querySelector(".admin-search input");
      if (searchInput) {
        searchInput.addEventListener("input", function () {
          searchItems(containerId, this.value, searchFields);
        });
      }
    }
  }
  
  /**
   * Change page for a specific table
   * @param {string} containerId ID of the container
   * @param {number} page Page number to show
   */
  function changePage(containerId, page) {
    const container = document.getElementById(containerId);
    if (!container) return;
  
    // Get current pagination state
    const itemsPerPage = parseInt(container.dataset.itemsPerPage || "10");
    const items = window[`paginationItems_${containerId}`] || [];
    const totalPages = Math.ceil(items.length / itemsPerPage);
  
    // Validate page number
    if (page < 1) page = 1;
    if (page > totalPages) page = totalPages;
  
    // Update current page
    container.dataset.currentPage = page.toString();
  
    // Render the new page
    renderPage(containerId);
  
    // Update pagination UI
    updatePaginationUI(containerId, page, totalPages);
  }
  
  /**
   * Render the current page of items
   * @param {string} containerId ID of the container
   */
  function renderPage(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;
  
    // Get current pagination state
    const currentPage = parseInt(container.dataset.currentPage || "1");
    const itemsPerPage = parseInt(container.dataset.itemsPerPage || "10");
    const items = window[`paginationItems_${containerId}`] || [];
    
    // Get the render function
    const renderRow = window[`renderRowFunc_${containerId}`];
  
    // Get table body
    const tableBody = container.querySelector("table tbody");
    if (!tableBody) return;
  
    // Calculate start and end indices
    const startIndex = (currentPage - 1) * itemsPerPage;
    const endIndex = Math.min(startIndex + itemsPerPage, items.length);
  
    // Clear current table content
    tableBody.innerHTML = "";
  
    // Display no results message if no items
    if (items.length === 0) {
      const noResultsRow = document.createElement("tr");
      noResultsRow.innerHTML = `<td colspan="100%" class="no-results">No results found</td>`;
      tableBody.appendChild(noResultsRow);
      return;
    }
  
    // Add items for the current page
    for (let i = startIndex; i < endIndex; i++) {
      const item = items[i];
      const rowHTML = typeof renderRow === "function"
        ? renderRow(item, i)
        : `<tr><td colspan="100%">Item ${i + 1}</td></tr>`;
  
      // Create a temporary element to convert HTML string to DOM nodes
      const temp = document.createElement("template");
      temp.innerHTML = rowHTML.trim();
  
      // Append the new row
      tableBody.appendChild(temp.content.firstChild);
    }
  
    // Update the pagination info text
    updatePaginationInfo(containerId, currentPage, itemsPerPage, items.length);
  }
  
  /**
   * Update pagination UI elements
   * @param {string} containerId ID of the container
   * @param {number} currentPage Current page number
   * @param {number} totalPages Total number of pages
   */
  function updatePaginationUI(containerId, currentPage, totalPages) {
    const container = document.getElementById(containerId);
    if (!container) return;
  
    const paginationContainer = container.querySelector(
      ".pagination-container"
    );
    if (!paginationContainer) return;
  
    // Update prev/next buttons
    const prevButton = paginationContainer.querySelector(
      ".pagination-arrow.prev"
    );
    const nextButton = paginationContainer.querySelector(
      ".pagination-arrow.next"
    );
  
    if (prevButton) {
      prevButton.style.opacity = currentPage <= 1 ? "0.5" : "1";
      prevButton.style.pointerEvents = currentPage <= 1 ? "none" : "auto";
    }
  
    if (nextButton) {
      nextButton.style.opacity = currentPage >= totalPages ? "0.5" : "1";
      nextButton.style.pointerEvents =
        currentPage >= totalPages ? "none" : "auto";
    }
  
    // Update page numbers
    const pageNumbers =
      paginationContainer.querySelectorAll(".pagination-number");
    pageNumbers.forEach((numBtn) => {
      const pageNum = parseInt(numBtn.textContent);
      numBtn.classList.toggle("active", pageNum === currentPage);
    });
  }
  
  /**
   * Update pagination info text
   * @param {string} containerId ID of the container
   * @param {number} currentPage Current page number
   * @param {number} itemsPerPage Items per page
   * @param {number} totalItems Total number of items
   */
  function updatePaginationInfo(
    containerId,
    currentPage,
    itemsPerPage,
    totalItems
  ) {
    const container = document.getElementById(containerId);
    if (!container) return;
  
    const paginationContainer = container.querySelector(
      ".pagination-container"
    );
    if (!paginationContainer) return;
  
    const startRange =
      totalItems === 0 ? 0 : (currentPage - 1) * itemsPerPage + 1;
    const endRange = Math.min(currentPage * itemsPerPage, totalItems);
  
    const startElem = paginationContainer.querySelector(".current-range-start");
    const endElem = paginationContainer.querySelector(".current-range-end");
    const totalElem = paginationContainer.querySelector(".total-items");
  
    if (startElem) startElem.textContent = startRange;
    if (endElem) endElem.textContent = endRange;
    if (totalElem) totalElem.textContent = totalItems;
  }
  
  /**
   * Search/filter items
   * @param {string} containerId ID of the container
   * @param {string} query Search query
   * @param {Array} searchFields Fields to search in
   */
  function searchItems(containerId, query, searchFields) {
    const container = document.getElementById(containerId);
    if (!container) return;
  
    // Get original items
    const originalItemsKey = `originalPaginationItems_${containerId}`;
    if (!window[originalItemsKey]) {
      window[originalItemsKey] = [...window[`paginationItems_${containerId}`]];
    }
  
    const originalItems = window[originalItemsKey];
    query = query.toLowerCase().trim();
  
    if (!query) {
      // Reset to original list if query is empty
      window[`paginationItems_${containerId}`] = [...originalItems];
    } else {
      // Filter items
      window[`paginationItems_${containerId}`] = originalItems.filter(
        (item) => {
          return searchFields.some((field) => {
            const fieldValue = getNestedProperty(item, field);
            if (typeof fieldValue === "string") {
              return fieldValue.toLowerCase().includes(query);
            }
            return false;
          });
        }
      );
    }
  
    // Reset to first page and re-render
    container.dataset.currentPage = "1";
    renderPage(containerId);
  
    // Update pagination UI
    const itemsPerPage = parseInt(container.dataset.itemsPerPage || "10");
    const totalPages = Math.ceil(
      window[`paginationItems_${containerId}`].length / itemsPerPage
    );
    updatePaginationUI(containerId, 1, totalPages);
  }
  
  /**
   * Helper function to safely get nested properties
   * @param {Object} obj Object to get property from
   * @param {string} path Property path (e.g. "user.name")
   * @returns {*} Property value or undefined
   */
  function getNestedProperty(obj, path) {
    return path.split(".").reduce((prev, curr) => {
      return prev && prev[curr] !== undefined ? prev[curr] : undefined;
    }, obj);
  }
  