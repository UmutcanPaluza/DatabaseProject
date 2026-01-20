// Multi-Database Management Tool - Frontend JavaScript

let socket;
let selectedConnection = null;

// Initialize Socket.IO and setup
document.addEventListener('DOMContentLoaded', function() {
    socket = io();
    
    socket.on('connect', function() {
        console.log('Connected to server');
    });
    
    socket.on('status', function(data) {
        console.log('Status:', data.message);
    });
    
    loadConnections();
    loadDockerContainers();
    
    // Setup connection form
    const form = document.getElementById('connection-form');
    if (form) {
        form.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const name = document.getElementById('conn-name').value;
            const type = document.getElementById('conn-type').value;
            const formData = new FormData(e.target);
            const config = {};
            
            for (let [key, value] of formData.entries()) {
                if (key !== 'name' && key !== 'type') {
                    // Convert port to integer
                    if (key === 'port' || key === 'db') {
                        config[key] = value ? parseInt(value, 10) : (key === 'port' ? (type === 'mysql' ? 3306 : 6379) : 0);
                    }
                    // Handle empty password (send empty string, not null)
                    else if (key === 'password') {
                        config[key] = value || '';
                    }
                    // Handle path for SQLite
                    else if (key === 'path') {
                        config[key] = value || ':memory:';
                    }
                    // All other fields
                    else {
                        config[key] = value;
                    }
                }
            }
            
            try {
                const response = await fetch('/api/connections', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        name: name,
                        type: type,
                        config: config
                    })
                });
                
                const result = await response.json();
                
                if (response.ok) {
                    alert('Bağlantı başarıyla kaydedildi!');
                    closeModal();
                    loadConnections();
                } else {
                    alert('Hata: ' + result.error);
                }
            } catch (error) {
                console.error('Error saving connection:', error);
                alert('Bağlantı kaydedilirken hata oluştu');
            }
        });
    }
});

// Load connections
async function loadConnections() {
    try {
        const response = await fetch('/api/connections');
        const connections = await response.json();
        
        const listEl = document.getElementById('connections-list');
        listEl.innerHTML = '';
        
        if (connections.length === 0) {
            listEl.innerHTML = '<p class="placeholder">Henüz bağlantı yok</p>';
            return;
        }
        
        connections.forEach(conn => {
            const item = document.createElement('div');
            item.className = 'connection-item';
            item.innerHTML = `
                <div class="connection-name">${conn.name}</div>
                <div class="connection-type">${conn.type.toUpperCase()}</div>
            `;
            item.onclick = () => selectConnection(conn.name);
            listEl.appendChild(item);
        });
    } catch (error) {
        console.error('Error loading connections:', error);
    }
}

// Select connection
async function selectConnection(name) {
    selectedConnection = name;
    
    // Get connection type
    const connections = await fetch('/api/connections').then(r => r.json());
    const conn = connections.find(c => c.name === name);
    const dbType = conn ? conn.type : null;
    
    // Update UI
    document.querySelectorAll('.connection-item').forEach(item => {
        item.classList.remove('active');
        if (item.querySelector('.connection-name').textContent === name) {
            item.classList.add('active');
        }
    });
    
    // Show query section with appropriate title and placeholder
    const querySection = document.getElementById('query-section');
    const queryTitle = document.getElementById('query-title');
    const queryInput = document.getElementById('query-input');
    const queryHint = document.getElementById('query-hint');
    
    if (querySection) {
        querySection.style.display = 'block';
        
        if (dbType === 'redis') {
            queryTitle.textContent = '🔍 Redis Komutu Çalıştır';
            queryInput.placeholder = 'KEYS *\nGET mykey\nSET mykey "value"\nHGETALL myhash';
            queryHint.textContent = '💡 Redis komutları: KEYS, GET, SET, DEL, EXISTS, TYPE, TTL, HGETALL, LRANGE, SMEMBERS, ZRANGE, INFO, PING';
        } else {
            queryTitle.textContent = '🔍 SQL Sorgusu Çalıştır';
            queryInput.placeholder = 'SELECT * FROM users;\nCREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT);';
            queryHint.textContent = '💡 SQL komutları: SELECT, INSERT, UPDATE, DELETE, CREATE TABLE, DROP TABLE';
        }
    }
    
    // Load databases
    try {
        const response = await fetch(`/api/connections/${name}/databases`);
        const databases = await response.json();
        
        const infoEl = document.getElementById('database-info');
        if (databases.length === 0) {
            infoEl.innerHTML = '<p class="placeholder">Veritabanı bulunamadı</p>';
            return;
        }
        
        let html = '<h3>Veritabanları:</h3><ul class="database-list">';
        databases.forEach(db => {
            html += `<li class="database-item" onclick="loadTables('${name}', '${db}')">${db}</li>`;
        });
        html += '</ul>';
        infoEl.innerHTML = html;
    } catch (error) {
        console.error('Error loading databases:', error);
        document.getElementById('database-info').innerHTML = 
            '<p class="placeholder">Veritabanları yüklenirken hata oluştu</p>';
    }
}

// Load tables
async function loadTables(connectionName, database) {
    try {
        const response = await fetch(`/api/connections/${connectionName}/tables?database=${database}`);
        const tables = await response.json();
        
        const infoEl = document.getElementById('database-info');
        // Get connection type to show appropriate message
        const connResponse = await fetch('/api/connections');
        const connections = await connResponse.json();
        const conn = connections.find(c => c.name === connectionName);
        const dbType = conn ? conn.type : null;
        
        let html = `<h3>${database} - Tablolar:</h3>`;
        if (tables.length === 0) {
            if (dbType === 'redis') {
                html += '<p class="placeholder">Henüz key yok. Redis komutları ile key ekleyebilirsiniz.</p>';
                html += '<p style="color: #64748b; font-size: 0.9rem; margin-top: 10px;">💡 Örnek: <code>SET mykey "value"</code> veya <code>HSET myhash field "value"</code></p>';
            } else {
                html += '<p class="placeholder">Henüz tablo yok. SQL sorgusu ile tablo oluşturabilirsiniz.</p>';
                html += '<p style="color: #64748b; font-size: 0.9rem; margin-top: 10px;">💡 Örnek: <code>CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT);</code></p>';
            }
        } else {
            html += '<ul class="database-list">';
            tables.forEach(table => {
                html += `<li class="database-item">${table}</li>`;
            });
            html += '</ul>';
        }
        infoEl.innerHTML = html;
        
        // Show query section
        document.getElementById('query-section').style.display = 'block';
    } catch (error) {
        console.error('Error loading tables:', error);
    }
}

// Execute query
async function executeQuery() {
    if (!selectedConnection) {
        alert('Önce bir bağlantı seçin');
        return;
    }
    
    const query = document.getElementById('query-input').value.trim();
    if (!query) {
        alert('Lütfen bir sorgu girin');
        return;
    }
    
    const resultsEl = document.getElementById('query-results');
    resultsEl.innerHTML = '<p style="color: #64748b;">Sorgu çalıştırılıyor...</p>';
    
    try {
        const response = await fetch(`/api/connections/${selectedConnection}/execute`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ query: query })
        });
        
        const result = await response.json();
        
        if (response.ok) {
            if (result.results && result.results.length > 0) {
                // Display results as table
                let html = `<h4>Sonuçlar (${result.count} satır):</h4>`;
                html += '<table style="width: 100%; border-collapse: collapse; margin-top: 10px;">';
                html += '<thead><tr>';
                const columns = Object.keys(result.results[0]);
                columns.forEach(col => {
                    html += `<th style="border: 1px solid #e2e8f0; padding: 8px; background: #f8fafc;">${col}</th>`;
                });
                html += '</tr></thead><tbody>';
                result.results.forEach(row => {
                    html += '<tr>';
                    columns.forEach(col => {
                        html += `<td style="border: 1px solid #e2e8f0; padding: 8px;">${row[col] || ''}</td>`;
                    });
                    html += '</tr>';
                });
                html += '</tbody></table>';
                resultsEl.innerHTML = html;
            } else {
                resultsEl.innerHTML = '<p style="color: #10b981;">✅ Sorgu başarıyla çalıştırıldı (sonuç yok)</p>';
                // Reload tables if it was a CREATE/DROP statement
                if (query.toUpperCase().includes('CREATE') || query.toUpperCase().includes('DROP')) {
                    setTimeout(async () => {
                        try {
                            const conn = await fetch(`/api/connections/${selectedConnection}/databases`);
                            const dbs = await conn.json();
                            if (dbs.length > 0) {
                                loadTables(selectedConnection, dbs[0]);
                            }
                        } catch (error) {
                            console.error('Error reloading tables:', error);
                        }
                    }, 500);
                }
            }
        } else {
            resultsEl.innerHTML = `<p style="color: #ef4444;">❌ Hata: ${result.error}</p>`;
        }
    } catch (error) {
        console.error('Error executing query:', error);
        resultsEl.innerHTML = `<p style="color: #ef4444;">❌ Sorgu çalıştırılırken hata oluştu: ${error.message}</p>`;
    }
}

// Show add connection modal
function showAddConnectionModal() {
    const modal = document.getElementById('connection-modal');
    if (!modal) {
        console.error('Connection modal not found');
        return;
    }
    modal.style.display = 'block';
    updateConnectionForm();
}

// Close modal
function closeModal() {
    const modal = document.getElementById('connection-modal');
    if (modal) {
        modal.style.display = 'none';
    }
    const form = document.getElementById('connection-form');
    if (form) {
        form.reset();
    }
    const fields = document.getElementById('connection-fields');
    if (fields) {
        fields.innerHTML = '';
    }
}

// Update connection form based on database type
function updateConnectionForm() {
    const dbTypeEl = document.getElementById('conn-type');
    if (!dbTypeEl) return;
    
    const dbType = dbTypeEl.value;
    const fieldsEl = document.getElementById('connection-fields');
    if (!fieldsEl) return;
    
    fieldsEl.innerHTML = '';
    
    if (dbType === 'mysql') {
        fieldsEl.innerHTML = `
            <div class="form-group">
                <label>Host:</label>
                <input type="text" name="host" value="localhost" required>
            </div>
            <div class="form-group">
                <label>Port:</label>
                <input type="number" name="port" value="3306" required>
            </div>
            <div class="form-group">
                <label>Kullanıcı:</label>
                <input type="text" name="user" value="root" required>
            </div>
            <div class="form-group">
                <label>Şifre:</label>
                <input type="password" name="password" placeholder="Şifre yoksa boş bırakın">
                <small style="color: #64748b; display: block; margin-top: 5px;">
                    💡 Şifre yoksa boş bırakın. Docker MySQL için varsayılan şifre genellikle "root" veya kurulum sırasında belirlediğiniz şifredir.
                </small>
            </div>
            <div class="form-group">
                <label>Veritabanı:</label>
                <input type="text" name="database" value="mysql" required>
            </div>
        `;
    } else if (dbType === 'sqlite') {
        fieldsEl.innerHTML = `
            <div class="form-group">
                <label>Dosya Yolu:</label>
                <input type="text" name="path" value="./test.db" required>
                <small style="color: #64748b; display: block; margin-top: 5px;">
                    💡 İpucu: <code>:memory:</code> geçici veritabanı (uygulama kapanınca silinir). 
                    Kalıcı için dosya yolu kullanın (örn: <code>./test.db</code> veya <code>/tmp/mydb.db</code>)
                </small>
            </div>
        `;
    } else if (dbType === 'redis') {
        fieldsEl.innerHTML = `
            <div class="form-group">
                <label>Host:</label>
                <input type="text" name="host" value="localhost" required>
            </div>
            <div class="form-group">
                <label>Port:</label>
                <input type="number" name="port" value="6379" required>
            </div>
            <div class="form-group">
                <label>Şifre (opsiyonel):</label>
                <input type="password" name="password">
            </div>
            <div class="form-group">
                <label>DB:</label>
                <input type="number" name="db" value="0" required>
            </div>
        `;
    }
}


// Install database using Docker
async function installDatabase(dbType) {
    const statusEl = document.getElementById('docker-status');
    if (!statusEl) {
        alert('Docker bölümü bulunamadı');
        return;
    }
    
    statusEl.innerHTML = '<div class="status-message">Kurulum başlatılıyor...</div>';
    
    try {
        const response = await fetch('/api/docker/install', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                type: dbType,
                port: dbType === 'mysql' ? 3306 : 6379
            })
        });
        
        const result = await response.json();
        
        if (result.status === 'success') {
            statusEl.innerHTML = `<div class="status-message status-success">${result.message}</div>`;
        } else {
            statusEl.innerHTML = `<div class="status-message status-error">${result.message}</div>`;
        }
        
        // Reload containers
        setTimeout(loadDockerContainers, 2000);
    } catch (error) {
        console.error('Error installing database:', error);
        if (statusEl) {
            statusEl.innerHTML = '<div class="status-message status-error">Kurulum sırasında hata oluştu: ' + error.message + '</div>';
        }
    }
}

// Load Docker containers
async function loadDockerContainers() {
    try {
        const statusEl = document.getElementById('docker-status');
        if (!statusEl) {
            return; // Docker section not available
        }
        
        const response = await fetch('/api/docker/containers');
        const containers = await response.json();
        
        if (containers.length === 0) {
            statusEl.innerHTML = '<div class="status-message">Çalışan container yok</div>';
            return;
        }
        
        let html = '<h3>Container Durumu:</h3>';
        containers.forEach(container => {
            const statusClass = container.running ? 'status-success' : 'status-error';
            html += `<div class="status-message ${statusClass}">${container.name}: ${container.status}</div>`;
        });
        statusEl.innerHTML = html;
    } catch (error) {
        console.error('Error loading containers:', error);
    }
}

// Make functions globally available for onclick handlers
window.showAddConnectionModal = showAddConnectionModal;
window.closeModal = closeModal;
window.updateConnectionForm = updateConnectionForm;
window.installDatabase = installDatabase;
window.executeQuery = executeQuery;
window.selectConnection = selectConnection;
window.loadTables = loadTables;

// Close modal when clicking outside
window.onclick = function(event) {
    const modal = document.getElementById('connection-modal');
    if (event.target === modal) {
        closeModal();
    }
}
