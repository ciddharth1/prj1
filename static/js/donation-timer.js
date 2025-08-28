/**
 * Food Donation Timer - Real-time countdown for food expiry
 * Shows time remaining until food expires with visual indicators
 */

class DonationTimer {
    constructor(element, totalSeconds, donationId) {
        this.element = element;
        this.totalSeconds = totalSeconds;
        this.donationId = donationId;
        this.intervalId = null;
        this.isExpired = totalSeconds <= 0;
        
        this.init();
    }
    
    init() {
        if (this.isExpired) {
            this.showExpired();
            return;
        }
        
        this.createTimerHTML();
        this.startCountdown();
    }
    
    createTimerHTML() {
        const urgencyClass = this.getUrgencyClass();
        
        this.element.innerHTML = `
            <div class="donation-timer ${urgencyClass}">
                <div class="timer-icon">
                    <i class="fas fa-clock"></i>
                </div>
                <div class="timer-display">
                    <div class="time-values">
                        <span class="hours">00</span>:
                        <span class="minutes">00</span>:
                        <span class="seconds">00</span>
                    </div>
                    <div class="timer-label">Time until expiry</div>
                </div>
                <div class="timer-progress">
                    <div class="progress-bar"></div>
                </div>
            </div>
        `;
    }
    
    startCountdown() {
        this.updateDisplay();
        this.updateProgressBar();
        
        this.intervalId = setInterval(() => {
            this.totalSeconds--;
            
            if (this.totalSeconds <= 0) {
                this.handleExpiry();
                return;
            }
            
            this.updateDisplay();
            this.updateProgressBar();
            this.updateUrgencyClass();
        }, 1000);
    }
    
    updateDisplay() {
        const hours = Math.floor(this.totalSeconds / 3600);
        const minutes = Math.floor((this.totalSeconds % 3600) / 60);
        const seconds = this.totalSeconds % 60;
        
        const hoursEl = this.element.querySelector('.hours');
        const minutesEl = this.element.querySelector('.minutes');
        const secondsEl = this.element.querySelector('.seconds');
        
        if (hoursEl) hoursEl.textContent = hours.toString().padStart(2, '0');
        if (minutesEl) minutesEl.textContent = minutes.toString().padStart(2, '0');
        if (secondsEl) secondsEl.textContent = seconds.toString().padStart(2, '0');
        
        // Update progress bar (assuming 24 hours max)
        const maxSeconds = 24 * 60 * 60;
        const progressPercent = Math.max(0, (this.totalSeconds / maxSeconds) * 100);
        const progressBar = this.element.querySelector('.progress-bar');
        if (progressBar) {
            progressBar.style.width = `${progressPercent}%`;
        }
    }
    
    getUrgencyClass() {
        const hours = this.totalSeconds / 3600;
        
        if (hours <= 1) return 'critical';
        if (hours <= 3) return 'urgent';
        if (hours <= 6) return 'warning';
        return 'normal';
    }
    
    updateUrgencyClass() {
        const timerEl = this.element.querySelector('.donation-timer');
        if (!timerEl) return;
        
        // Remove existing urgency classes
        timerEl.classList.remove('normal', 'warning', 'urgent', 'critical');
        
        // Add current urgency class
        timerEl.classList.add(this.getUrgencyClass());
    }
    
    handleExpiry() {
        clearInterval(this.intervalId);
        this.showExpired();
        
        // Notify server about expiry
        this.notifyExpiry();
        
        // Show notification to user
        this.showExpiryNotification();
    }
    
    showExpired() {
        this.element.innerHTML = `
            <div class="donation-timer expired">
                <div class="timer-icon">
                    <i class="fas fa-exclamation-triangle"></i>
                </div>
                <div class="timer-display">
                    <div class="expired-text">EXPIRED</div>
                    <div class="timer-label">Food has expired</div>
                </div>
            </div>
        `;
    }
    
    async notifyExpiry() {
        try {
            const csrfToken = this.getCSRFToken();
            if (!csrfToken) {
                console.error('CSRF token not found, skipping server notification');
                return;
            }
            
            const response = await fetch(`/donations/expire/${this.donationId}/`, {
                method: 'POST',
                headers: {
                    'X-CSRFToken': csrfToken,
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ 'expired': true })
            });
            
            if (response.ok) {
                const result = await response.json();
                console.log('Donation marked as expired:', result.message);
                
                // Remove the donation from the available table
                this.removeDonationFromTable();
                
                // Show success notification
                this.showExpiryNotification();
            } else {
                const error = await response.json();
                console.error('Server error:', error.message);
            }
        } catch (error) {
            console.error('Failed to notify server about expiry:', error);
        }
    }
    
    removeDonationFromTable() {
        // Find the donation row/card and remove it with animation
        const donationElement = this.element.closest('.donation-item, .card, tr');
        if (donationElement) {
            donationElement.style.transition = 'opacity 0.5s ease-out, transform 0.5s ease-out';
            donationElement.style.opacity = '0';
            donationElement.style.transform = 'translateX(-100%)';
            
            setTimeout(() => {
                donationElement.remove();
                
                // Update donation count if exists
                this.updateDonationCount();
                
                // Show message if no donations left
                this.checkEmptyState();
            }, 500);
        }
    }
    
    updateDonationCount() {
        const countElements = document.querySelectorAll('.donation-count, .available-count');
        countElements.forEach(el => {
            const currentCount = parseInt(el.textContent) || 0;
            if (currentCount > 0) {
                el.textContent = currentCount - 1;
            }
        });
    }
    
    checkEmptyState() {
        const donationContainer = document.querySelector('.donations-list, .donation-grid, .table tbody');
        if (donationContainer && donationContainer.children.length === 0) {
            donationContainer.innerHTML = `
                <div class="empty-state text-center py-5">
                    <i class="fas fa-inbox fa-3x text-muted mb-3"></i>
                    <h5 class="text-muted">No Available Donations</h5>
                    <p class="text-muted">All donations have been collected or expired.</p>
                </div>
            `;
        }
    }
    
    showExpiryNotification() {
        // Create toast notification
        const notification = document.createElement('div');
        notification.className = 'expiry-notification';
        notification.innerHTML = `
            <div class="notification-content">
                <i class="fas fa-exclamation-circle"></i>
                <span>Food donation has expired!</span>
                <button class="close-notification">&times;</button>
            </div>
        `;
        
        document.body.appendChild(notification);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 5000);
        
        // Manual close
        notification.querySelector('.close-notification').addEventListener('click', () => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        });
    }
    
    getCSRFToken() {
        // Try to get CSRF token from cookie first
        const cookies = document.cookie.split(';');
        for (let cookie of cookies) {
            const [name, value] = cookie.trim().split('=');
            if (name === 'csrftoken') {
                return value;
            }
        }
        
        // Try to get from meta tag
        const csrfMeta = document.querySelector('meta[name="csrf-token"]');
        if (csrfMeta) {
            return csrfMeta.getAttribute('content');
        }
        
        // Try to get from hidden input
        const csrfInput = document.querySelector('input[name="csrfmiddlewaretoken"]');
        if (csrfInput) {
            return csrfInput.value;
        }
        
        console.warn('CSRF token not found');
        return '';
    }
    
    destroy() {
        if (this.intervalId) {
            clearInterval(this.intervalId);
        }
    }
}

// Initialize timers when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    const timerElements = document.querySelectorAll('[data-donation-timer]');
    
    timerElements.forEach(element => {
        const totalSeconds = parseInt(element.dataset.totalSeconds);
        const donationId = parseInt(element.dataset.donationId);
        
        if (!isNaN(totalSeconds) && !isNaN(donationId)) {
            new DonationTimer(element, totalSeconds, donationId);
        }
    });
});

// Export for module use
if (typeof module !== 'undefined' && module.exports) {
    module.exports = DonationTimer;
}
