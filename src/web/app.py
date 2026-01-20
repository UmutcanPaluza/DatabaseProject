"""
Flask Web Application - Multi-Database Management Tool
"""

from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from core.database_manager import DatabaseManager
from core.docker_manager import DockerManager

app = Flask(__name__)
app.config['SECRET_KEY'] = 'multi-db-manager-secret-key'
socketio = SocketIO(app, cors_allowed_origins="*")

db_manager = DatabaseManager()
docker_manager = DockerManager()


@app.route('/')
def index():
    """Main dashboard"""
    docker_available = docker_manager.is_available()
    return render_template('index.html', docker_available=docker_available)


@app.route('/api/connections', methods=['GET'])
def get_connections():
    """Get all saved connections"""
    connections = db_manager.list_connections()
    result = []
    for name in connections:
        conn = db_manager.get_connection(name)
        if conn:
            result.append({
                "name": name,
                "type": conn["type"],
                "created_at": conn["created_at"]
            })
    return jsonify(result)


@app.route('/api/connections', methods=['POST'])
def create_connection():
    """Create new connection"""
    data = request.json
    name = data.get('name')
    db_type = data.get('type')
    config = data.get('config', {})
    
    if not name or not db_type:
        return jsonify({"error": "Name and type are required"}), 400
    
    # Convert port to int if present
    if 'port' in config:
        try:
            config['port'] = int(config['port'])
        except (ValueError, TypeError):
            return jsonify({"error": "Port bir sayı olmalıdır"}), 400
    
    # Convert db to int for Redis if present
    if 'db' in config:
        try:
            config['db'] = int(config['db'])
        except (ValueError, TypeError):
            config['db'] = 0
    
    # Handle empty password (convert to empty string)
    if 'password' in config and config['password'] is None:
        config['password'] = ''
    
    # Test connection first
    success, error = db_manager.test_connection(db_type, **config)
    if not success:
        return jsonify({"error": error or "Connection failed"}), 400
    
    # Save connection
    db_manager.save_connection(name, db_type, config)
    return jsonify({"message": "Connection saved successfully"})


@app.route('/api/connections/<name>/test', methods=['POST'])
def test_connection(name):
    """Test a saved connection"""
    conn = db_manager.get_connection(name)
    if not conn:
        return jsonify({"error": "Connection not found"}), 404
    
    success, error = db_manager.test_connection(conn["type"], **conn["config"])
    if success:
        return jsonify({"status": "success", "message": "Connection successful"})
    else:
        return jsonify({"status": "error", "message": error}), 400


@app.route('/api/connections/<name>/databases', methods=['GET'])
def list_databases(name):
    """List databases for a connection"""
    conn = db_manager.get_connection(name)
    if not conn:
        return jsonify({"error": "Connection not found"}), 404
    
    adapter = db_manager.get_adapter(conn["type"])
    if not adapter:
        return jsonify({"error": "Adapter not found"}), 400
    
    # Connect
    adapter.connect(**conn["config"])
    databases = adapter.list_databases()
    return jsonify(databases)


@app.route('/api/connections/<name>/tables', methods=['GET'])
def list_tables(name):
    """List tables for a connection"""
    conn = db_manager.get_connection(name)
    if not conn:
        return jsonify({"error": "Connection not found"}), 404
    
    database = request.args.get('database')
    if not database:
        return jsonify({"error": "Database parameter required"}), 400
    
    adapter = db_manager.get_adapter(conn["type"])
    if not adapter:
        return jsonify({"error": "Adapter not found"}), 400
    
    # Connect
    adapter.connect(**conn["config"])
    tables = adapter.list_tables(database)
    return jsonify(tables)


@app.route('/api/connections/<name>/execute', methods=['POST'])
def execute_query(name):
    """Execute a query on a connection"""
    conn = db_manager.get_connection(name)
    if not conn:
        return jsonify({"error": "Connection not found"}), 404
    
    data = request.json
    query = data.get('query')
    if not query:
        return jsonify({"error": "Query is required"}), 400
    
    adapter = db_manager.get_adapter(conn["type"])
    if not adapter:
        return jsonify({"error": "Adapter not found"}), 400
    
    # Connect
    adapter.connect(**conn["config"])
    results, error = adapter.execute_query(query)
    
    if error:
        return jsonify({"error": error}), 400
    
    return jsonify({"results": results, "count": len(results)})


@app.route('/api/docker/install', methods=['POST'])
def install_database():
    """Install database using Docker"""
    # Check Docker availability first
    if not docker_manager.is_available():
        return jsonify({
            "status": "error", 
            "message": "Docker yüklü değil veya çalışmıyor. Docker Desktop'ı başlatın veya Docker'ı yükleyin."
        }), 400
    
    data = request.json
    db_type = data.get('type')
    port = data.get('port', 5432)
    password = data.get('password', '')
    
    if db_type == 'mysql':
        success, message = docker_manager.install_mysql(port, password or 'root')
    elif db_type == 'redis':
        success, message = docker_manager.install_redis(port)
    else:
        return jsonify({"error": "Unsupported database type"}), 400
    
    if success:
        return jsonify({"status": "success", "message": message})
    else:
        return jsonify({"status": "error", "message": message}), 400


@app.route('/api/docker/containers', methods=['GET'])
def list_containers():
    """List all Docker containers"""
    containers = docker_manager.list_containers()
    return jsonify(containers)


@socketio.on('connect')
def handle_connect():
    """Handle WebSocket connection"""
    emit('status', {'message': 'Connected to server'})


@socketio.on('disconnect')
def handle_disconnect():
    """Handle WebSocket disconnect"""
    print('Client disconnected')


if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5001, debug=True)
