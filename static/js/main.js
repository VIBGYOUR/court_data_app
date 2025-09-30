// Main JavaScript file for Court Data Fetcher

// Global variables
let currentStep = 1;
let searchData = {};

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    setupEventListeners();
    loadSavedData();
});

// Initialize application
function initializeApp() {
    // Add fade-in animation to main content
    const mainContent = document.querySelector('main');
    if (mainContent) {
        mainContent.classList.add('fade-in');
    }
    
    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Initialize popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
}

// Setup event listeners
function setupEventListeners() {
    // Form validation
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', handleFormSubmit);
    });
    
    // Input validation
    const inputs = document.querySelectorAll('input, select, textarea');
    inputs.forEach(input => {
        input.addEventListener('blur', validateInput);
        input.addEventListener('input', clearValidation);
    });
    
    // Back button handling
    window.addEventListener('popstate', handlePopState);
}

// Handle form submission
function handleFormSubmit(event) {
    const form = event.target;
    const formData = new FormData(form);
    
    // Validate form
    if (!validateForm(form)) {
        event.preventDefault();
        return false;
    }
    
    // Show loading state
    showLoadingState(form);
    
    // Store form data
    storeFormData(formData);
    
    return true;
}

// Validate form
function validateForm(form) {
    let isValid = true;
    const requiredFields = form.querySelectorAll('[required]');
    
    requiredFields.forEach(field => {
        if (!validateInput({ target: field })) {
            isValid = false;
        }
    });
    
    return isValid;
}

// Validate individual input
function validateInput(event) {
    const input = event.target;
    const value = input.value.trim();
    const type = input.type;
    const required = input.hasAttribute('required');
    
    // Clear previous validation
    clearValidation(event);
    
    let isValid = true;
    let errorMessage = '';
    
    // Required field validation
    if (required && !value) {
        isValid = false;
        errorMessage = 'This field is required';
    }
    
    // Type-specific validation
    if (value && isValid) {
        switch (type) {
            case 'email':
                if (!isValidEmail(value)) {
                    isValid = false;
                    errorMessage = 'Please enter a valid email address';
                }
                break;
            case 'tel':
                if (!isValidPhone(value)) {
                    isValid = false;
                    errorMessage = 'Please enter a valid phone number';
                }
                break;
            case 'number':
                if (isNaN(value) || value < 0) {
                    isValid = false;
                    errorMessage = 'Please enter a valid number';
                }
                break;
        }
        
        // Custom validation for case number
        if (input.id === 'caseNumber') {
            if (!isValidCaseNumber(value)) {
                isValid = false;
                errorMessage = 'Please enter a valid case number';
            }
        }
    }
    
    // Show validation result
    if (!isValid) {
        showValidationError(input, errorMessage);
    } else {
        showValidationSuccess(input);
    }
    
    return isValid;
}

// Clear validation
function clearValidation(event) {
    const input = event.target;
    input.classList.remove('is-valid', 'is-invalid');
    
    const feedback = input.parentNode.querySelector('.invalid-feedback, .valid-feedback');
    if (feedback) {
        feedback.remove();
    }
}

// Show validation error
function showValidationError(input, message) {
    input.classList.add('is-invalid');
    
    const feedback = document.createElement('div');
    feedback.className = 'invalid-feedback';
    feedback.textContent = message;
    
    input.parentNode.appendChild(feedback);
}

// Show validation success
function showValidationSuccess(input) {
    input.classList.add('is-valid');
    
    const feedback = document.createElement('div');
    feedback.className = 'valid-feedback';
    feedback.textContent = 'Looks good!';
    
    input.parentNode.appendChild(feedback);
}

// Validation helper functions
function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

function isValidPhone(phone) {
    const phoneRegex = /^[\+]?[1-9][\d]{0,15}$/;
    return phoneRegex.test(phone.replace(/\s/g, ''));
}

function isValidCaseNumber(caseNumber) {
    // Case number should contain alphanumeric characters and common separators
    const caseNumberRegex = /^[A-Za-z0-9\-\/]+$/;
    return caseNumberRegex.test(caseNumber) && caseNumber.length >= 3;
}

// Show loading state
function showLoadingState(form) {
    const submitBtn = form.querySelector('button[type="submit"]');
    if (submitBtn) {
        const originalText = submitBtn.innerHTML;
        submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Processing...';
        submitBtn.disabled = true;
        
        // Restore button after 3 seconds (in real app, this would be after API response)
        setTimeout(() => {
            submitBtn.innerHTML = originalText;
            submitBtn.disabled = false;
        }, 3000);
    }
}

// Store form data
function storeFormData(formData) {
    for (let [key, value] of formData.entries()) {
        searchData[key] = value;
        sessionStorage.setItem(key, value);
    }
}

// Load saved data
function loadSavedData() {
    const savedKeys = ['selectedState', 'selectedDistrict', 'selectedCaseType', 'caseNumber', 'caseYear'];
    
    savedKeys.forEach(key => {
        const value = sessionStorage.getItem(key);
        if (value) {
            searchData[key] = value;
        }
    });
}

// Handle browser back button
function handlePopState(event) {
    // Handle navigation when user uses browser back button
    const currentPath = window.location.pathname;
    updateNavigationState(currentPath);
}

// Update navigation state
function updateNavigationState(path) {
    // Update step indicators based on current path
    const stepMap = {
        '/': 0,
        '/select_state': 1,
        '/select_district': 2,
        '/initialize_session': 3,
        '/select_case_type': 4,
        '/enter_case_details': 5,
        '/solve_captcha': 6,
        '/search_results': 7,
        '/case_details': 8
    };
    
    currentStep = stepMap[path] || 1;
}

// Utility functions
function showNotification(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    alertDiv.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(alertDiv);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 5000);
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-IN', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

function formatCurrency(amount) {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR'
    }).format(amount);
}

// API helper functions
async function makeAPICall(url, options = {}) {
    try {
        const response = await fetch(url, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('API call failed:', error);
        showNotification('An error occurred while processing your request', 'danger');
        throw error;
    }
}

// Search functions
async function searchCase(caseData) {
    try {
        const response = await makeAPICall('/api/search_case', {
            method: 'POST',
            body: JSON.stringify(caseData)
        });
        
        return response;
    } catch (error) {
        throw error;
    }
}

async function getCauseList(courtId) {
    try {
        const response = await makeAPICall(`/api/cause_list/${courtId}`);
        return response;
    } catch (error) {
        throw error;
    }
}

// Download functions
function downloadFile(url, filename) {
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

// Export functions for global use
window.CourtDataFetcher = {
    showNotification,
    formatDate,
    formatCurrency,
    searchCase,
    getCauseList,
    downloadFile,
    makeAPICall
};
