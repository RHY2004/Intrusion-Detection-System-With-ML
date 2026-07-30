# IDS Dashboard - Quick Start Guide

## 🚀 Quick Setup (5 Minutes)

### Windows Users

1. **Install WinPcap/Npcap** (required for packet capture):
   - Download: https://nmap.org/npcap/
   - Install with default settings
   - Reboot if prompted

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application** (as Administrator):
   ```bash
   # Option 1: Double-click run_windows.bat
   # Option 2: Command Prompt (as Admin)
   python app.py
   ```

4. **Open in browser**:
   - Navigate to: http://localhost:5000

### Linux/Mac Users

1. **Install libpcap**:
   ```bash
   # Ubuntu/Debian
   sudo apt-get install libpcap-dev
   
   # macOS
   brew install libpcap
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application** (with sudo):
   ```bash
   # Option 1: bash run_linux.sh
   # Option 2: Direct execution
   sudo python3 app.py
   ```

4. **Open in browser**:
   - Navigate to: http://localhost:5000

---

## 📖 User Guide

### Dashboard - Live Capture

**Start Monitoring:**
1. Click "Start Capture" button
2. Packets appear in real-time (updates every 2 seconds)
3. View threat statistics in cards above the table

**Filter Packets:**
- **IP Address** - Type to search packets by IP
- **Protocol** - Select TCP, UDP, ICMP, or Other
- **Threat Level** - Show Low, Moderate, or High threats
- Click "Clear Filters" to reset

**Export Data:**
- Click "Export CSV" to download all packets

**View Reports:**
- Scroll down to see charts:
  - Threat distribution
  - Protocol breakdown
  - Traffic over time

### Analysis - Upload PCAP Files

**Upload File:**
1. Drag & drop a `.pcap` file, or click to browse
2. Click "Upload & Analyze"
3. Wait for processing (progress spinner shown)

**Review Results:**
- View threat cards and charts
- Filter results using dropdowns
- Export to CSV for further analysis

---

## 🔍 Features Checklist

✅ **Backend (Flask)**
- ✅ Live packet capture with `/start_capture`, `/stop_capture`
- ✅ Real-time packet retrieval via `/packets`
- ✅ PCAP file upload with `/upload`
- ✅ File analysis with `/analyze`
- ✅ CSV export with `/export_csv`
- ✅ Threat classification (HIGH/MODERATE/LOW)
- ✅ Threading for non-blocking capture
- ✅ In-memory storage (500 packet buffer)

✅ **Frontend (HTML/CSS/JavaScript)**
- ✅ Dashboard page with live updates
- ✅ Analysis page with file upload
- ✅ Dark theme UI
- ✅ Color-coded threat levels (Green/Yellow/Red)
- ✅ Responsive design
- ✅ Sidebar navigation
- ✅ Interactive filters
- ✅ Summary cards

✅ **Charts & Analytics**
- ✅ Threat level doughnut chart
- ✅ Protocol distribution pie chart
- ✅ Traffic trend line chart
- ✅ CSV export functionality

---

## ⚙️ Configuration

### Adjust Refresh Rate (Default: 2 seconds)

Edit `static/script.js`, line ~37:
```javascript
// Auto-refresh every 2 seconds
setInterval(updatePackets, 2000);  // Change 2000 to desired milliseconds
```

### Adjust Packet Buffer Size (Default: 500)

Edit `app.py`, line ~77:
```python
if len(captured_packets) > 500:  # Change 500 to desired size
    captured_packets.pop()
```

### Add Custom Suspicious Ports

Edit `app.py`, lines 23-31:
```python
SUSPICIOUS_PORTS = {
    22: "SSH (Brute Force Risk)",
    23: "Telnet",
    3389: "RDP",
    # Add your custom ports here
}
```

---

## 🐛 Troubleshooting

### Issue: "Permission denied" error
**Solution**: Run as Administrator (Windows) or with `sudo` (Linux/Mac)

### Issue: No packets captured
**Solution**: 
- Verify network interface is active
- Check if firewall is blocking
- Try with a known network activity (e.g., ping)

### Issue: PCAP file upload fails
**Solution**:
- Ensure file has `.pcap` extension
- Try with a different/smaller PCAP file
- Check if uploads directory is writable

### Issue: Charts not showing
**Solution**:
- Check browser console (F12 > Console tab)
- Verify Chart.js library is loaded
- Clear browser cache and refresh

### Issue: Port 5000 already in use
**Solution**: Change port in `app.py`, last line:
```python
app.run(debug=True, host='127.0.0.1', port=5000)  # Change 5000 to another port
```

---

## 🔒 Security Notes

⚠️ **This is for educational/testing purposes only.**

Before production use:
- ✅ Add authentication system
- ✅ Enable HTTPS/SSL
- ✅ Input validation & sanitization
- ✅ Rate limiting
- ✅ Secure file handling
- ✅ Database integration
- ✅ Run behind reverse proxy

---

## 📝 File Descriptions

| File | Purpose |
|------|---------|
| `app.py` | Flask backend with all API endpoints |
| `templates/index.html` | Dashboard page (live capture) |
| `templates/analysis.html` | Analysis page (PCAP upload) |
| `static/style.css` | Dark theme styling |
| `static/script.js` | Frontend JavaScript logic |
| `requirements.txt` | Python dependencies |
| `run_windows.bat` | Windows startup script |
| `run_linux.sh` | Linux/Mac startup script |
| `uploads/` | PCAP file storage directory |

---

## 📊 Sample Use Cases

### Use Case 1: Monitor Local Network
1. Click "Start Capture"
2. Generate traffic (ping, web browsing, etc.)
3. Observe packets in real-time
4. Identify unusual traffic patterns

### Use Case 2: Analyze Suspicious PCAP
1. Go to Analysis page
2. Upload suspect PCAP file
3. Review threat distribution
4. Export results for investigation

### Use Case 3: Network Baseline
1. Capture normal traffic for 5-10 minutes
2. Export to CSV
3. Use as baseline for comparison
4. Identify deviations in future captures

---

## 📞 Support

For issues:
1. Check this guide's troubleshooting section
2. Review browser console (F12) for JavaScript errors
3. Check terminal output for Python errors
4. Verify all requirements are met

---

**Ready to use! Happy monitoring! 🎯**
