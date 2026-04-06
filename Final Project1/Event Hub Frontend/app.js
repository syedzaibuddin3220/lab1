// Event Hub Connect - Utility JavaScript Functions

const API = {

    // Get all events
    async getEvents() {
        try {
            const response = await fetch('/api/events');
            if (!response.ok) throw new Error('Failed to fetch events');
            return await response.json();
        } catch (error) {
            console.error('Error fetching events:', error);
            return [];
        }
    },

    // Create event (Admin)
    async createEvent(eventData) {
        try {
            const response = await fetch('/api/events', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(eventData)
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Failed to create event');
            }

            return await response.json();

        } catch (error) {
            console.error('Error creating event:', error);
            throw error;
        }
    }
};


// ======================================================
// UI FUNCTIONS
// ======================================================

const UI = {

    showNotification(message, type = 'success') {

        const toast = document.createElement('div');
        toast.className = `notification notification-${type}`;
        toast.textContent = message;

        const style = document.createElement('style');
        style.textContent = `
            .notification{
                position:fixed;
                top:20px;
                right:20px;
                padding:15px 20px;
                border-radius:8px;
                font-weight:500;
                z-index:9999;
            }

            .notification-success{
                background:#2ecc71;
                color:white;
            }

            .notification-error{
                background:#e74c3c;
                color:white;
            }
        `;

        if (!document.querySelector('style[data-notification]')) {
            style.setAttribute('data-notification','true');
            document.head.appendChild(style);
        }

        document.body.appendChild(toast);

        setTimeout(()=>{
            toast.remove();
        },3000);
    },


    formatDate(dateString) {

        const date = new Date(dateString);

        return date.toLocaleDateString('en-US',{
            year:'numeric',
            month:'long',
            day:'numeric',
            hour:'2-digit',
            minute:'2-digit'
        });

    },


    // ======================================================
    // EVENT CARD (FIXED)
    // ======================================================

    createEventCard(event) {

        const registeredCount = event.registered_count || 0;
        const spotsAvailable = event.max_attendees - registeredCount;

        return `
        <div class="event-card" data-event-id="${event.id}">

            <div class="event-header">
                <h3>${event.title}</h3>
                <span class="event-date">${this.formatDate(event.date_time)}</span>
            </div>

            <p class="event-description">
                ${event.description || "No description available"}
            </p>

            <div class="event-details">

                <div class="detail">
                    📍 ${event.location}
                </div>

                <div class="detail">
                    👥 ${registeredCount}/${event.max_attendees} registered
                </div>

            </div>

            <div class="event-actions">
                <button class="btn btn-primary register-btn" 
                data-event-id="${event.id}" 
                ${spotsAvailable <= 0 ? "disabled" : ""}>
                Register
                </button>
            </div>

        </div>
        `;
    }

};


// ======================================================
// LOAD EVENTS
// ======================================================

async function loadEvents() {

    const container = document.getElementById("events-container");

    if(!container) return;

    const events = await API.getEvents();

    if(events.length === 0){
        container.innerHTML = "<p>No events available</p>";
        return;
    }

    container.innerHTML = events.map(event =>
        UI.createEventCard(event)
    ).join('');

}


// ======================================================
// AUTO LOAD WHEN PAGE OPENS
// ======================================================

document.addEventListener("DOMContentLoaded", () => {

    loadEvents();

});