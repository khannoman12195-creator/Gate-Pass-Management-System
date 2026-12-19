/* =========================
   JavaScript Utilities
   ========================= */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize sidebar toggle functionality
    initSidebarToggle();
    
    // Initialize real-time duration calculations
    initDurationCalculations();
    
    // Initialize tooltips if Bootstrap tooltips available
    initTooltips();
});

/**
 * Sidebar Toggle for Mobile
 */
function initSidebarToggle() {
    const toggleBtn = document.querySelector('.sidebar-toggler');
    const sidebarNav = document.querySelector('.sidebar-nav');
    
    if (!toggleBtn) return;
    
    toggleBtn.addEventListener('click', function(e) {
        e.preventDefault();
        sidebarNav.classList.toggle('active');
    });
    
    // Close sidebar when a link is clicked
    if (sidebarNav) {
        const navLinks = sidebarNav.querySelectorAll('.nav-link');
        navLinks.forEach(link => {
            link.addEventListener('click', function() {
                if (window.innerWidth <= 768) {
                    sidebarNav.classList.remove('active');
                }
            });
        });
    }
}

/**
 * Real-time Duration Calculations
 * Updates check-in durations for "Currently Inside" board
 */
function initDurationCalculations() {
    // Update all durations immediately
    updateAllDurations();
    
    // Update every 60 seconds
    setInterval(updateAllDurations, 60000);
}

function updateAllDurations() {
    const durationElements = document.querySelectorAll('[data-checkin-time]');
    
    durationElements.forEach(element => {
        const checkInTime = element.getAttribute('data-checkin-time');
        const duration = calculateDuration(checkInTime);
        element.textContent = duration;
    });
}

/**
 * Calculate duration between check-in time and now
 * @param {string} checkInTime - ISO format datetime string
 * @returns {string} Human readable duration (e.g., "2h 30m")
 */
function calculateDuration(checkInTime) {
    const checkIn = new Date(checkInTime);
    const now = new Date();
    const diffMs = now - checkIn;
    
    const hours = Math.floor(diffMs / (1000 * 60 * 60));
    const minutes = Math.floor((diffMs % (1000 * 60 * 60)) / (1000 * 60));
    const seconds = Math.floor((diffMs % (1000 * 60)) / 1000);
    
    if (hours > 0) {
        return `${hours}h ${minutes}m`;
    } else if (minutes > 0) {
        return `${minutes}m ${seconds}s`;
    } else {
        return `${seconds}s`;
    }
}

/**
 * Initialize Bootstrap tooltips if available
 */
function initTooltips() {
    if (typeof bootstrap !== 'undefined') {
        const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        tooltipTriggerList.map(tooltipTriggerEl => new bootstrap.Tooltip(tooltipTriggerEl));
    }
}

/**
 * Format date to readable string
 * @param {string} dateStr - ISO format date string
 * @returns {string} Formatted date
 */
function formatDate(dateStr) {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

/**
 * Copy text to clipboard
 * @param {string} text - Text to copy
 */
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        alert('Copied to clipboard!');
    }).catch(err => {
        console.error('Failed to copy:', err);
    });
}

/**
 * Show confirmation dialog before deletion
 * @param {string} message - Confirmation message
 * @returns {boolean} User confirmation
 */
function confirmDelete(message = 'Are you sure you want to delete this?') {
    return confirm(message);
}

/**
 * Toggle visibility of an element
 * @param {string} elementId - Element ID to toggle
 */
function toggleElement(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.classList.toggle('d-none');
    }
}

/**
 * Format currency for display
 * @param {number} amount - Amount to format
 * @returns {string} Formatted currency string
 */
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

/**
 * Validate email format
 * @param {string} email - Email to validate
 * @returns {boolean} Is valid email
 */
function isValidEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

/**
 * Parse QR code data from format: PASS_ID|USER_NAME|PASS_TYPE|VISIT_DATE
 * @param {string} qrData - QR code data string
 * @returns {Object} Parsed QR data
 */
function parseQRData(qrData) {
    const parts = qrData.split('|');
    return {
        passId: parts[0] || '',
        userName: parts[1] || '',
        passType: parts[2] || '',
        visitDate: parts[3] || ''
    };
}

/**
 * Filter table rows by search term
 * @param {string} searchId - ID of search input
 * @param {string} tableId - ID of table body
 */
function filterTableRows(searchId, tableId) {
    const searchInput = document.getElementById(searchId);
    const tableBody = document.getElementById(tableId);
    
    if (!searchInput || !tableBody) return;
    
    searchInput.addEventListener('keyup', function() {
        const searchTerm = this.value.toLowerCase();
        const rows = tableBody.querySelectorAll('tr');
        
        rows.forEach(row => {
            const text = row.textContent.toLowerCase();
            row.style.display = text.includes(searchTerm) ? '' : 'none';
        });
    });
}

/**
 * Sort table by column
 * @param {number} columnIndex - Column index to sort by
 * @param {string} tableId - ID of table
 */
function sortTable(columnIndex, tableId) {
    const table = document.getElementById(tableId);
    if (!table) return;
    
    const tbody = table.querySelector('tbody');
    const rows = Array.from(tbody.querySelectorAll('tr'));
    
    rows.sort((a, b) => {
        const aText = a.cells[columnIndex].textContent.trim();
        const bText = b.cells[columnIndex].textContent.trim();
        
        // Try numeric sort first
        const aNum = parseFloat(aText);
        const bNum = parseFloat(bText);
        
        if (!isNaN(aNum) && !isNaN(bNum)) {
            return aNum - bNum;
        }
        
        // Fall back to string sort
        return aText.localeCompare(bText);
    });
    
    rows.forEach(row => tbody.appendChild(row));
}

/**
 * Export table to CSV
 * @param {string} tableId - ID of table to export
 * @param {string} filename - Name of CSV file
 */
function exportTableToCSV(tableId, filename) {
    const table = document.getElementById(tableId);
    if (!table) return;
    
    let csv = [];
    const rows = table.querySelectorAll('tr');
    
    rows.forEach(row => {
        const cols = row.querySelectorAll('td, th');
        const rowData = [];
        cols.forEach(col => {
            rowData.push('"' + col.textContent.trim().replace(/"/g, '""') + '"');
        });
        csv.push(rowData.join(','));
    });
    
    downloadCSV(csv.join('\n'), filename);
}

/**
 * Download CSV file
 * @param {string} csv - CSV content
 * @param {string} filename - Filename
 */
function downloadCSV(csv, filename) {
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    window.URL.revokeObjectURL(url);
}

/**
 * Format time duration in seconds to human readable format
 * @param {number} seconds - Seconds
 * @returns {string} Formatted duration
 */
function formatDuration(seconds) {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    
    if (hours > 0) {
        return `${hours}h ${minutes}m ${secs}s`;
    } else if (minutes > 0) {
        return `${minutes}m ${secs}s`;
    } else {
        return `${secs}s`;
    }
}

/**
 * Get query parameter from URL
 * @param {string} param - Parameter name
 * @returns {string|null} Parameter value or null
 */
function getQueryParam(param) {
    const urlParams = new URLSearchParams(window.location.search);
    return urlParams.get(param);
}

/**
 * Set active navigation link based on current URL
 */
function setActiveNavLink() {
    const currentPath = window.location.pathname;
    const navLinks = document.querySelectorAll('.nav-link');
    
    navLinks.forEach(link => {
        const href = link.getAttribute('href');
        if (href === currentPath || currentPath.startsWith(href)) {
            link.classList.add('active');
        } else {
            link.classList.remove('active');
        }
    });
}

// Set active nav link on page load
setActiveNavLink();

/**
 * Show loading state on button
 * @param {string} buttonId - Button element ID
 * @param {string} loadingText - Text to show while loading
 */
function showLoadingState(buttonId, loadingText = 'Loading...') {
    const button = document.getElementById(buttonId);
    if (!button) return;
    
    button.disabled = true;
    button.dataset.originalText = button.textContent;
    button.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>' + loadingText;
}

/**
 * Hide loading state on button
 * @param {string} buttonId - Button element ID
 */
function hideLoadingState(buttonId) {
    const button = document.getElementById(buttonId);
    if (!button) return;
    
    button.disabled = false;
    button.textContent = button.dataset.originalText;
}

/**
 * Format percentage
 * @param {number} value - Percentage value
 * @param {number} decimals - Number of decimal places
 * @returns {string} Formatted percentage
 */
function formatPercentage(value, decimals = 1) {
    return (value).toFixed(decimals) + '%';
}

/**
 * Debounce function to prevent excessive function calls
 * @param {Function} func - Function to debounce
 * @param {number} wait - Wait time in milliseconds
 * @returns {Function} Debounced function
 */
function debounce(func, wait) {
    let timeout;
    return function(...args) {
        clearTimeout(timeout);
        timeout = setTimeout(() => func.apply(this, args), wait);
    };
}
