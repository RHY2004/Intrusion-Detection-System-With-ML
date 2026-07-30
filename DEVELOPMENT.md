# IDS Dashboard - Developer Guide

Guide for extending and modifying the IDS Dashboard system.

---

## Development Environment Setup

### Prerequisites
- Python 3.7+
- Git
- Text editor or IDE (Visual Studio Code recommended)
- Command line familiarity

### Initial Setup

1. **Clone/Download project**:
```bash
cd projects
git clone <repository-url> ids-dashboard
cd ids-dashboard
```

2. **Create virtual environment**:
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Run development server**:
```bash
# Windows (Admin)
python app.py

# Linux/Mac (sudo)
sudo python3 app.py
```

5. **Access application**:
- Navigate to `http://localhost:5000`

---

## File Organization

### Backend Files

**[app.py](app.py)** - Main Flask application
- Lines 1-30: Imports and Flask setup
- Lines 32-50: Global variables & configuration
- Lines 52-150: Threat classification & packet processing
- Lines 152-200: Packet capture Thread function
- Lines 202-250: Flask routes (pages)
- Lines 252-350: Capture control endpoints
- Lines 352-450: Data retrieval endpoints
- Lines 452-550: File upload/analysis endpoints
- Lines 552-600: Export & statistics endpoints
- Line 602: Server startup

### Frontend Files

**[templates/index.html](templates/index.html)** - Dashboard page
- Navigation sidebar
- Control buttons section
- Summary statistics cards
- Filters section
- Packets table
- Reports/charts section

**[templates/analysis.html](templates/analysis.html)** - Analysis page
- File upload area
- Drag-drop support
- Analysis results section
- Charts and statistics
- Export functionality

**[static/style.css](static/style.css)** - Styling
- ~40 CSS rulesets
- Dark theme variables
- Responsive media queries
- Component-specific styling

**[static/script.js](static/script.js)** - Client-side logic
- Chart initialization
- API communication
- Filtering & updates
- User interactions
- Notification system

---

## Making Changes

### Adding a New API Endpoint

1. **Create the route handler** in app.py:

```python
@app.route('/api/new_endpoint', methods=['GET', 'POST'])
def new_endpoint():
    """Description of what this endpoint does"""
    try:
        # Get parameters
        param1 = request.args.get('param1', '')
        
        # Process data
        result = process_data(param1)
        
        # Return JSON response
        return jsonify({
            'status': 'success',
            'data': result
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500
```

2. **Call from frontend** in script.js or HTML:

```javascript
fetch('/api/new_endpoint?param1=value')
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            console.log(data.data);
        }
    });
```

### Adding a New Chart

1. **Create canvas element** in HTML:

```html
<div class="chart-container">
    <h3>New Chart</h3>
    <canvas id="myNewChart"></canvas>
</div>
```

2. **Initialize chart** in script.js:

```javascript
function initializeCharts() {
    // ... existing charts ...
    
    const ctx = document.getElementById('myNewChart').getContext('2d');
    const myChart = new Chart(ctx, {
        type: 'bar',  // or 'pie', 'line', 'doughnut', etc.
        data: {
            labels: ['Label1', 'Label2'],
            datasets: [{
                label: 'Dataset',
                data: [10, 20],
                backgroundColor: ['#FF6384', '#36A2EB']
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    labels: { color: '#e0e6ff' }
                }
            }
        }
    });
}
```

### Modifying Threat Classification

Edit the `classify_threat()` function in app.py:

```python
def classify_threat(packet_info):
    threat_level = "LOW"
    threat_reasons = []
    
    # Add your custom classification logic
    if packet_info.get('size') > 5000:  # Custom size threshold
        threat_level = "HIGH"
        threat_reasons.append("Very large packet detected")
    
    # Check custom detection rules
    if check_custom_pattern(packet_info):
        threat_level = "MODERATE"
        threat_reasons.append("Custom pattern detected")
    
    return threat_level, threat_reasons

def check_custom_pattern(packet_info):
    """Your custom detection logic here"""
    # Example: Check for specific port sequences
    # Example: Detect protocol anomalies
    # Example: Check for malformed headers
    return False  # or True if pattern detected
```

### Adding Persistent Storage

Replace in-memory storage with database:

```python
# Install: pip install Flask-SQLAlchemy
from flask_sqlalchemy import SQLAlchemy

app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://user:pass@localhost/ids_db'
db = SQLAlchemy(app)

class CapturedPacket(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime)
    src_ip = db.Column(db.String(45))
    dst_ip = db.Column(db.String(45))
    protocol = db.Column(db.String(10))
    src_port = db.Column(db.Integer)
    dst_port = db.Column(db.Integer)
    size = db.Column(db.Integer)
    threat_level = db.Column(db.String(20))
    threat_reasons = db.Column(db.JSON)

# Save packet
packet = CapturedPacket(
    src_ip=packet_info['src_ip'],
    # ... other fields ...
)
db.session.add(packet)
db.session.commit()

# Query packets
packets = CapturedPacket.query.filter_by(threat_level='HIGH').all()
```

### Adding User Authentication

```python
# Install: pip install Flask-Login Flask-WTF
from flask_login import LoginManager, UserMixin, login_required

login_manager = LoginManager()
login_manager.init_app(app)

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True)
    password = db.Column(db.String(255))
    role = db.Column(db.String(20))  # 'admin', 'analyst', 'viewer'

@app.route('/login', methods=['POST'])
def login():
    # Authenticate user
    user = User.query.filter_by(username=request.form['username']).first()
    if user and check_password(user.password, request.form['password']):
        login_user(user)
        return redirect('/')
    return 'Invalid credentials'

@app.route('/packets')
@login_required
def get_packets():
    # Existing code...
    # Add: if current_user.role == 'viewer': # Restrict data
    pass
```

### Adding Real-Time Notifications (WebSocket)

```python
# Install: pip install flask-socketio python-socketio
from flask_socketio import SocketIO, emit

socketio = SocketIO(app)

@socketio.on('connect')
def handle_connect():
    print('Client connected')

# Send real-time packet update
def send_packet_update():
    emit('packet_update', {
        'packet': new_packet_info,
        'timestamp': datetime.now().isoformat()
    }, broadcast=True)

# Call in packet_callback()
# if capture_active:
#     send_packet_update()
```

---

## Testing

### Manual Testing

**Test Live Capture:**
1. Start application
2. Generate network traffic (ping, curl, browser)
3. Click "Start Capture" on dashboard
4. Verify packets appear in table
5. Check threat classification
6. Click "Stop Capture"

**Test File Upload:**
1. Prepare a .pcap file
2. Go to Analysis page
3. Upload file
4. Verify analysis completes
5. Check results are displayed

**Test Filtering:**
1. Start capture with some packets
2. Try each filter option
3. Verify filtered results are correct
4. Test combined filters

### Unit Testing

Create `test_app.py`:

```python
import unittest
from app import app, classify_threat

class IdsTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True
    
    def test_packets_endpoint(self):
        response = self.app.get('/packets')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'packets', response.data)
    
    def test_threat_classification(self):
        packet = {
            'src_ip': '1.1.1.1',
            'dst_ip': '2.2.2.2',
            'protocol': 'TCP',
            'src_port': 54321,
            'dst_port': 22,
            'size': 50
        }
        threat_level, reasons = classify_threat(packet)
        self.assertEqual(threat_level, 'HIGH')  # Port 22 is suspicious
    
    def test_start_capture(self):
        response = self.app.post('/start_capture')
        self.assertEqual(response.status_code, 200)

if __name__ == '__main__':
    unittest.main()
```

Run tests:
```bash
python -m pytest test_app.py -v
```

---

## Debugging

### Enable Debug Logging

Add to app.py:

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ids.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Use in functions
logger.debug(f"Processing packet: {packet}")
logger.info(f"Packet captured: {packet_info['src_ip']}")
logger.error(f"Error processing: {str(e)}")
```

### Browser Developer Tools

1. Open browser console: `F12`
2. Check for JavaScript errors
3. Monitor network requests (Network tab)
4. View network traffic and responses

### Python Debugger

Add breakpoint:
```python
import pdb
pdb.set_trace()  # Execution pauses here
```

Or use IDE debugger (VS Code, PyCharm, etc.)

### Check Application Logs

```bash
# Tail logs
tail -f ids.log

# Search for errors
grep ERROR ids.log

# Print last 50 lines
tail -50 ids.log
```

---

## Performance Optimization

### Memory Usage

**Profile memory:**
```python
from memory_profiler import profile

@profile
def packet_callback(packet):
    # Function body
    pass
```

**Reduce buffer size:**
```python
if len(captured_packets) > 250:  # Reduce from 500
    captured_packets.pop()
```

### Network Requests

**Reduce update frequency:**
```javascript
// Change from 2000ms to 5000ms
setInterval(updatePackets, 5000);
```

**Batch requests:**
```javascript
// Instead of multiple requests, combine into one
fetch('/packets?protocol=TCP&threat=HIGH&ip=192.168.1')
```

### Database Queries

**Add indexes:**
```python
class CapturedPacket(db.Model):
    # ...
    __table_args__ = (
        db.Index('idx_threat_level', 'threat_level'),
        db.Index('idx_src_ip', 'src_ip'),
    )
```

**Use pagination:**
```python
packets = CapturedPacket.query.paginate(page=1, per_page=100)
```

---

## Deployment

### Docker Setup

Create `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "app.py"]
```

Build and run:
```bash
docker build -t ids-dashboard .
docker run -p 5000:5000 ids-dashboard
```

### Production Server (Gunicorn)

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### HTTPS Setup

```python
# Using SSL certificates
if __name__ == '__main__':
    app.run(
        ssl_context=('cert.pem', 'key.pem'),
        host='0.0.0.0',
        port=5000
    )
```

---

## Version Control

### Git Workflow

```bash
# Create feature branch
git checkout -b feature/new-threat-detection

# Make changes
git add .
git commit -m "Add new threat detection rules"

# Push and create pull request
git push origin feature/new-threat-detection
```

### .gitignore

Already configured to ignore:
- `__pycache__/`
- `*.pyc`
- `venv/`
- `.env`
- `uploads/` (optional)

---

## Common Tasks

### Task: Add Custom Port to Suspicious List

Edit app.py, line 23:
```python
SUSPICIOUS_PORTS = {
    22: "SSH (Brute Force Risk)",
    23: "Telnet",
    3389: "RDP",
    8080: "Custom HTTP Service",  # Add this
    # ... rest of ports
}
```

### Task: Change Dashboard Refresh Rate

Edit static/script.js, line ~37:
```javascript
setInterval(updatePackets, 3000);  // Change 2000 to 3000 (3 seconds)
```

### Task: Add New Filter Type

1. Add HTML input in templates/index.html
2. Add JavaScript event listener in script.js
3. Modify Flask endpoint to accept new filter parameter
4. Add backend filtering logic in app.py

### Task: Disable Capture Thread

Comment out threading in app.py:
```python
# capture_thread = threading.Thread(target=sniff_packets, daemon=True)
# capture_thread.start()
# If using synchronous sniffing instead:
sniff_packets()  # Blocks Flask
```

---

## Extension Ideas

### 1. Machine Learning Detection
- Train model on normal traffic
- Detect anomalies automatically
- Update threat classification dynamically

### 2. Database Integration
- Store packets persistently
- Historical analysis
- Trend detection

### 3. Real-Time Alerts
- WebSocket notifications
- Email/SMS alerts
- Slack integration

### 4. Advanced Analytics
- Heatmaps of network activity
- Automated reports
- Predictive analysis

### 5. Multi-Interface Capture
- Capture from multiple NICs
- Aggregate statistics
- Cross-interface correlation

### 6. Protocol-Specific Analysis
- DNS query analysis
- HTTP request inspection
- TLS/SSL certificate validation

### 7. GeoIP Integration
- Map source IPs to locations
- Geographic threat visualization
- Bypass detection

### 8. Network Baseline
- Learn normal traffic patterns
- Detect deviations
- Automated alerting on anomalies

---

## Testing New Features

1. **Create feature branch**: `git checkout -b feature/xyz`
2. **Make changes**: Edit files
3. **Test locally**: Run and verify
4. **Create unit tests**: Add test cases
5. **Test suite**: Run all tests
6. **Code review**: Get feedback
7. **Merge**: Integrate to main

---

## Resources

| Resource | Type |
|----------|------|
| [Flask Documentation](https://flask.palletsprojects.com/) | Docs |
| [Scapy Documentation](https://scapy.readthedocs.io/) | Docs |
| [Chart.js Guide](https://www.chartjs.org/) | Guide |
| [MDN Web Docs](https://developer.mozilla.org/) | Reference |
| [Python Security](https://owasp.org/www-project-top-ten/) | Best Practices |

---

## Support

- Check [README.md](README.md) for general info
- Check [API_REFERENCE.md](API_REFERENCE.md) for endpoints
- Check [ARCHITECTURE.md](ARCHITECTURE.md) for design details
- Review existing code comments
- Use browser console for frontend debugging

---

**Happy developing! 🚀**

---

**Document Version**: 1.0
**Last Updated**: April 15, 2025
