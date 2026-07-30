# IDS Dashboard - API Reference

Complete documentation for all REST API endpoints in the IDS Dashboard.

---

## Base URL

```
http://localhost:5000
```

### Environment Variables
- `DEBUG`: Set to `False` in production
- `HOST`: Default `127.0.0.1` (localhost only)
- `PORT`: Default `5000`

---

## Endpoints

### 1. Pages

#### GET /
**Description**: Load the main dashboard page

**Response**: HTML page (index.html)

**Status Codes**:
- `200` - Success

**Example**:
```bash
curl http://localhost:5000/
```

---

#### GET /analysis
**Description**: Load the PCAP analysis page

**Response**: HTML page (analysis.html)

**Status Codes**:
- `200` - Success

**Example**:
```bash
curl http://localhost:5000/analysis
```

---

### 2. Packet Capture Control

#### POST /start_capture
**Description**: Start live packet capture on the default interface

**Request Body**: None (JSON POST)

**Response**:
```json
{
  "status": "success",
  "message": "Packet capture started"
}
```

**Status Codes**:
- `200` - Capture started successfully
- `400` - Capture already running
- `500` - Error starting capture

**Example**:
```bash
curl -X POST http://localhost:5000/start_capture
```

**Notes**:
- Requires administrator/root privileges
- Creates a daemon thread for sniffing
- Resets packet buffer and statistics
- Multiple calls while capturing return 400

---

#### POST /stop_capture
**Description**: Stop the active packet capture

**Request Body**: None (JSON POST)

**Response**:
```json
{
  "status": "success",
  "message": "Packet capture stopped"
}
```

**Status Codes**:
- `200` - Capture stopped successfully
- `500` - Error stopping capture

**Example**:
```bash
curl -X POST http://localhost:5000/stop_capture
```

**Notes**:
- Sets `capture_active` flag to False
- Thread exits gracefully
- Captured packets remain in buffer

---

### 3. Packet Data Retrieval

#### GET /packets
**Description**: Retrieve captured packets with optional filtering

**Query Parameters**:
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `protocol` | string | "ALL" | Filter by protocol: TCP, UDP, ICMP, Other |
| `threat` | string | "ALL" | Filter by threat level: LOW, MODERATE, HIGH |
| `ip` | string | "" | Filter by IP address (source or destination) |

**Response**:
```json
{
  "packets": [
    {
      "timestamp": "2025-04-15 10:30:45",
      "src_ip": "192.168.1.100",
      "dst_ip": "8.8.8.8",
      "protocol": "TCP",
      "src_port": 54321,
      "dst_port": 443,
      "size": 64,
      "threat_level": "LOW",
      "threat_reasons": []
    },
    {
      "timestamp": "2025-04-15 10:30:46",
      "src_ip": "192.168.1.50",
      "dst_ip": "192.168.1.1",
      "protocol": "UDP",
      "src_port": 53,
      "dst_port": 12345,
      "size": 512,
      "threat_level": "MODERATE",
      "threat_reasons": ["Repeated requests from source IP"]
    }
  ],
  "total": 150,
  "stats": {
    "low": 140,
    "moderate": 8,
    "high": 2,
    "protocols": {
      "TCP": 100,
      "UDP": 40,
      "ICMP": 10
    }
  },
  "capturing": true
}
```

**Status Codes**:
- `200` - Success
- `500` - Error retrieving packets

**Examples**:
```bash
# Get all packets
curl http://localhost:5000/packets

# Filter by protocol
curl "http://localhost:5000/packets?protocol=TCP"

# Filter by threat level
curl "http://localhost:5000/packets?threat=HIGH"

# Filter by IP address
curl "http://localhost:5000/packets?ip=192.168.1.100"

# Combined filters
curl "http://localhost:5000/packets?protocol=TCP&threat=HIGH&ip=192.168.1"
```

**Notes**:
- Maximum 500 packets in buffer
- Filtering is case-insensitive for protocol/threat
- IP filter searches both source and destination
- Stats represent ALL captured packets, not just filtered ones

---

### 4. File Operations

#### POST /upload
**Description**: Upload a PCAP file for analysis

**Request**:
- Content-Type: `multipart/form-data`
- File parameter: `file` (required, .pcap only)

**Response**:
```json
{
  "status": "success",
  "message": "File uploaded successfully",
  "filename": "capture.pcap"
}
```

**Status Codes**:
- `200` - File uploaded successfully
- `400` - No file provided or invalid file type
- `500` - Error saving file

**Example**:
```bash
curl -X POST -F "file=@capture.pcap" http://localhost:5000/upload
```

**Errors**:
```json
{
  "status": "error",
  "message": "Only .pcap files are supported"
}
```

**Notes**:
- File must have `.pcap` extension
- File saved to `uploads/` directory
- Maximum file size depends on disk space
- Filenames preserved as-is (sanitization recommended for production)

---

#### POST /analyze
**Description**: Analyze an uploaded PCAP file

**Request**:
- Content-Type: `application/json`

**Request Body**:
```json
{
  "filename": "capture.pcap"
}
```

**Response**:
```json
{
  "status": "success",
  "packets": [
    {
      "timestamp": "2025-04-15 10:30:45",
      "src_ip": "192.168.1.100",
      "dst_ip": "8.8.8.8",
      "protocol": "TCP",
      "src_port": 54321,
      "dst_port": 443,
      "size": 64,
      "threat_level": "LOW",
      "threat_reasons": []
    }
  ],
  "total": 5000,
  "stats": {
    "low": 4500,
    "moderate": 400,
    "high": 100,
    "protocols": {
      "TCP": 3000,
      "UDP": 1500,
      "ICMP": 500
    }
  }
}
```

**Status Codes**:
- `200` - Analysis successful
- `400` - No filename provided
- `404` - File not found
- `500` - Error reading or analyzing file

**Example**:
```bash
curl -X POST http://localhost:5000/analyze \
  -H "Content-Type: application/json" \
  -d '{"filename": "capture.pcap"}'
```

**Errors**:
```json
{
  "status": "error",
  "message": "Error reading PCAP file: [error details]"
}
```

**Notes**:
- Must upload file first with `/upload` endpoint
- Returns first 100 packets (configurable in code)
- `total` field contains total packets in file
- Analysis with same threat classification rules as live capture
- Large files may take seconds to analyze

---

### 5. Data Export

#### GET /export_csv
**Description**: Export captured packets to CSV format

**Query Parameters**:
Same as `/packets` endpoint (protocol, threat, ip)

**Response**:
- Content-Type: `text/csv`
- Content-Disposition: `attachment; filename=packets.csv`

**CSV Format**:
```csv
timestamp,src_ip,dst_ip,protocol,src_port,dst_port,size,threat_level
2025-04-15 10:30:45,192.168.1.100,8.8.8.8,TCP,54321,443,64,LOW
2025-04-15 10:30:46,192.168.1.50,192.168.1.1,UDP,53,12345,512,MODERATE
```

**Status Codes**:
- `200` - CSV generated and downloaded
- `500` - Error generating CSV

**Examples**:
```bash
# Export all packets
curl http://localhost:5000/export_csv > all_packets.csv

# Export only HIGH threat packets
curl "http://localhost:5000/export_csv?threat=HIGH" > threats.csv

# Export TCP traffic from specific IP
curl "http://localhost:5000/export_csv?protocol=TCP&ip=192.168.1" > tcp_packets.csv
```

**Notes**:
- CSV filename: `packets.csv`
- Column headers included
- Respects current filters
- Browser automatically downloads file

---

### 6. Statistics

#### GET /stats
**Description**: Get overall system statistics

**Response**:
```json
{
  "total_packets": 150,
  "threats": {
    "low": 140,
    "moderate": 8,
    "high": 2
  },
  "protocols": {
    "TCP": 100,
    "UDP": 40,
    "ICMP": 10
  },
  "capturing": true
}
```

**Status Codes**:
- `200` - Success
- `500` - Error retrieving stats

**Example**:
```bash
curl http://localhost:5000/stats
```

**Notes**:
- `capturing` boolean indicates if capture is active
- Stats are cumulative for current capture session
- Resets when starting a new capture session

---

## Error Handling

All error responses follow this format:

```json
{
  "status": "error",
  "message": "Descriptive error message"
}
```

### Common HTTP Status Codes

| Code | Meaning | Common Causes |
|------|---------|--------------|
| 200 | OK | Request successful |
| 400 | Bad Request | Missing/invalid parameters |
| 404 | Not Found | File/resource not found |
| 500 | Server Error | Backend processing error |

---

## Rate Limiting

Currently NOT implemented. For production, consider:
- Rate limit by IP address
- Limit concurrent connections
- Implement request throttling
- Use token-based authentication

---

## Authentication

Currently NOT implemented. For production, add:
- JWT tokens or session-based auth
- User roles and permissions
- API key validation

---

## CORS

Currently NOT configured. For production:
- Enable specific origins
- Set appropriate headers
- Handle preflight requests

---

## Data Types & Formats

### Timestamp Format
- ISO 8601: `YYYY-MM-DD HH:MM:SS`
- Example: `2025-04-15 10:30:45`

### Protocol Values
- `TCP` - Transmission Control Protocol
- `UDP` - User Datagram Protocol
- `ICMP` - Internet Control Message Protocol
- `Other` - Non-IP protocols
- `Non-IP` - Non-IP layer packets

### Threat Level Values
- `LOW` - Normal traffic (green)
- `MODERATE` - Suspicious activity (yellow)
- `HIGH` - High-risk traffic (red)

### Port Numbers
- Range: 0-65535
- Common: See SUSPICIOUS_PORTS in app.py
- Reserved: 0-1023
- Dynamic: 49152-65535

### IP Address Format
- IPv4: `###.###.###.###`
- Example: `192.168.1.100`

---

## Request/Response Examples

### Example 1: Complete Workflow

```bash
# 1. Start capture
curl -X POST http://localhost:5000/start_capture

# Wait a few seconds...

# 2. Get current packets
curl "http://localhost:5000/packets"

# 3. Filter high threats
curl "http://localhost:5000/packets?threat=HIGH"

# 4. Export results
curl "http://localhost:5000/export_csv?threat=HIGH" > high_threats.csv

# 5. Stop capture
curl -X POST http://localhost:5000/stop_capture

# 6. Get final stats
curl http://localhost:5000/stats
```

### Example 2: File Analysis Workflow

```bash
# 1. Upload file
curl -X POST -F "file=@capture.pcap" http://localhost:5000/upload

# 2. Analyze file
curl -X POST http://localhost:5000/analyze \
  -H "Content-Type: application/json" \
  -d '{"filename": "capture.pcap"}'

# 3. Filter results (via frontend)
# (Results processed in browser)

# 4. Export analysis results (via frontend)
# (CSV generated on frontend)
```

---

## Performance Notes

### Response Times
- GET /packets: 20-50ms
- POST /start_capture: 5-10ms
- GET /stats: 10-20ms
- POST /analyze: 1-30 seconds (depends on file size)

### Throughput
- Packet capture: 1,000+ pps (depending on hardware)
- API requests: 100+ requests/second
- File analysis: ~1,000 packets/second

### Limitations
- Max 500 packets in live buffer
- Max 100 packets displayed in analysis results
- Single-threaded analysis

---

## SDK Examples

### JavaScript (Frontend)

```javascript
// Fetch packets
fetch('/packets?threat=HIGH')
  .then(res => res.json())
  .then(data => console.log(data.packets));

// Start capture
fetch('/start_capture', { method: 'POST' })
  .then(res => res.json())
  .then(data => console.log(data.message));

// Upload file
const formData = new FormData();
formData.append('file', fileInput.files[0]);
fetch('/upload', { method: 'POST', body: formData })
  .then(res => res.json())
  .then(data => console.log(data.filename));
```

### Python (Backend Testing)

```python
import requests

# Start capture
r = requests.post('http://localhost:5000/start_capture')
print(r.json())

# Get packets
r = requests.get('http://localhost:5000/packets?protocol=TCP')
print(r.json()['packets'])

# Upload file
with open('capture.pcap', 'rb') as f:
    files = {'file': f}
    r = requests.post('http://localhost:5000/upload', files=files)
print(r.json())

# Analyze file
r = requests.post(
    'http://localhost:5000/analyze',
    json={'filename': 'capture.pcap'}
)
print(r.json()['total'])
```

### cURL Examples

```bash
# Pretty print JSON
curl -s http://localhost:5000/packets | jq .

# Save response to file
curl http://localhost:5000/export_csv > packets.csv

# Add custom headers
curl -H "X-Custom-Header: value" http://localhost:5000/stats

# Follow redirects
curl -L http://localhost:5000/
```

---

## Webhook/Callback (Future)

Currently not implemented. Could add:
- Real-time threat notifications
- External logging systems
- SIEM integration
- Alert callbacks

---

## Versioning

Current version: **1.0**

No API versioning currently implemented.

---

## Documentation Updates

- Version 1.0: Initial API documentation
- Last Updated: April 15, 2025

---

**For support or questions, refer to README.md and ARCHITECTURE.md**
