// React.js Volunteer Management Dashboard
// This component provides a modern, interactive interface for managing volunteers and tasks

class VolunteerDashboard extends React.Component {
    constructor(props) {
        super(props);
        this.state = {
            volunteers: [],
            tasks: [],
            serviceZones: [],
            selectedView: 'overview',
            loading: false,
            map: null,
            notifications: [],
            filters: {
                skills: [],
                availability: [],
                status: 'all',
                priority: 'all'
            }
        };
        
        this.mapContainerRef = React.createRef();
        this.initializeMap = this.initializeMap.bind(this);
        this.loadData = this.loadData.bind(this);
        this.handleFilterChange = this.handleFilterChange.bind(this);
        this.assignTask = this.assignTask.bind(this);
        this.updateTaskStatus = this.updateTaskStatus.bind(this);
    }
    
    componentDidMount() {
        this.initializeMap();
        this.loadData();
        this.setupRealTimeUpdates();
    }
    
    async initializeMap() {
        // Initialize Google Maps
        if (window.google && window.google.maps) {
            const mapOptions = {
                center: { lat: 20.5937, lng: 78.9629 }, // India center
                zoom: 5,
                styles: this.getMapStyles()
            };
            
            this.map = new window.google.maps.Map(this.mapContainerRef.current, mapOptions);
            
            // Add map controls
            this.addMapControls();
        }
    }
    
    getMapStyles() {
        return [
            {
                featureType: 'poi',
                elementType: 'labels',
                stylers: [{ visibility: 'off' }]
            }
        ];
    }
    
    addMapControls() {
        const map = this.map;
        
        // Add custom control for AI zone creation
        const aiZoneControl = document.createElement('div');
        aiZoneControl.className = 'map-control';
        aiZoneControl.innerHTML = `
            <button class="btn btn-primary btn-sm" onclick="window.createServiceZones()">
                <i class="fas fa-magic"></i> AI Zones
            </button>
        `;
        
        map.controls[window.google.maps.ControlPosition.TOP_RIGHT].push(aiZoneControl);
    }
    
    async loadData() {
        this.setState({ loading: true });
        
        try {
            // Load volunteers
            const volunteerResponse = await fetch('/volunteers/api/volunteer-locations/');
            const volunteerData = await volunteerResponse.json();
            
            // Load tasks
            const taskResponse = await fetch('/volunteers/api/task-locations/');
            const taskData = await taskResponse.json();
            
            // Load service zones
            const zoneResponse = await fetch('/volunteers/api/service-zones/');
            const zoneData = await zoneResponse.json();
            
            this.setState({
                volunteers: volunteerData.volunteers || [],
                tasks: taskData.tasks || [],
                serviceZones: zoneData.zones || [],
                loading: false
            });
            
            this.updateMapMarkers();
            
        } catch (error) {
            console.error('Error loading data:', error);
            this.setState({ loading: false });
        }
    }
    
    updateMapMarkers() {
        const map = this.map;
        if (!map) return;
        
        // Clear existing markers
        if (this.markers) {
            this.markers.forEach(marker => marker.setMap(null));
        }
        this.markers = [];
        
        // Add volunteer markers
        this.state.volunteers.forEach(volunteer => {
            const marker = new window.google.maps.Marker({
                position: { lat: volunteer.latitude, lng: volunteer.longitude },
                map: map,
                icon: this.createVolunteerIcon(volunteer),
                title: volunteer.name
            });
            
            const infoWindow = new window.google.maps.InfoWindow({
                content: this.createVolunteerInfoWindow(volunteer)
            });
            
            marker.addListener('click', () => {
                infoWindow.open(map, marker);
            });
            
            this.markers.push(marker);
        });
        
        // Add task markers
        this.state.tasks.forEach(task => {
            const marker = new window.google.maps.Marker({
                position: { lat: task.pickup_latitude, lng: task.pickup_longitude },
                map: map,
                icon: this.createTaskIcon(task),
                title: task.title
            });
            
            const infoWindow = new window.google.maps.InfoWindow({
                content: this.createTaskInfoWindow(task)
            });
            
            marker.addListener('click', () => {
                infoWindow.open(map, marker);
            });
            
            this.markers.push(marker);
        });
        
        // Add service zone overlays
        this.state.serviceZones.forEach(zone => {
            const circle = new window.google.maps.Circle({
                strokeColor: '#FF0000',
                strokeOpacity: 0.8,
                strokeWeight: 2,
                fillColor: '#FF0000',
                fillOpacity: 0.1,
                map: map,
                center: { lat: zone.center_latitude, lng: zone.center_longitude },
                radius: zone.radius_km * 1000
            });
            
            this.markers.push(circle);
        });
    }
    
    createVolunteerIcon(volunteer) {
        const canvas = document.createElement('canvas');
        const ctx = canvas.getContext('2d');
        canvas.width = 32;
        canvas.height = 32;
        
        // Draw volunteer icon
        ctx.fillStyle = '#4CAF50';
        ctx.beginPath();
        ctx.arc(16, 16, 12, 0, 2 * Math.PI);
        ctx.fill();
        
        ctx.fillStyle = 'white';
        ctx.font = '16px Arial';
        ctx.textAlign = 'center';
        ctx.fillText('V', 16, 20);
        
        return {
            url: canvas.toDataURL(),
            scaledSize: new window.google.maps.Size(32, 32)
        };
    }
    
    createTaskIcon(task) {
        const canvas = document.createElement('canvas');
        const ctx = canvas.getContext('2d');
        canvas.width = 32;
        canvas.height = 32;
        
        // Color based on priority
        const colors = {
            'urgent': '#F44336',
            'high': '#FF9800',
            'medium': '#FFC107',
            'low': '#4CAF50'
        };
        
        ctx.fillStyle = colors[task.priority] || '#4CAF50';
        ctx.fillRect(0, 0, 32, 32);
        
        ctx.fillStyle = 'white';
        ctx.font = '12px Arial';
        ctx.textAlign = 'center';
        ctx.fillText('T', 16, 20);
        
        return {
            url: canvas.toDataURL(),
            scaledSize: new window.google.maps.Size(32, 32)
        };
    }
    
    createVolunteerInfoWindow(volunteer) {
        return `
            <div class="info-window">
                <h6>${volunteer.name}</h6>
                <p><strong>Skills:</strong> ${volunteer.skills.join(', ')}</p>
                <p><strong>Rating:</strong> ${volunteer.rating}/5</p>
                <p><strong>Reliability:</strong> ${(volunteer.reliability_score * 100).toFixed(1)}%</p>
                <button class="btn btn-sm btn-primary" onclick="window.assignTaskToVolunteer(${volunteer.id})">
                    Assign Task
                </button>
            </div>
        `;
    }
    
    createTaskInfoWindow(task) {
        return `
            <div class="info-window">
                <h6>${task.title}</h6>
                <p><strong>Type:</strong> ${task.type}</p>
                <p><strong>Priority:</strong> ${task.priority}</p>
                <p><strong>Status:</strong> ${task.status}</p>
                <p><strong>Deadline:</strong> ${new Date(task.deadline).toLocaleString()}</p>
                <button class="btn btn-sm btn-success" onclick="window.viewTaskDetails(${task.id})">
                    View Details
                </button>
            </div>
        `;
    }
    
    setupRealTimeUpdates() {
        // Set up WebSocket or polling for real-time updates
        setInterval(() => {
            this.loadData();
        }, 30000); // Update every 30 seconds
    }
    
    handleFilterChange(filterType, value) {
        this.setState(prevState => ({
            filters: {
                ...prevState.filters,
                [filterType]: value
            }
        }));
    }
    
    async assignTask(taskId, volunteerId) {
        try {
            const response = await fetch('/volunteers/api/assign-task/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': this.getCSRFToken()
                },
                body: JSON.stringify({
                    task_id: taskId,
                    volunteer_id: volunteerId
                })
            });
            
            if (response.ok) {
                this.loadData(); // Refresh data
                this.showNotification('Task assigned successfully!', 'success');
            } else {
                throw new Error('Failed to assign task');
            }
        } catch (error) {
            console.error('Error assigning task:', error);
            this.showNotification('Failed to assign task', 'error');
        }
    }
    
    async updateTaskStatus(taskId, status) {
        try {
            const response = await fetch(`/volunteers/api/update-task-status/${taskId}/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': this.getCSRFToken()
                },
                body: JSON.stringify({ status })
            });
            
            if (response.ok) {
                this.loadData(); // Refresh data
                this.showNotification('Task status updated!', 'success');
            } else {
                throw new Error('Failed to update task status');
            }
        } catch (error) {
            console.error('Error updating task status:', error);
            this.showNotification('Failed to update task status', 'error');
        }
    }
    
    getCSRFToken() {
        return document.querySelector('[name=csrfmiddlewaretoken]')?.value || '';
    }
    
    showNotification(message, type) {
        // Create and show notification
        const notification = document.createElement('div');
        notification.className = `alert alert-${type} alert-dismissible fade show`;
        notification.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        `;
        
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.remove();
        }, 5000);
    }
    
    render() {
        const { loading, selectedView, volunteers, tasks, filters } = this.state;
        
        return (
            <div className="volunteer-dashboard">
                {/* Header */}
                <div className="dashboard-header">
                    <h2><i className="fas fa-users"></i> Volunteer Management Dashboard</h2>
                    <div className="header-actions">
                        <button className="btn btn-primary" onClick={() => this.setState({ selectedView: 'create-task' })}>
                            <i className="fas fa-plus"></i> Create Task
                        </button>
                        <button className="btn btn-success" onClick={() => this.setState({ selectedView: 'create-zones' })}>
                            <i className="fas fa-magic"></i> AI Zones
                        </button>
                    </div>
                </div>
                
                {/* Navigation Tabs */}
                <ul className="nav nav-tabs mb-3">
                    <li className="nav-item">
                        <a className={`nav-link ${selectedView === 'overview' ? 'active' : ''}`}
                           onClick={() => this.setState({ selectedView: 'overview' })}>
                            Overview
                        </a>
                    </li>
                    <li className="nav-item">
                        <a className={`nav-link ${selectedView === 'volunteers' ? 'active' : ''}`}
                           onClick={() => this.setState({ selectedView: 'volunteers' })}>
                            Volunteers ({volunteers.length})
                        </a>
                    </li>
                    <li className="nav-item">
                        <a className={`nav-link ${selectedView === 'tasks' ? 'active' : ''}`}
                           onClick={() => this.setState({ selectedView: 'tasks' })}>
                            Tasks ({tasks.length})
                        </a>
                    </li>
                    <li className="nav-item">
                        <a className={`nav-link ${selectedView === 'zones' ? 'active' : ''}`}
                           onClick={() => this.setState({ selectedView: 'zones' })}>
                            Service Zones
                        </a>
                    </li>
                </ul>
                
                {/* Content Area */}
                <div className="dashboard-content">
                    {loading && (
                        <div className="text-center">
                            <div className="spinner-border" role="status">
                                <span className="visually-hidden">Loading...</span>
                            </div>
                        </div>
                    )}
                    
                    {!loading && (
                        <>
                            {selectedView === 'overview' && this.renderOverview()}
                            {selectedView === 'volunteers' && this.renderVolunteers()}
                            {selectedView === 'tasks' && this.renderTasks()}
                            {selectedView === 'zones' && this.renderServiceZones()}
                            {selectedView === 'create-task' && this.renderCreateTask()}
                            {selectedView === 'create-zones' && this.renderCreateZones()}
                        </>
                    )}
                </div>
            </div>
        );
    }
    
    renderOverview() {
        const { volunteers, tasks, serviceZones } = this.state;
        
        const urgentTasks = tasks.filter(task => task.priority === 'urgent');
        const activeVolunteers = volunteers.filter(v => v.is_active);
        const pendingTasks = tasks.filter(task => task.status === 'pending');
        
        return (
            <div className="row">
                {/* Statistics Cards */}
                <div className="col-md-3 mb-3">
                    <div className="card bg-primary text-white">
                        <div className="card-body">
                            <h5 className="card-title">Total Volunteers</h5>
                            <h2>{activeVolunteers.length}</h2>
                        </div>
                    </div>
                </div>
                
                <div className="col-md-3 mb-3">
                    <div className="card bg-success text-white">
                        <div className="card-body">
                            <h5 className="card-title">Active Tasks</h5>
                            <h2>{tasks.length}</h2>
                        </div>
                    </div>
                </div>
                
                <div className="col-md-3 mb-3">
                    <div className="card bg-warning text-white">
                        <div className="card-body">
                            <h5 className="card-title">Pending Tasks</h5>
                            <h2>{pendingTasks.length}</h2>
                        </div>
                    </div>
                </div>
                
                <div className="col-md-3 mb-3">
                    <div className="card bg-danger text-white">
                        <div className="card-body">
                            <h5 className="card-title">Urgent Tasks</h5>
                            <h2>{urgentTasks.length}</h2>
                        </div>
                    </div>
                </div>
                
                {/* Map */}
                <div className="col-12 mb-3">
                    <div className="card">
                        <div className="card-header">
                            <h5><i className="fas fa-map-marked-alt"></i> Volunteer & Task Locations</h5>
                        </div>
                        <div className="card-body p-0">
                            <div ref={this.mapContainerRef} style={{ height: '500px' }}></div>
                        </div>
                    </div>
                </div>
                
                {/* Recent Activity */}
                <div className="col-md-6 mb-3">
                    <div className="card">
                        <div className="card-header">
                            <h5><i className="fas fa-clock"></i> Recent Tasks</h5>
                        </div>
                        <div className="card-body">
                            {tasks.slice(0, 5).map(task => (
                                <div key={task.id} className="task-item d-flex justify-content-between align-items-center mb-2">
                                    <div>
                                        <strong>{task.title}</strong>
                                        <br />
                                        <small className="text-muted">{task.type} • {task.priority}</small>
                                    </div>
                                    <span className={`badge bg-${this.getPriorityColor(task.priority)}`}>
                                        {task.status}
                                    </span>
                                </div>
                            ))}
                        </div>
                    </div>
                </div>
                
                <div className="col-md-6 mb-3">
                    <div className="card">
                        <div className="card-header">
                            <h5><i className="fas fa-star"></i> Top Volunteers</h5>
                        </div>
                        <div className="card-body">
                            {volunteers
                                .sort((a, b) => b.reliability_score - a.reliability_score)
                                .slice(0, 5)
                                .map(volunteer => (
                                    <div key={volunteer.id} className="volunteer-item d-flex justify-content-between align-items-center mb-2">
                                        <div>
                                            <strong>{volunteer.name}</strong>
                                            <br />
                                            <small className="text-muted">{volunteer.skills.join(', ')}</small>
                                        </div>
                                        <span className="badge bg-success">
                                            {(volunteer.reliability_score * 100).toFixed(0)}%
                                        </span>
                                    </div>
                                ))}
                        </div>
                    </div>
                </div>
            </div>
        );
    }
    
    renderVolunteers() {
        const { volunteers, filters } = this.state;
        
        const filteredVolunteers = volunteers.filter(volunteer => {
            if (filters.skills.length > 0 && !filters.skills.some(skill => volunteer.skills.includes(skill))) {
                return false;
            }
            if (filters.availability.length > 0 && !filters.availability.some(avail => volunteer.availability.includes(avail))) {
                return false;
            }
            return true;
        });
        
        return (
            <div>
                {/* Filters */}
                <div className="card mb-3">
                    <div className="card-body">
                        <h6>Filters</h6>
                        <div className="row">
                            <div className="col-md-3">
                                <label>Skills</label>
                                <select multiple className="form-select" 
                                        onChange={(e) => this.handleFilterChange('skills', Array.from(e.target.selectedOptions, option => option.value))}>
                                    {this.getSkillOptions().map(skill => (
                                        <option key={skill.value} value={skill.value}>{skill.label}</option>
                                    ))}
                                </select>
                            </div>
                            <div className="col-md-3">
                                <label>Availability</label>
                                <select multiple className="form-select"
                                        onChange={(e) => this.handleFilterChange('availability', Array.from(e.target.selectedOptions, option => option.value))}>
                                    {this.getAvailabilityOptions().map(avail => (
                                        <option key={avail.value} value={avail.value}>{avail.label}</option>
                                    ))}
                                </select>
                            </div>
                        </div>
                    </div>
                </div>
                
                {/* Volunteers Table */}
                <div className="card">
                    <div className="card-body">
                        <div className="table-responsive">
                            <table className="table table-striped">
                                <thead>
                                    <tr>
                                        <th>Name</th>
                                        <th>Skills</th>
                                        <th>Rating</th>
                                        <th>Reliability</th>
                                        <th>Tasks Completed</th>
                                        <th>Actions</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {filteredVolunteers.map(volunteer => (
                                        <tr key={volunteer.id}>
                                            <td>{volunteer.name}</td>
                                            <td>{volunteer.skills.join(', ')}</td>
                                            <td>{volunteer.rating}/5</td>
                                            <td>
                                                <div className="progress">
                                                    <div className="progress-bar" 
                                                         style={{ width: `${volunteer.reliability_score * 100}%` }}>
                                                        {(volunteer.reliability_score * 100).toFixed(1)}%
                                                    </div>
                                                </div>
                                            </td>
                                            <td>{volunteer.total_tasks_completed}</td>
                                            <td>
                                                <button className="btn btn-sm btn-primary" 
                                                        onClick={() => this.viewVolunteerDetails(volunteer.id)}>
                                                    View
                                                </button>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </div>
        );
    }
    
    renderTasks() {
        const { tasks, filters } = this.state;
        
        const filteredTasks = tasks.filter(task => {
            if (filters.status !== 'all' && task.status !== filters.status) {
                return false;
            }
            if (filters.priority !== 'all' && task.priority !== filters.priority) {
                return false;
            }
            return true;
        });
        
        return (
            <div>
                {/* Task Filters */}
                <div className="card mb-3">
                    <div className="card-body">
                        <h6>Task Filters</h6>
                        <div className="row">
                            <div className="col-md-3">
                                <label>Status</label>
                                <select className="form-select" 
                                        onChange={(e) => this.handleFilterChange('status', e.target.value)}>
                                    <option value="all">All Statuses</option>
                                    <option value="pending">Pending</option>
                                    <option value="assigned">Assigned</option>
                                    <option value="in_progress">In Progress</option>
                                    <option value="completed">Completed</option>
                                </select>
                            </div>
                            <div className="col-md-3">
                                <label>Priority</label>
                                <select className="form-select"
                                        onChange={(e) => this.handleFilterChange('priority', e.target.value)}>
                                    <option value="all">All Priorities</option>
                                    <option value="urgent">Urgent</option>
                                    <option value="high">High</option>
                                    <option value="medium">Medium</option>
                                    <option value="low">Low</option>
                                </select>
                            </div>
                        </div>
                    </div>
                </div>
                
                {/* Tasks Table */}
                <div className="card">
                    <div className="card-body">
                        <div className="table-responsive">
                            <table className="table table-striped">
                                <thead>
                                    <tr>
                                        <th>Title</th>
                                        <th>Type</th>
                                        <th>Priority</th>
                                        <th>Status</th>
                                        <th>Deadline</th>
                                        <th>Actions</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {filteredTasks.map(task => (
                                        <tr key={task.id}>
                                            <td>{task.title}</td>
                                            <td>{task.type}</td>
                                            <td>
                                                <span className={`badge bg-${this.getPriorityColor(task.priority)}`}>
                                                    {task.priority}
                                                </span>
                                            </td>
                                            <td>
                                                <span className={`badge bg-${this.getStatusColor(task.status)}`}>
                                                    {task.status}
                                                </span>
                                            </td>
                                            <td>{new Date(task.deadline).toLocaleDateString()}</td>
                                            <td>
                                                <button className="btn btn-sm btn-primary me-1" 
                                                        onClick={() => this.viewTaskDetails(task.id)}>
                                                    View
                                                </button>
                                                <button className="btn btn-sm btn-success" 
                                                        onClick={() => this.assignTask(task.id)}>
                                                    Assign
                                                </button>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </div>
        );
    }
    
    renderServiceZones() {
        const { serviceZones } = this.state;
        
        return (
            <div className="row">
                {serviceZones.map(zone => (
                    <div key={zone.id} className="col-md-6 mb-3">
                        <div className="card">
                            <div className="card-header">
                                <h5>{zone.name}</h5>
                            </div>
                            <div className="card-body">
                                <p><strong>Center:</strong> ({zone.center_latitude}, {zone.center_longitude})</p>
                                <p><strong>Radius:</strong> {zone.radius_km} km</p>
                                <p><strong>Volunteers:</strong> {zone.volunteers.length}</p>
                                <p><strong>Coverage Score:</strong> {(zone.coverage_score * 100).toFixed(1)}%</p>
                                
                                <div className="progress mb-3">
                                    <div className="progress-bar" 
                                         style={{ width: `${zone.coverage_score * 100}%` }}>
                                        Coverage
                                    </div>
                                </div>
                                
                                <button className="btn btn-sm btn-primary" 
                                        onClick={() => this.viewZoneDetails(zone.id)}>
                                    View Details
                                </button>
                            </div>
                        </div>
                    </div>
                ))}
            </div>
        );
    }
    
    renderCreateTask() {
        return (
            <div className="card">
                <div className="card-header">
                    <h5><i className="fas fa-plus"></i> Create New Task</h5>
                </div>
                <div className="card-body">
                    <form onSubmit={this.handleCreateTask}>
                        <div className="row">
                            <div className="col-md-6 mb-3">
                                <label>Task Title</label>
                                <input type="text" className="form-control" required />
                            </div>
                            <div className="col-md-6 mb-3">
                                <label>Task Type</label>
                                <select className="form-select" required>
                                    <option value="">Select Type</option>
                                    <option value="pickup">Food Pickup</option>
                                    <option value="delivery">Food Delivery</option>
                                    <option value="packing">Food Packing</option>
                                    <option value="coordination">Event Coordination</option>
                                    <option value="cooking">Food Preparation</option>
                                </select>
                            </div>
                        </div>
                        
                        <div className="mb-3">
                            <label>Description</label>
                            <textarea className="form-control" rows="3" required></textarea>
                        </div>
                        
                        <div className="row">
                            <div className="col-md-4 mb-3">
                                <label>Priority</label>
                                <select className="form-select" required>
                                    <option value="low">Low</option>
                                    <option value="medium" selected>Medium</option>
                                    <option value="high">High</option>
                                    <option value="urgent">Urgent</option>
                                </select>
                            </div>
                            <div className="col-md-4 mb-3">
                                <label>Estimated Duration (hours)</label>
                                <input type="number" className="form-control" min="0.5" max="24" step="0.5" required />
                            </div>
                            <div className="col-md-4 mb-3">
                                <label>Max Volunteers Needed</label>
                                <input type="number" className="form-control" min="1" max="10" required />
                            </div>
                        </div>
                        
                        <div className="mb-3">
                            <label>Required Skills</label>
                            <div className="row">
                                {this.getSkillOptions().map(skill => (
                                    <div key={skill.value} className="col-md-3">
                                        <div className="form-check">
                                            <input className="form-check-input" type="checkbox" value={skill.value} />
                                            <label className="form-check-label">{skill.label}</label>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>
                        
                        <div className="row">
                            <div className="col-md-6 mb-3">
                                <label>Deadline</label>
                                <input type="datetime-local" className="form-control" required />
                            </div>
                            <div className="col-md-6 mb-3">
                                <label>Location</label>
                                <button type="button" className="btn btn-outline-primary btn-sm w-100">
                                    <i className="fas fa-map-marker-alt"></i> Pick Location
                                </button>
                            </div>
                        </div>
                        
                        <div className="d-flex gap-2">
                            <button type="submit" className="btn btn-primary">
                                <i className="fas fa-save"></i> Create Task
                            </button>
                            <button type="button" className="btn btn-secondary" 
                                    onClick={() => this.setState({ selectedView: 'overview' })}>
                                Cancel
                            </button>
                        </div>
                    </form>
                </div>
            </div>
        );
    }
    
    renderCreateZones() {
        return (
            <div className="card">
                <div className="card-header">
                    <h5><i className="fas fa-magic"></i> Create Service Zones with AI</h5>
                </div>
                <div className="card-body">
                    <div className="alert alert-info">
                        <i className="fas fa-info-circle"></i>
                        This will use K-means clustering to automatically create service zones based on volunteer locations.
                    </div>
                    
                    <form onSubmit={this.handleCreateZones}>
                        <div className="mb-3">
                            <label>Number of Zones</label>
                            <input type="number" className="form-control" min="2" max="20" defaultValue="5" required />
                            <small className="form-text text-muted">
                                Recommended: 1 zone per 5-10 volunteers
                            </small>
                        </div>
                        
                        <div className="d-flex gap-2">
                            <button type="submit" className="btn btn-primary">
                                <i className="fas fa-magic"></i> Create AI Zones
                            </button>
                            <button type="button" className="btn btn-secondary" 
                                    onClick={() => this.setState({ selectedView: 'overview' })}>
                                Cancel
                            </button>
                        </div>
                    </form>
                </div>
            </div>
        );
    }
    
    getPriorityColor(priority) {
        const colors = {
            'urgent': 'danger',
            'high': 'warning',
            'medium': 'info',
            'low': 'success'
        };
        return colors[priority] || 'secondary';
    }
    
    getStatusColor(status) {
        const colors = {
            'pending': 'warning',
            'assigned': 'info',
            'accepted': 'primary',
            'in_progress': 'warning',
            'completed': 'success',
            'cancelled': 'danger',
            'expired': 'secondary'
        };
        return colors[status] || 'secondary';
    }
    
    getSkillOptions() {
        return [
            { value: 'driver', label: 'Driver' },
            { value: 'packer', label: 'Food Packer' },
            { value: 'deliverer', label: 'Food Deliverer' },
            { value: 'coordinator', label: 'Event Coordinator' },
            { value: 'cook', label: 'Cook' },
            { value: 'admin', label: 'Administrative' }
        ];
    }
    
    getAvailabilityOptions() {
        return [
            { value: 'weekday_morning', label: 'Weekday Morning' },
            { value: 'weekday_afternoon', label: 'Weekday Afternoon' },
            { value: 'weekday_evening', label: 'Weekday Evening' },
            { value: 'weekend_morning', label: 'Weekend Morning' },
            { value: 'weekend_afternoon', label: 'Weekend Afternoon' },
            { value: 'weekend_evening', label: 'Weekend Evening' },
            { value: 'flexible', label: 'Flexible' }
        ];
    }
    
    // Event handlers
    handleCreateTask(e) {
        e.preventDefault();
        // Implementation for creating task
    }
    
    handleCreateZones(e) {
        e.preventDefault();
        // Implementation for creating zones
    }
    
    viewVolunteerDetails(volunteerId) {
        // Implementation for viewing volunteer details
    }
    
    viewTaskDetails(taskId) {
        // Implementation for viewing task details
    }
    
    viewZoneDetails(zoneId) {
        // Implementation for viewing zone details
    }
}

// Export for use in other components
window.VolunteerDashboard = VolunteerDashboard;

// Initialize dashboard when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    const dashboardContainer = document.getElementById('volunteer-dashboard');
    if (dashboardContainer) {
        ReactDOM.render(<VolunteerDashboard />, dashboardContainer);
    }
});








