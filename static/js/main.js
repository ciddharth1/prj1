// Main JavaScript for FoodShare app

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Auto-hide alerts after 5 seconds
    var alerts = document.querySelectorAll('.alert');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });

    // Form validation enhancement
    var forms = document.querySelectorAll('.needs-validation');
    forms.forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });

    // Location picker functionality
    var locationInputs = document.querySelectorAll('.location-picker');
    locationInputs.forEach(function(input) {
        input.addEventListener('click', function() {
            if (navigator.geolocation) {
                navigator.geolocation.getCurrentPosition(function(position) {
                    var latInput = input.parentElement.querySelector('input[name="latitude"]');
                    var lngInput = input.parentElement.querySelector('input[name="longitude"]');
                    
                    if (latInput && lngInput) {
                        latInput.value = position.coords.latitude;
                        lngInput.value = position.coords.longitude;
                        
                        // Update location name if available
                        var locationNameInput = input.parentElement.querySelector('input[name="location_name"]');
                        if (locationNameInput) {
                            locationNameInput.value = 'Current Location';
                        }
                    }
                }, function(error) {
                    console.error('Error getting location:', error);
                    alert('Unable to get your location. Please enter coordinates manually.');
                });
            } else {
                alert('Geolocation is not supported by this browser.');
            }
        });
    });

    // Tab functionality for food categories
    var tabLinks = document.querySelectorAll('[data-bs-toggle="tab"]');
    tabLinks.forEach(function(tabLink) {
        tabLink.addEventListener('shown.bs.tab', function(event) {
            // Store active tab in localStorage
            localStorage.setItem('activeFoodTab', event.target.getAttribute('href'));
        });
    });

    // Restore active tab on page load
    var activeTab = localStorage.getItem('activeFoodTab');
    if (activeTab) {
        var tabElement = document.querySelector(`[href="${activeTab}"]`);
        if (tabElement) {
            var tab = new bootstrap.Tab(tabElement);
            tab.show();
        }
    }

    // Search functionality for food donations
    var searchInput = document.querySelector('#searchDonations');
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            var searchTerm = this.value.toLowerCase();
            var donationCards = document.querySelectorAll('.food-card');
            
            donationCards.forEach(function(card) {
                var title = card.querySelector('.card-title').textContent.toLowerCase();
                var description = card.querySelector('.card-text').textContent.toLowerCase();
                
                if (title.includes(searchTerm) || description.includes(searchTerm)) {
                    card.style.display = 'block';
                } else {
                    card.style.display = 'none';
                }
            });
        });
    }

    // Filter functionality for food categories
    var categoryFilters = document.querySelectorAll('.category-filter');
    categoryFilters.forEach(function(filter) {
        filter.addEventListener('change', function() {
            var selectedCategory = this.value;
            var donationCards = document.querySelectorAll('.food-card');
            
            donationCards.forEach(function(card) {
                var category = card.querySelector('.category-badge').textContent.toLowerCase();
                
                if (selectedCategory === 'all' || category.includes(selectedCategory)) {
                    card.style.display = 'block';
                } else {
                    card.style.display = 'none';
                }
            });
        });
    });

    // Connection status update functionality
    var statusSelects = document.querySelectorAll('.status-select');
    statusSelects.forEach(function(select) {
        select.addEventListener('change', function() {
            var form = this.closest('form');
            if (form) {
                form.submit();
            }
        });
    });

    // Image preview for file uploads
    var imageInputs = document.querySelectorAll('input[type="file"][accept*="image"]');
    imageInputs.forEach(function(input) {
        input.addEventListener('change', function() {
            var file = this.files[0];
            if (file) {
                var reader = new FileReader();
                reader.onload = function(e) {
                    var preview = input.parentElement.querySelector('.image-preview');
                    if (preview) {
                        preview.src = e.target.result;
                        preview.style.display = 'block';
                    }
                };
                reader.readAsDataURL(file);
            }
        });
    });

    // Initialize chatbot
    initializeChatbot();
    
    // Initialize map functionality
    initializeMap();
    
    // Initialize delivery tracking
    initializeDeliveryTracking();
});

// Chatbot functionality
function initializeChatbot() {
    const chatbotToggle = document.getElementById('chatbot-toggle');
    const chatbotContainer = document.getElementById('chatbot-container');
    const chatbotMessages = document.getElementById('chatbot-messages');
    const chatbotInput = document.getElementById('chatbot-input');
    const chatbotSend = document.getElementById('chatbot-send');

    if (!chatbotToggle || !chatbotContainer) return;

    // Toggle chatbot
    chatbotToggle.addEventListener('click', function() {
        chatbotContainer.classList.toggle('show');
        if (chatbotContainer.classList.contains('show')) {
            addChatbotMessage('bot', 'Hello! I\'m FoodShare Assistant. How can I help you today?');
        }
    });

    // Send message
    if (chatbotSend) {
        chatbotSend.addEventListener('click', sendChatbotMessage);
    }
    if (chatbotInput) {
        chatbotInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                sendChatbotMessage();
            }
        });
    }

    function sendChatbotMessage() {
        const message = chatbotInput.value.trim();
        if (!message) return;

        addChatbotMessage('user', message);
        chatbotInput.value = '';

        // Simulate bot response
        setTimeout(() => {
            const response = generateChatbotResponse(message);
            addChatbotMessage('bot', response);
        }, 1000);
    }

    function addChatbotMessage(type, text) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `chatbot-message ${type}-message`;
        messageDiv.innerHTML = `
            <div class="message-content">
                <div class="message-text">${text}</div>
                <div class="message-time">${new Date().toLocaleTimeString()}</div>
            </div>
        `;
        chatbotMessages.appendChild(messageDiv);
        chatbotMessages.scrollTop = chatbotMessages.scrollHeight;
    }

    function generateChatbotResponse(message) {
        const lowerMessage = message.toLowerCase();
        
        if (lowerMessage.includes('donate') || lowerMessage.includes('food')) {
            return 'To donate food, click the "Add Food (Donate Food)" button on the dashboard. You can specify if it\'s vegetarian or non-vegetarian, add photos, and set the location.';
        } else if (lowerMessage.includes('track') || lowerMessage.includes('delivery')) {
            return 'You can track food deliveries in real-time on the dashboard. NGOs update the status from "pending" to "confirmed" to "delivered".';
        } else if (lowerMessage.includes('ngo') || lowerMessage.includes('organization')) {
            return 'NGOs help connect food donations with beneficiaries. They manage the delivery process and ensure food reaches those in need.';
        } else if (lowerMessage.includes('help') || lowerMessage.includes('support')) {
            return 'I can help you with donating food, tracking deliveries, understanding how the system works, and connecting with NGOs. What would you like to know?';
        } else if (lowerMessage.includes('location') || lowerMessage.includes('map')) {
            return 'The system uses GPS coordinates to show food donations and beneficiaries on an interactive map. You can set your location in your profile.';
        } else {
            return 'I\'m here to help with food donations, tracking, and connecting with NGOs. You can ask me about donating food, tracking deliveries, or how the system works.';
        }
    }
}

// Map functionality
function initializeMap() {
    const mapContainer = document.getElementById('map-container');
    if (!mapContainer) return;

    // Initialize Leaflet map
    const map = L.map('map-container').setView([20.5937, 78.9629], 5); // India center
    
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors'
    }).addTo(map);

    // Add food donation markers
    const donations = window.foodDonations || [];
    donations.forEach(donation => {
        const icon = L.divIcon({
            className: 'custom-marker',
            html: `<div class="marker-icon ${donation.category}">
                     <i class="fas fa-utensils"></i>
                   </div>`,
            iconSize: [30, 30]
        });

        const marker = L.marker([donation.latitude, donation.longitude], { icon: icon })
            .addTo(map)
            .bindPopup(`
                <div class="marker-popup">
                    <h6>${donation.title}</h6>
                    <p>${donation.description}</p>
                    <small class="text-muted">${donation.location_name}</small>
                    <br><a href="/donations/${donation.id}/" class="btn btn-sm btn-success mt-2">View Details</a>
                </div>
            `);
    });

    // Add beneficiary markers
    const beneficiaries = window.beneficiaries || [];
    beneficiaries.forEach(beneficiary => {
        const icon = L.divIcon({
            className: 'custom-marker',
            html: `<div class="marker-icon beneficiary">
                     <i class="fas fa-heart"></i>
                   </div>`,
            iconSize: [30, 30]
        });

        const marker = L.marker([beneficiary.latitude, beneficiary.longitude], { icon: icon })
            .addTo(map)
            .addTo(map)
            .bindPopup(`
                <div class="marker-popup">
                    <h6>${beneficiary.name}</h6>
                    <p>${beneficiary.address}</p>
                    <small class="text-muted">${beneficiary.number_of_dependents} dependents</small>
                </div>
            `);
    });

    // Add NGO markers
    fetch('/ngos/api/map-data/')
        .then(response => response.json())
        .then(data => {
            data.ngos.forEach(ngo => {
                const icon = L.divIcon({
                    className: 'custom-marker',
                    html: `<div class="marker-icon ngo ${ngo.is_verified ? 'verified' : 'unverified'}">
                             <i class="fas fa-building"></i>
                           </div>`,
                    iconSize: [30, 30]
                });

                const marker = L.marker([ngo.latitude, ngo.longitude], { icon: icon })
                    .addTo(map)
                    .bindPopup(`
                        <div class="marker-popup">
                            <h6>${ngo.organization_name} ${ngo.is_verified ? '<i class="fas fa-check-circle text-success" title="Verified"></i>' : ''}</h6>
                            <p><strong>Contact:</strong> ${ngo.contact_person}</p>
                            <p><strong>Phone:</strong> ${ngo.phone_number}</p>
                            <p><strong>Address:</strong> ${ngo.address}</p>
                            <small class="text-muted">${ngo.description}</small>
                        </div>
                    `);
            });
        })
        .catch(error => {
            console.error('Error loading NGO markers:', error);
        });
}

// Delivery tracking functionality
function initializeDeliveryTracking() {
    const trackingElements = document.querySelectorAll('.delivery-tracking');
    
    trackingElements.forEach(element => {
        const connectionId = element.dataset.connectionId;
        if (connectionId) {
            startTracking(connectionId, element);
        }
    });
}

function startTracking(connectionId, element) {
    // Simulate real-time tracking updates
    const trackingSteps = [
        { status: 'pending', text: 'Food donation connected to beneficiary', icon: 'fas fa-link' },
        { status: 'confirmed', text: 'NGO confirmed delivery', icon: 'fas fa-check-circle' },
        { status: 'in-transit', text: 'Food is being delivered', icon: 'fas fa-truck' },
        { status: 'delivered', text: 'Food successfully delivered', icon: 'fas fa-check' }
    ];

    let currentStep = 0;
    
    const updateTracking = () => {
        if (currentStep < trackingSteps.length) {
            const step = trackingSteps[currentStep];
            element.innerHTML = `
                <div class="tracking-step ${step.status}">
                    <i class="${step.icon}"></i>
                    <span>${step.text}</span>
                    <div class="tracking-time">${new Date().toLocaleTimeString()}</div>
                </div>
            `;
            currentStep++;
            
            if (currentStep < trackingSteps.length) {
                setTimeout(updateTracking, 5000); // Update every 5 seconds
            }
        }
    };

    // Start tracking updates
    setTimeout(updateTracking, 2000);
}

// Utility functions
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString();
}

function calculateDistance(lat1, lng1, lat2, lng2) {
    const R = 6371; // Earth's radius in kilometers
    const dLat = (lat2 - lat1) * Math.PI / 180;
    const dLng = (lng2 - lng1) * Math.PI / 180;
    const a = Math.sin(dLat/2) * Math.sin(dLat/2) +
              Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
              Math.sin(dLng/2) * Math.sin(dLng/2);
    const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
    return R * c;
}

function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    notification.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(notification);
    
    // Auto-remove after 5 seconds
    setTimeout(function() {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 5000);
}

// Add NGO marker styles
function addNGOMarkerStyles() {
    const style = document.createElement('style');
    style.textContent = `
        .marker-icon.ngo {
            background-color: #17a2b8;
            border: 2px solid white;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 14px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.3);
        }
        
        .marker-icon.ngo.verified {
            background-color: #28a745;
        }
        
        .marker-icon.ngo.unverified {
            background-color: #6c757d;
        }
    `;
    document.head.appendChild(style);
}

// Initialize NGO marker styles on page load
document.addEventListener('DOMContentLoaded', function() {
    addNGOMarkerStyles();
});
