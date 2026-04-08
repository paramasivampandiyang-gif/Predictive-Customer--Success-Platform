const API_URL = 'http://localhost:8000/api';

document.addEventListener('DOMContentLoaded', () => {
    fetchStats();
    fetchCustomers();
    setupFileUpload();
    setupModal();
    setupNavigation();
});

// Setup drag and drop for CSV
function setupFileUpload() {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');

    dropZone.addEventListener('click', () => fileInput.click());

    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        if (e.dataTransfer.files.length) {
            uploadFile(e.dataTransfer.files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length) {
            uploadFile(e.target.files[0]);
        }
    });
}

async function uploadFile(file) {
    if (!file.name.endsWith('.csv')) {
        alert("Please upload a valid CSV file");
        return;
    }

    const dropZone = document.getElementById('drop-zone');
    dropZone.innerHTML = `<p>Uploading...</p>`;

    const formData = new FormData();
    formData.append('file', file);

    try {
        const response = await fetch(`${API_URL}/upload`, {
            method: 'POST',
            body: formData
        });

        if (response.ok) {
            dropZone.innerHTML = `<p>Upload Success!</p><span>Drop another</span>`;
            // Refresh data
            setTimeout(() => {
                fetchStats();
                fetchCustomers();
            }, 500);
        } else {
            const data = await response.json();
            alert("Upload failed: " + data.detail);
            dropZone.innerHTML = `<p>Drag & Drop CSV</p><span>or click to upload</span>`;
        }
    } catch (e) {
        console.error(e);
        alert("Server connection failed");
        dropZone.innerHTML = `<p>Drag & Drop CSV</p><span>or click to upload</span>`;
    }
}

async function fetchStats() {
    try {
        const response = await fetch(`${API_URL}/dashboard/stats`);
        const data = await response.json();

        document.getElementById('stat-total').textContent = data.total_customers.toLocaleString();
        document.getElementById('stat-risk').textContent = data.at_risk.toLocaleString();
        document.getElementById('stat-avg-risk').textContent = data.avg_risk.toFixed(1) + "%";
    } catch (e) {
        console.error("Failed to fetch stats", e);
    }
}

async function fetchCustomers() {
    try {
        const response = await fetch(`${API_URL}/customers`);
        const data = await response.json();

        const tbody = document.querySelector('#customers-table tbody');
        tbody.innerHTML = '';

        data.forEach(item => {
            const cust = item.customer;
            const metrics = item.metrics;
            const riskPct = (item.churn_probability * 100).toFixed(1);

            let statusClass = 'badge-low';
            if (item.status === 'High Risk') statusClass = 'badge-high';
            else if (item.status === 'Medium Risk') statusClass = 'badge-medium';

            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${cust.customer_id}</td>
                <td><strong>${cust.name}</strong></td>
                <td>${metrics.login_days_last_30}</td>
                <td>${metrics.avg_session_duration_mins}</td>
                <td>${metrics.feature_adoption_score}</td>
                <td>${riskPct}%</td>
                <td><span class="status-badge ${statusClass}">${item.status}</span></td>
                <td><button class="action-btn" onclick="triggerOutreach('${cust.customer_id}')">Generate Outreach</button></td>
            `;
            tbody.appendChild(tr);
        });
    } catch (e) {
        console.error("Failed to fetch customers", e);
    }
}

// Modal and Agent Logic
function setupModal() {
    const modal = document.getElementById('outreach-modal');
    const closeBtn = document.getElementById('close-modal');

    closeBtn.onclick = function () {
        modal.style.display = "none";
    }

    window.onclick = function (event) {
        if (event.target == modal) {
            modal.style.display = "none";
        }
    }
}

// Navigation Logic
function setupNavigation() {
    const navItems = document.querySelectorAll('.nav-item');
    const viewSections = document.querySelectorAll('.view-section');
    const pageTitle = document.getElementById('page-title');

    navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            
            navItems.forEach(nav => nav.classList.remove('active'));
            item.classList.add('active');
            
            viewSections.forEach(view => {
                view.style.display = "none";
                view.classList.remove('active-view');
            });
            
            const targetId = item.getAttribute('data-target');
            const targetView = document.getElementById(targetId);
            if (targetView) {
                targetView.style.display = "block";
                targetView.classList.add('active-view');
            }
            
            const title = item.getAttribute('data-title');
            if (title && pageTitle) {
                pageTitle.textContent = title;
            }
        });
    });
}

async function triggerOutreach(customerId) {
    const modal = document.getElementById('outreach-modal');
    const loader = document.getElementById('agent-loader');
    const results = document.getElementById('agent-results');

    modal.style.display = "block";
    loader.style.display = "block";
    results.style.display = "none";

    try {
        const response = await fetch(`${API_URL}/agent/generate/${customerId}`, { method: 'POST' });
        const data = await response.json();

        document.getElementById('strategy-action').textContent = data.recommended_action;
        document.getElementById('strategy-desc').textContent = data.strategy;
        document.getElementById('email-subject').value = data.subject;
        document.getElementById('email-body').value = data.body;

        loader.style.display = "none";
        results.style.display = "block";
    } catch (e) {
        alert("Failed to generate outreach");
        modal.style.display = "none";
    }
}
