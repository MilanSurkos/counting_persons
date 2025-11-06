"""
VPS Server Example
Flask server to receive person count data from Raspberry Pi devices.
Run this on your VPS server.
"""

from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
from datetime import datetime
import os
from collections import defaultdict, deque

app = Flask(__name__)
CORS(app)  # Enable CORS for web access

# Configuration
API_KEY = os.getenv('VPS_API_KEY', 'your_secret_api_key_here')
MAX_HISTORY = 100  # Keep last 100 entries per device

# In-memory storage (replace with database for production)
device_data = defaultdict(lambda: {
    'current_count': 0,
    'location': 'unknown',
    'last_update': None,
    'history': deque(maxlen=MAX_HISTORY)
})


def verify_api_key():
    """Verify API key from request headers."""
    provided_key = request.headers.get('X-API-Key')
    if provided_key != API_KEY:
        return False
    return True


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'active_devices': len(device_data)
    }), 200


@app.route('/api/count', methods=['POST'])
def receive_count():
    """Receive person count data from Raspberry Pi."""
    # Verify API key
    if not verify_api_key():
        return jsonify({'error': 'Invalid API key'}), 401
    
    # Get JSON data
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    # Extract required fields
    device_id = data.get('device_id')
    count = data.get('count')
    
    if device_id is None or count is None:
        return jsonify({'error': 'Missing device_id or count'}), 400
    
    # Store data
    device_info = device_data[device_id]
    device_info['current_count'] = count
    device_info['location'] = data.get('location', 'unknown')
    device_info['last_update'] = data.get('timestamp', datetime.now().isoformat())
    
    # Add to history
    history_entry = {
        'count': count,
        'timestamp': device_info['last_update'],
        'fps': data.get('fps'),
        'detections': data.get('detections')
    }
    device_info['history'].append(history_entry)
    
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Received from {device_id} ({device_info['location']}): {count} persons")
    
    return jsonify({
        'status': 'success',
        'device_id': device_id,
        'count': count,
        'timestamp': device_info['last_update']
    }), 200


@app.route('/api/devices', methods=['GET'])
def get_devices():
    """Get list of all devices and their current counts."""
    devices = []
    for device_id, info in device_data.items():
        devices.append({
            'device_id': device_id,
            'location': info['location'],
            'current_count': info['current_count'],
            'last_update': info['last_update'],
            'history_size': len(info['history'])
        })
    
    return jsonify({
        'devices': devices,
        'total_devices': len(devices)
    }), 200


@app.route('/api/device/<device_id>', methods=['GET'])
def get_device_data(device_id):
    """Get detailed data for specific device."""
    if device_id not in device_data:
        return jsonify({'error': 'Device not found'}), 404
    
    info = device_data[device_id]
    return jsonify({
        'device_id': device_id,
        'location': info['location'],
        'current_count': info['current_count'],
        'last_update': info['last_update'],
        'history': list(info['history'])
    }), 200


@app.route('/api/total', methods=['GET'])
def get_total_count():
    """Get total count across all devices."""
    total = sum(info['current_count'] for info in device_data.values())
    
    return jsonify({
        'total_count': total,
        'devices': len(device_data),
        'timestamp': datetime.now().isoformat()
    }), 200


@app.route('/')
def dashboard():
    """Simple web dashboard to view counts."""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Person Counter Dashboard</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                margin: 20px;
                background-color: #f5f5f5;
            }
            h1 {
                color: #333;
            }
            .container {
                max-width: 1200px;
                margin: 0 auto;
            }
            .card {
                background: white;
                border-radius: 8px;
                padding: 20px;
                margin: 20px 0;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }
            .device-card {
                display: inline-block;
                width: 300px;
                margin: 10px;
                vertical-align: top;
            }
            .count {
                font-size: 48px;
                font-weight: bold;
                color: #4CAF50;
            }
            .location {
                font-size: 18px;
                color: #666;
            }
            .timestamp {
                font-size: 12px;
                color: #999;
            }
            .total {
                text-align: center;
                font-size: 64px;
                color: #2196F3;
            }
            button {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 4px;
                cursor: pointer;
                font-size: 16px;
            }
            button:hover {
                background-color: #45a049;
            }
        </style>
        <script>
            async function loadData() {
                try {
                    // Load total count
                    const totalRes = await fetch('/api/total');
                    const totalData = await totalRes.json();
                    document.getElementById('total').textContent = totalData.total_count;
                    
                    // Load devices
                    const devicesRes = await fetch('/api/devices');
                    const devicesData = await devicesRes.json();
                    
                    const devicesContainer = document.getElementById('devices');
                    devicesContainer.innerHTML = '';
                    
                    devicesData.devices.forEach(device => {
                        const card = document.createElement('div');
                        card.className = 'card device-card';
                        card.innerHTML = `
                            <div class="location">${device.location}</div>
                            <div class="count">${device.current_count}</div>
                            <div class="timestamp">Device: ${device.device_id}</div>
                            <div class="timestamp">Updated: ${new Date(device.last_update).toLocaleString()}</div>
                        `;
                        devicesContainer.appendChild(card);
                    });
                    
                } catch (error) {
                    console.error('Error loading data:', error);
                }
            }
            
            // Auto-refresh every 2 seconds
            setInterval(loadData, 2000);
            
            // Initial load
            window.onload = loadData;
        </script>
    </head>
    <body>
        <div class="container">
            <h1>Person Counter Dashboard</h1>
            
            <div class="card">
                <h2>Total Count</h2>
                <div class="total" id="total">0</div>
            </div>
            
            <h2>Devices</h2>
            <div id="devices"></div>
            
            <button onclick="loadData()">Refresh Now</button>
        </div>
    </body>
    </html>
    """
    return render_template_string(html)


def main():
    """Run the server."""
    print("=" * 50)
    print("VPS Person Counter Server")
    print("=" * 50)
    print(f"API Key: {API_KEY}")
    print("\nAPI Endpoints:")
    print("  POST /api/count      - Receive count data")
    print("  GET  /api/devices    - List all devices")
    print("  GET  /api/device/<id> - Get device details")
    print("  GET  /api/total      - Get total count")
    print("  GET  /api/health     - Health check")
    print("  GET  /              - Web dashboard")
    print("=" * 50)
    print("\nStarting server on http://0.0.0.0:5000")
    print("Access dashboard at http://your-vps-ip:5000")
    print("=" * 50 + "\n")
    
    app.run(host='0.0.0.0', port=5000, debug=False)


if __name__ == '__main__':
    main()
