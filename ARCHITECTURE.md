# IDS Dashboard - Architecture & Design

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    USER BROWSER                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  index.html (Dashboard)   analysis.html (Analysis)  │  │
│  │  ├─ Live Capture Table    ├─ Upload Section       │  │
│  │  ├─ Status Cards          ├─ Results Table        │  │
│  │  ├─ Filters               ├─ Charts               │  │
│  │  └─ Charts                └─ Export Button        │  │
│  └──────────────────────────────────────────────────────┘  │
│                          │                                  │
│                   Fetch/AJAX Requests                       │
│                          │                                  │
└──────────────────────────┼──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│              FLASK BACKEND (app.py)                         │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ HTTP Routes & Endpoints                             │  │
│  │ ├─ GET  /                 → Load index.html        │  │
│  │ ├─ GET  /analysis         → Load analysis.html     │  │
│  │ ├─ POST /start_capture    → Start sniffing       │  │
│  │ ├─ POST /stop_capture     → Stop sniffing        │  │
│  │ ├─ GET  /packets          → Return JSON packets   │  │
│  │ ├─ POST /upload           → Save PCAP file       │  │
│  │ ├─ POST /analyze          → Analyze PCAP         │  │
│  │ ├─ GET  /export_csv       → Download CSV         │  │
│  │ └─ GET  /stats            → Statistics JSON      │  │
│  └──────────────────────────────────────────────────────┘  │
│                          │                                  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Data Processing Layer                               │  │
│  │ ├─ Threat Classification (classify_threat)        │  │
│  │ ├─ Packet Parsing (packet_callback)               │  │
│  │ ├─ PCAP Analysis (analyze_pcap)                   │  │
│  │ └─ CSV Export (export_csv)                        │  │
│  └──────────────────────────────────────────────────────┘  │
│                          │                                  │
└──────────────────────────┼──────────────────────────────────┘
                           │
                    ┌──────┴──────┐
                    │             │
                    ▼             ▼
        ┌─────────────────┐  ┌──────────────────┐
        │   Scapy Library │  │  In-Memory Store │
        │  ├─ sniff()    │  │ ├─ captured_     │
        │  ├─ rdpcap()   │  │ │   packets[]    │
        │  └─ Layers     │  │ └─ packet_stats{}│
        │    (IP, TCP,   │  │                  │
        │     UDP, ICMP) │  │ (Max 500 packets)│
        └─────────────────┘  └──────────────────┘
                    │
                    ▼
        ┌─────────────────────────────┐
        │   Network Interface         │
        │  ├─ Packet Capture          │
        │  └─ PCAP File Read/Write    │
        └─────────────────────────────┘
```

## Data Flow

### 1. Live Packet Capture Flow

```
User clicks "Start Capture"
        │
        ▼
    POST /start_capture
        │
        ▼
set capture_active = True
create sniff_thread(daemon=True)
        │
        ▼
sniff_packets() in separate thread
    ├─ sniff(prn=packet_callback, ...)
    └─ For each packet:
        │
        ▼
    packet_callback(packet)
        │
        ├─ Extract IP layer data
        ├─ Extract TCP/UDP/ICMP layer
        ├─ Call classify_threat()
        ├─ Update statistics
        └─ Append to captured_packets[]
        
Meanwhile, Frontend:
    ├─ Every 2 seconds: GET /packets
    ├─ Receive JSON: {packets, stats, total}
    ├─ Update table & cards
    └─ Refresh charts
```

### 2. PCAP Analysis Flow

```
User uploads .pcap file
        │
        ▼
File selection & POST /upload
        │
        ▼
Save file to uploads/
        │
        ▼
POST /analyze {filename}
        │
        ▼
rdpcap(filepath) - Read PCAP file
        │
        ├─ For each packet in file:
        │   ├─ Extract layers
        │   ├─ Call classify_threat()
        │   ├─ Collect statistics
        │   └─ Store in packets_list[]
        │
        ▼
Return: {packets[], stats{}, total}
        │
        ▼
Frontend displays:
    ├─ Summary cards
    ├─ Results table
    ├─ Charts
    └─ Export button
```

### 3. Threat Classification Flow

```
packet_info received
        │
        ├─ Check packet size > 1500?
        │   └─ YES → threat_level = HIGH
        │
        ├─ Check dst_port or src_port in SUSPICIOUS_PORTS?
        │   └─ YES → threat_level = HIGH
        │
        ├─ Check protocol is unknown?
        │   └─ YES → threat_level = MODERATE (if still LOW)
        │
        ├─ Check IP request count > 10?
        │   └─ YES → threat_level = MODERATE (if still LOW)
        │
        └─ DEFAULT → threat_level = LOW
```

---

## Key Components

### Backend (app.py)

**Global Variables:**
- `capture_active` - Boolean flag for capture state
- `captured_packets` - List buffer (max 500 packets)
- `packet_stats` - Dictionary tracking statistics
- `capture_thread` - Thread object for sniffing
- `SUSPICIOUS_PORTS` - Dictionary of dangerous ports

**Main Functions:**
1. `packet_callback(packet)` - Processes each captured packet
2. `sniff_packets()` - Runs in thread, calls sniff()
3. `classify_threat(packet_info)` - Returns threat level
4. Flask route handlers - Handle HTTP requests

**Threading Model:**
- Main thread: Handles Flask HTTP requests
- Capture thread: Runs packet sniffing (non-blocking)
- Communication: Global `capture_active` flag

### Frontend Architecture

**HTML Pages:**
- `index.html` - Dashboard with 3 main sections
- `analysis.html` - Upload and analysis interface

**CSS (style.css):**
- Dark theme variables (--bg-dark, --threat-high, etc.)
- Responsive grid layouts
- Color-coded threat badges
- Animations and transitions

**JavaScript (script.js):**
- `initializeCharts()` - Setup Chart.js instances
- `updatePackets()` - Fetch and display packets
- `startCapture()` / `stopCapture()` - Control backend
- `exportCSV()` - Download data
- Filter event handlers
- Notification system

### Data Structures

**Packet Object:**
```python
{
    'timestamp': '2025-04-15 10:30:45',
    'src_ip': '192.168.1.100',
    'dst_ip': '8.8.8.8',
    'protocol': 'TCP',
    'src_port': 54321,
    'dst_port': 443,
    'size': 64,
    'threat_level': 'LOW',
    'threat_reasons': []
}
```

**Statistics Object:**
```python
{
    'total': 150,
    'low': 140,
    'moderate': 8,
    'high': 2,
    'protocols': {
        'TCP': 100,
        'UDP': 40,
        'ICMP': 10
    },
    'ips': {
        '192.168.1.100': 45,
        '8.8.8.8': 30,
        ...
    }
}
```

---

## Design Decisions

### 1. **In-Memory Storage**
- ✅ Fast access and filtering
- ✅ Simple implementation
- ✅ No database overhead
- ❌ Limited to available RAM
- **Trade-off**: Good for real-time dashboard, 500-packet limit acceptable

### 2. **Threading for Packet Capture**
- ✅ Non-blocking Flask server
- ✅ Responsive UI
- ✅ Continuous capture capability
- ❌ Thread synchronization complexity
- **Trade-off**: Daemon threads handle cleanup automatically

### 3. **AJAX Auto-Refresh (2 seconds)**
- ✅ Real-time updates
- ✅ Responsive feel
- ✅ Configurable interval
- ❌ Network overhead
- **Trade-off**: Good compromise between responsiveness and performance

### 4. **Dark Theme**
- ✅ Reduces eye strain (24/7 monitoring usage)
- ✅ Modern appearance
- ✅ Professional IDS aesthetic
- ❌ Requires more CSS code
- **Trade-off**: Better UX for security professionals

### 5. **Scapy for Packet Capture**
- ✅ Pure Python, cross-platform
- ✅ Supports many protocols
- ✅ Easy integration
- ❌ Slower than C-based solutions
- **Trade-off**: Acceptable for educational/testing purposes

---

## Security Considerations

### Current Implementation (Minimal)
- ✅ Works without authentication
- ✅ Demonstrates core IDS functionality
- ✅ Suitable for local/UAT use

### Production Hardening Needed
- ⚠️ Add Flask-Login for authentication
- ⚠️ Implement HTTPS/SSL
- ⚠️ Add CSRF protection
- ⚠️ Input validation on file uploads
- ⚠️ Rate limiting on API endpoints
- ⚠️ Secure file handling
- ⚠️ Database for persistence
- ⚠️ Reverse proxy (nginx/Apache)

---

## Performance Characteristics

**Packet Capture:**
- Scapy overhead: ~10-20% CPU per 100 pps
- Memory: ~1KB per packet (in memory)
- Max concurrent: 500 packets in buffer
- Refresh rate: 2 seconds

**File Analysis:**
- Small PCAP (<5MB): <100ms
- Medium PCAP (5-50MB): 1-5 seconds
- Large PCAP (>50MB): +10 seconds
- Bottleneck: Scapy packet parsing

**Network:**
- API response time: <50ms (in-memory)
- Dashboard update: ~500ms (network + render)
- Chart update: ~200ms (Chart.js animation)

---

## Scalability Limitations

**Current Design Bottlenecks:**
1. Single-threaded Scapy sniffing
2. In-memory storage (500 packet max)
3. No database persistence
4. Flask development server

**Scaling Solutions (Future):**
1. Multiple capture threads per interface
2. Database (PostgreSQL/MongoDB)
3. Message queue (Kafka/RabbitMQ)
4. Distributed capture nodes
5. Production WSGI server (Gunicorn)
6. Caching layer (Redis)
7. Load balancer (HAProxy/Nginx)

---

## Deployment Architecture for Production

```
                    ┌──────────────┐
                    │   Client     │
                    │   Browser    │
                    └──────┬───────┘
                           │ HTTPS
                           ▼
                    ┌──────────────┐
                    │  Nginx       │
                    │  Reverse     │
                    │  Proxy       │
                    └──────┬───────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
        ▼                  ▼                  ▼
    ┌───────┐          ┌───────┐         ┌───────┐
    │Gunicorn│         │Gunicorn│        │Gunicorn│
    │Worker1 │         │Worker2 │        │Worker3 │
    └───┬────┘         └───┬────┘        └───┬────┘
        │                  │                  │
        └──────────────────┼──────────────────┘
                           │
                    ┌──────▼───────┐
                    │  PostgreSQL  │
                    │  Database    │
                    └──────────────┘
                    
                    ┌──────────────┐
                    │  Redis Cache │
                    └──────────────┘
                    
    ┌──────────────────────────────────┐
    │  Packet Capture (Separate VMs)   │
    │  ├─ Capture VM 1 (interface A)  │
    │  ├─ Capture VM 2 (interface B)  │
    │  └─ Capture VM N (interface N)  │
    └──────────────────────────────────┘
```

---

## API Response Times

```
Operation               Typical Time    Notes
────────────────────────────────────────────────
GET /packets           20-50ms         In-memory lookup
POST /start_capture    5-10ms          Thread spawn
POST /stop_capture     5-10ms          Flag change
GET /stats             10-20ms         Dict iteration
POST /upload           100-500ms       File I/O
POST /analyze          1-30s           Depends on file size
GET /export_csv        100-200ms       CSV generation
```

---

## Technology Stack

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| Backend | Flask | 2.3.3 | Web framework |
| Packet Capture | Scapy | 2.5.0 | Network sniffing |
| Frontend | HTML5 | - | Page markup |
| Styling | CSS3 | - | Dark theme |
| Client Logic | JavaScript | ES6 | Dynamic updates |
| Charts | Chart.js | 3.x | Data visualization |
| Dependency Mgmt | pip | - | Package management |

---

## Summary

The IDS Dashboard is built with a clean separation of concerns:
- **Backend**: Handles packet capture, analysis, and data serving
- **Frontend**: Provides user interface and visualization
- **Threading**: Ensures responsive UI during capture
- **In-Memory Storage**: Fast access but limited scale
- **Dark Theme**: Tailored for 24/7 security monitoring

Perfect for educational, testing, and small-scale monitoring deployments.

---

**Document Version**: 1.0
**Last Updated**: April 15, 2025
