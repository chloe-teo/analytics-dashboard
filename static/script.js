// Get user's timezone
function getUserTimezone() {
    try {
        const timezone = Intl.DateTimeFormat().resolvedOptions().timeZone;
        return timezone;
    } catch (error) {
        console.warn('Error occurred:', error);
        return null;
    }
}

// Fetch health status
async function checkHealth() {
    try {
        const response = await fetch('/api/health');
        const data = await response.json();
        
        document.getElementById('health-status').style.background = '#28a745';
        document.getElementById('health-text').textContent = data.status.toUpperCase();
        document.getElementById('health-time').textContent = new Date(data.timestamp).toLocaleString();
    } catch (error) {
        document.getElementById('health-status').style.background = '#dc3545';
        document.getElementById('health-text').textContent = 'OFFLINE';
        console.error('Error checking health:', error);
    }
}

// Fetch statistics (placeholder implementation)
async function loadStats() {
    try {
        // Mock data - replace with real data when /api/stats endpoint is fully implemented
        const mockData = {
            totalVisits: Math.floor(Math.random() * 1000) + 100,
            uniqueCountries: Math.floor(Math.random() * 50) + 10,
            lastVisit: new Date().toLocaleTimeString(),
            topCountries: [
                { country: 'United States', visits: Math.floor(Math.random() * 100) + 20 },
                { country: 'United Kingdom', visits: Math.floor(Math.random() * 80) + 15 },
                { country: 'Germany', visits: Math.floor(Math.random() * 60) + 10 },
                { country: 'Canada', visits: Math.floor(Math.random() * 50) + 8 },
                { country: 'Australia', visits: Math.floor(Math.random() * 40) + 5 },
                { country: 'France', visits: Math.floor(Math.random() * 35) + 4 }
            ]
        };

        // Update stat cards
        document.getElementById('total-visits').textContent = mockData.totalVisits;
        document.getElementById('unique-countries').textContent = mockData.uniqueCountries;
        document.getElementById('last-visit').textContent = mockData.lastVisit;

        // Update countries list
        const countriesList = document.getElementById('countries-list');
        countriesList.innerHTML = '';
        
        mockData.topCountries.forEach(item => {
            const countryEl = document.createElement('div');
            countryEl.className = 'country-item';
            countryEl.innerHTML = `
                <span class="country-name">${item.country}</span>
                <span class="country-count">${item.visits} visits</span>
            `;
            countriesList.appendChild(countryEl);
        });

    } catch (error) {
        document.getElementById('countries-list').innerHTML = 
            '<div class="error-message">Error loading statistics</div>';
        console.error('Error loading stats:', error);
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', async () => {
    checkHealth();
    loadStats();
    
    // Get user's timezone and send to backend
    const timezone = getUserTimezone();
    
    if (timezone) {
        try {
            const response = await fetch('/api/timezone?' + 
                `timezone=${encodeURIComponent(timezone)}`, 
                { method: 'POST' }
            );
            const data = await response.json();

        } catch (error) {
            console.error('Error sending timezone to backend:', error);
        }
    } else {
        console.warn('[WARNING] Could not detect timezone');
    }
    
    // Refresh health status every 5 seconds
    setInterval(checkHealth, 5000);
    
    // Refresh stats every 10 seconds
    setInterval(loadStats, 10000);
    
    // Visit was already recorded when "/" endpoint was accessed
    // No need to make an additional visit recording call
});
