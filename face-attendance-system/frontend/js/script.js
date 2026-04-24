document.addEventListener('DOMContentLoaded', () => {
    // Clock Implementation
    const updateClock = () => {
        const now = new Date();
        const timeStr = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
        document.getElementById('live-clock').textContent = timeStr;
    };
    setInterval(updateClock, 1000);
    updateClock();

    // Toasts Implementation
    const showToast = (message, type = 'success') => {
        const toastContainer = document.getElementById('toast-container');
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        const icon = type === 'success' ? 'fa-check' : (type === 'error' ? 'fa-times' : 'fa-exclamation');
        toast.innerHTML = `
            <i class="fa-solid ${icon}"></i>
            <span>${message}</span>
        `;
        toastContainer.appendChild(toast);
        setTimeout(() => toast.remove(), 4000);
    };

    // Dashboard Data Fetching
    const fetchDashboardStats = async () => {
        try {
            const response = await fetch('/api/dashboard/stats');
            const data = await response.json();
            
            if (data.stats) {
                document.getElementById('stat-total-users').textContent = data.stats.total_users;
                document.getElementById('stat-present-today').textContent = data.stats.present_today;
                document.getElementById('stat-absent-today').textContent = data.stats.absent_today;
                document.getElementById('stat-unknown-alerts').textContent = data.stats.unknown_alerts;
            }

            if (data.recent_logs) {
                const logsTable = document.getElementById('recent-logs-table').getElementsByTagName('tbody')[0];
                logsTable.innerHTML = '';
                
                data.recent_logs.forEach(log => {
                    const row = logsTable.insertRow();
                    row.innerHTML = `
                        <td>
                            <div class="user-cell">
                                <img src="https://ui-avatars.com/api/?name=${encodeURIComponent(log.full_name)}&background=5c6fff&color=fff" class="user-thumb">
                                <div>
                                    <div style="font-weight: 600;">${log.full_name}</div>
                                    <div style="font-size: 0.75rem; color: var(--text-muted);">${log.department}</div>
                                </div>
                            </div>
                        </td>
                        <td>${log.time}</td>
                        <td><span style="color: #00ff7f;">${log.confidence}%</span></td>
                    `;
                });
            }
        } catch (error) {
            console.error('Error fetching stats:', error);
            // Fallback for demo if backend isn't fully running or no data
            showToast('Loading database offline data...', 'warning');
        }
    };

    // Fetch on load and periodically
    fetchDashboardStats();
    setInterval(fetchDashboardStats, 10000);

    // Initial Chart.js setup
    const ctx = document.getElementById('attendanceChart').getContext('2d');
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
            datasets: [{
                label: 'Attendance Rate %',
                data: [92, 88, 95, 91, 98, 70, 85],
                borderColor: '#5c6fff',
                backgroundColor: 'rgba(92, 111, 255, 0.1)',
                borderWidth: 3,
                fill: true,
                tension: 0.4,
                pointRadius: 4,
                pointBackgroundColor: '#5c6fff'
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    grid: { color: 'rgba(255, 255, 255, 0.05)' },
                    ticks: { color: '#8a8d9b' }
                },
                x: {
                    grid: { display: false },
                    ticks: { color: '#8a8d9b' }
                }
            },
            plugins: {
                legend: { display: false }
            }
        }
    });

    // Check Camera Status
    const checkCameraStatus = async () => {
        try {
            const resp = await fetch('/api/camera/status');
            const data = await resp.json();
            const badge = document.getElementById('camera-status');
            if (data.status === 'connected') {
                badge.classList.remove('offline');
                badge.innerHTML = '<i class="fa-solid fa-circle"></i> Camera Active';
            } else {
                badge.classList.add('offline');
                badge.innerHTML = '<i class="fa-solid fa-circle"></i> Camera Offline';
            }
        } catch (error) {
            // Silently fail if API not ready
        }
    };
    checkCameraStatus();
});
