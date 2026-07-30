# Intrusion Detection System (IDS) Dashboard

A fully functional web-based Intrusion Detection System (IDS) Dashboard built with Flask (backend) and HTML/CSS/JavaScript (frontend). The system supports both live packet capture and offline analysis of PCAP files.

## Features

### 🎯 Core Features
- **Live Packet Capture**: Real-time packet sniffing and analysis
- **PCAP File Analysis**: Upload and analyze captured network traffic files
- **Threat Classification**: Automatic threat level detection (Low/Moderate/High)
- **Real-time Dashboard**: Live packet monitoring with auto-refresh every 2 seconds
- **Advanced Filtering**: Filter packets by IP, Protocol, and Threat Level
- **Data Export**: Export captured packets to CSV format
- **Interactive Charts**: Visualizations for threat levels, protocols, and traffic trends

### 🔧 Backend (Flask)

**API Endpoints:**
- `GET /` - Main dashboard page
- `GET /analysis` - Analysis page for PCAP uploads
- `POST /start_capture` - Start live packet capture
- `POST /stop_capture` - Stop packet capture
- `GET /packets` - Retrieve captured packets (with filtering)
- `POST /upload` - Upload PCAP file
- `POST /analyze` - Analyze uploaded PCAP file
- `GET /export_csv` - Export packets to CSV
- `GET /stats` - Get overall statistics

**Threat Classification:**
- **HIGH**: Suspicious ports (SSH-22, Telnet-23, RDP-3389, etc.), Large packets (>1500 bytes)
- **MODERATE**: Unknown protocols, Repeated IP requests (>10 packets)
- **LOW**: Normal traffic

### 💻 Frontend (HTML/CSS/JavaScript)

**Pages:**
1. **Dashboard** - Live packet capture with real-time updates
2. **Analysis** - PCAP file upload and analysis
3. **Reports** - Interactive charts and statistics

**UI Features:**
- Dark theme with navy/black background
- Color-coded threat levels (Green=Low, Yellow=Moderate, Red=High)
- Responsive design (works on laptop screens)
- Sidebar navigation
- Summary cards showing packet statistics
- Advanced filtering system
- Real-time packet table with 500-packet buffer

## Project Structure

```
ids-dashboard/
├── app.py                 # Flask backend application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── templates/
│   ├── index.html        # Dashboard page
│   └── analysis.html     # Analysis page
├── static/
│   ├── style.css         # Styling (dark theme)
│   └── script.js         # JavaScript functionality
└── uploads/              # PCAP file storage
```

## Installation & Setup

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)
- Administrator/root privileges (required for packet sniffing)
- WinPcap or Npcap (for Windows) or libpcap (for Linux/Mac)

### Windows Setup

1. **Install WinPcap or Npcap:**
   - Download from: https://nmap.org/npcap/
   - Follow installation wizard (use WinPcap API compatibility mode)

2. **Install Python Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run as Administrator:**
   - Open Command Prompt as Administrator
   - Navigate to the project directory:
   ```bash
   cd ids-dashboard
   python app.py
   ```

### Linux/Mac Setup

1. **Install libpcap:**
   ```bash
   # Ubuntu/Debian
   sudo apt-get install libpcap-dev
   
   # macOS
   brew install libpcap
   ```

2. **Install Python Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run with sudo (required for packet capture):**
   ```bash
   sudo python app.py
   ```

## Usage

### 1. **Live Packet Capture**

1. Navigate to `http://localhost:5000/`
2. Click **"Start Capture"** button to begin capturing packets
3. Packets will appear in the table with real-time updates (every 2 seconds)
4. View threat statistics in the summary cards
5. Use filters to find specific packets:
   - **IP Filter**: Search by source or destination IP
   - **Protocol Filter**: Filter by TCP, UDP, ICMP, etc.
   - **Threat Filter**: Show only High, Moderate, or Low threat packets
6. Click **"Stop Capture"** when done
7. **Export CSV** to save captured packets

### 2. **PCAP File Analysis**

1. Navigate to `http://localhost:5000/analysis`
2. Drag and drop a `.pcap` file or click to browse
3. Click **"Upload & Analyze"** button
4. Wait for analysis to complete (progress spinner shown)
5. View analysis results:
   - Threat distribution charts
   - Protocol statistics
   - First 100 packets from the file
6. Apply filters to the results
7. Export analysis results to CSV

### 3. **Reports Section**

1. On the Dashboard page, scroll to the **"Threat Analysis Reports"** section
2. View three interactive charts:
   - **Threat Level Distribution** (Doughnut chart)
   - **Protocol Distribution** (Pie chart)
   - **Packet Count Over Time** (Line chart)

## Packet Data Fields

Each captured/analyzed packet contains:
- **Timestamp**: Date and time of packet capture
- **Source IP**: Origin IP address
- **Destination IP**: Target IP address
- **Protocol**: TCP, UDP, ICMP, or Other
- **Src Port**: Source port number
- **Dst Port**: Destination port number
- **Size**: Packet size in bytes
- **Threat Level**: Classification (LOW/MODERATE/HIGH)
- **Threat Reasons**: Specific reasons for threat classification

## Threat Classification Rules

### HIGH Threat
- Packets to/from suspicious ports:
  - SSH (22) - Brute force risk
  - Telnet (23)
  - RDP (3389) - Remote Desktop Protocol
  - Windows Admin ports (135, 445)
  - Database ports (1433, 3306, 5432)
- Packets larger than 1500 bytes

### MODERATE Threat
- Unknown protocols
- Repeated requests from same source IP (>10 packets)

### LOW Threat
- Normal network traffic

## In-Memory Data Storage

- Captured packets are stored in memory (Python list)
- Maximum buffer: 500 recent packets
- Statistics tracked: Total packets, threat counts, protocol distribution, IP frequency
- Data persists during a capture session
- Data resets when starting a new capture session

## Performance Notes

- The dashboard refreshes every 2 seconds during capture
- Supports up to 500 packets in active memory
- Large PCAP files (>100MB) may take longer to analyze
- First 100 packets displayed in analysis results (adjust in code if needed)
- Threading used to prevent Flask from blocking during packet capture

## Troubleshooting

### **Issue: "Permission denied" error when running**
- **Solution**: Run as Administrator (Windows) or use `sudo` (Linux/Mac)

### **Issue: No packets being captured**
- **Solution**: Ensure the correct network interface is being used; may need to specify interface in scapy
- **Solution**: Check if firewall is blocking packet capture

### **Issue: PCAP file analysis fails**
- **Solution**: Ensure the file is a valid PCAP format (.pcap extension)
- **Solution**: Try with a smaller PCAP file first

### **Issue: Charts not displaying**
- **Solution**: Check browser console for JavaScript errors
- **Solution**: Ensure Chart.js library is loaded from CDN

### **Issue: Slow on older hardware**
- **Solution**: Increase the refresh interval in script.js (change 2000 to 3000 or higher)
- **Solution**: Reduce maximum packet buffer size in app.py

## API Response Examples

### GET /packets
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

### POST /analyze
```json
{
  "status": "success",
  "packets": [...],
  "total": 5000,
  "stats": {
    "low": 4500,
    "moderate": 400,
    "high": 100,
    "protocols": {...}
  }
}
```

## Security Considerations

⚠️ **This is a demonstration/educational project and should not be used in production without:**
- Adding authentication and authorization
- Implementing HTTPS/SSL encryption
- Adding input validation and sanitization
- Securing file upload directory
- Implementing rate limiting
- Adding comprehensive logging
- Running behind a reverse proxy (nginx/Apache)

## Technologies Used

- **Backend**: Flask 2.3.3, Scapy 2.5.0
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Charts**: Chart.js 3.x
- **Styling**: Custom CSS with dark theme
- **Architecture**: Threaded packet capture with REST API

## Known Limitations

1. Packet capture requires admin/root privileges
2. Each capture session stores max 500 packets in memory
3. PCAP analysis displays first 100 packets only
4. Single-threaded analysis (one file at a time)
5. No persistent database (in-memory only)
6. No authentication system
7. No user permissions/roles

## Future Enhancements

- Database integration (PostgreSQL/MongoDB)
- Machine learning-based threat detection
- Real-time alerting system
- User authentication and role management
- HTTPS/SSL support
- Dark/light theme toggle
- Advanced search and filtering
- Custom threat rules configuration
- Historical data retention
- REST API documentation (Swagger/OpenAPI)

## License

MIT License - Feel free to use and modify

## Support

For issues or questions, refer to the troubleshooting section or check the browser console for errors.

---

**Last Updated**: April 15, 2025
**Version**: 1.0
**Author**: IDS Dashboard Project
