from flask import Flask, render_template, request, jsonify, send_file
from scapy.all import sniff, IP, TCP, UDP, ICMP, rdpcap
import threading
import os
import json
from datetime import datetime
from collections import defaultdict
import csv
from io import StringIO
import sys
import joblib
import numpy as np

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'

# Global variables for packet capture management
capture_active = False
captured_packets = []
packet_stats = {
    'total': 0,
    'low': 0,
    'moderate': 0,
    'high': 0,
    'protocols': defaultdict(int),
    'ips': defaultdict(int)
}
capture_thread = None

# Load ML model and preprocessing objects
try:
    ml_model = joblib.load('ml_model.pkl')
    scaler = joblib.load('scaler.pkl')
    protocol_encoder = joblib.load('protocol_encoder.pkl')
    with open('ml_config.json', 'r') as f:
        ml_config = json.load(f)
    ML_AVAILABLE = True
    print("ML model loaded successfully!")
except Exception as e:
    print(f"ML model not available: {e}")
    ML_AVAILABLE = False
    ml_model = None
    scaler = None
    protocol_encoder = None
    ml_config = None

# Suspicious ports indicating potential threats
SUSPICIOUS_PORTS = {
    22: "SSH (Brute Force Risk)",
    23: "Telnet",
    3389: "RDP",
    135: "Windows Admin",
    445: "SMB",
    1433: "SQL Server",
    3306: "MySQL",
    5432: "PostgreSQL",
}

def classify_threat(packet_info):
    """Classify packet threat level based on rules and ML"""
    threat_level = "LOW"
    threat_reasons = []

    # Check packet size (HIGH: >1500 bytes)
    if packet_info.get('size', 0) > 1500:
        threat_level = "HIGH"
        threat_reasons.append("Large packet size")

    # Check for suspicious ports (HIGH)
    if packet_info.get('dst_port') in SUSPICIOUS_PORTS or packet_info.get('src_port') in SUSPICIOUS_PORTS:
        threat_level = "HIGH"
        port = packet_info.get('dst_port') or packet_info.get('src_port')
        threat_reasons.append(f"Suspicious port: {port}")

    # Check for unknown protocols (MODERATE)
    if packet_info.get('protocol') not in ['TCP', 'UDP', 'ICMP', 'IPv4', 'IPv6']:
        threat_level = "MODERATE" if threat_level == "LOW" else threat_level
        threat_reasons.append("Unknown protocol")

    # Check for repeated IP requests (MODERATE)
    if packet_stats['ips'].get(packet_info.get('src_ip'), 0) > 10:
        threat_level = "MODERATE" if threat_level == "LOW" else threat_level
        threat_reasons.append("Repeated requests from source IP")

    # ML-based classification
    if ML_AVAILABLE and ml_model is not None:
        try:
            # Extract features for ML model
            size = packet_info.get('size', 0)
            src_port = packet_info.get('src_port', 0) if isinstance(packet_info.get('src_port'), int) else 0
            dst_port = packet_info.get('dst_port', 0) if isinstance(packet_info.get('dst_port'), int) else 0
            protocol = packet_info.get('protocol', 'Unknown')

            # Encode protocol
            try:
                protocol_encoded = protocol_encoder.transform([protocol])[0]
            except:
                protocol_encoded = 0  # Default for unknown protocols

            # Check if port is suspicious
            is_suspicious_port = 1 if (src_port in SUSPICIOUS_PORTS or dst_port in SUSPICIOUS_PORTS) else 0

            # Create feature array
            features = np.array([[size, src_port, dst_port, protocol_encoded, is_suspicious_port]])

            # Scale features
            features_scaled = scaler.transform(features)

            # Get ML prediction
            ml_prediction = ml_model.predict(features_scaled)[0]
            ml_confidence = ml_model.predict_proba(features_scaled)[0]

            # If ML predicts attack with high confidence, upgrade threat level
            if ml_prediction == 1 and ml_confidence[1] > 0.8:
                if threat_level == "LOW":
                    threat_level = "MODERATE"
                elif threat_level == "MODERATE":
                    threat_level = "HIGH"
                threat_reasons.append(".2f")
            elif ml_prediction == 0 and ml_confidence[0] > 0.9 and threat_level != "HIGH":
                # ML says normal with high confidence, potentially downgrade
                threat_reasons.append(".2f")

        except Exception as e:
            threat_reasons.append(f"ML prediction error: {str(e)}")

    return threat_level, threat_reasons

def packet_callback(packet):
    """Callback function for packet sniffing"""
    if not capture_active:
        return
    
    try:
        packet_info = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'src_ip': 'N/A',
            'dst_ip': 'N/A',
            'protocol': 'Unknown',
            'src_port': 'N/A',
            'dst_port': 'N/A',
            'size': len(packet),
        }
        
        # Extract IP layer information
        if IP in packet:
            packet_info['src_ip'] = packet[IP].src
            packet_info['dst_ip'] = packet[IP].dst
            packet_stats['ips'][packet_info['src_ip']] += 1
            
            # Extract protocol information
            if TCP in packet:
                packet_info['protocol'] = 'TCP'
                packet_info['src_port'] = packet[TCP].sport
                packet_info['dst_port'] = packet[TCP].dport
                packet_stats['protocols']['TCP'] += 1
            elif UDP in packet:
                packet_info['protocol'] = 'UDP'
                packet_info['src_port'] = packet[UDP].sport
                packet_info['dst_port'] = packet[UDP].dport
                packet_stats['protocols']['UDP'] += 1
            elif ICMP in packet:
                packet_info['protocol'] = 'ICMP'
                packet_stats['protocols']['ICMP'] += 1
            else:
                packet_info['protocol'] = 'Other'
                packet_stats['protocols']['Other'] += 1
        else:
            packet_info['protocol'] = 'Non-IP'
        
        # Classify threat level
        threat_level, threat_reasons = classify_threat(packet_info)
        packet_info['threat_level'] = threat_level
        packet_info['threat_reasons'] = threat_reasons
        
        # Update statistics
        packet_stats['total'] += 1
        if threat_level == 'LOW':
            packet_stats['low'] += 1
        elif threat_level == 'MODERATE':
            packet_stats['moderate'] += 1
        elif threat_level == 'HIGH':
            packet_stats['high'] += 1
        
        # Add to captured packets (keep last 500)
        captured_packets.insert(0, packet_info)
        if len(captured_packets) > 500:
            captured_packets.pop()
            
    except Exception as e:
        print(f"Error processing packet: {str(e)}")

def sniff_packets():
    """Sniff packets in a separate thread"""
    global capture_active
    try:
        # Try to sniff from the default interface
        sniff(prn=packet_callback, store=False, stop_filter=lambda x: not capture_active)
    except Exception as e:
        print(f"Sniffing error: {str(e)}")
        capture_active = False

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/analysis')
def analysis():
    """Analysis page for PCAP uploads"""
    return render_template('analysis.html')

@app.route('/about')
def about():
    """About page with team information"""
    return render_template('about.html')

@app.route('/start_capture', methods=['POST'])
def start_capture():
    """Start live packet capture"""
    global capture_active, capture_thread, captured_packets, packet_stats
    
    if capture_active:
        return jsonify({'status': 'error', 'message': 'Capture already running'}), 400
    
    try:
        capture_active = True
        captured_packets = []
        packet_stats = {
            'total': 0,
            'low': 0,
            'moderate': 0,
            'high': 0,
            'protocols': defaultdict(int),
            'ips': defaultdict(int)
        }
        
        # Start sniffing in a separate thread
        capture_thread = threading.Thread(target=sniff_packets, daemon=True)
        capture_thread.start()
        
        return jsonify({'status': 'success', 'message': 'Packet capture started'})
    except Exception as e:
        capture_active = False
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/stop_capture', methods=['POST'])
def stop_capture():
    """Stop live packet capture"""
    global capture_active
    
    try:
        capture_active = False
        return jsonify({'status': 'success', 'message': 'Packet capture stopped'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/packets', methods=['GET'])
def get_packets():
    """Return captured packet data in JSON"""
    try:
        # Get filter parameters
        protocol_filter = request.args.get('protocol', '').upper()
        threat_filter = request.args.get('threat', '').upper()
        ip_filter = request.args.get('ip', '')
        
        filtered_packets = captured_packets
        
        # Apply filters
        if protocol_filter and protocol_filter != 'ALL':
            filtered_packets = [p for p in filtered_packets if p['protocol'] == protocol_filter]
        
        if threat_filter and threat_filter != 'ALL':
            filtered_packets = [p for p in filtered_packets if p['threat_level'] == threat_filter]
        
        if ip_filter:
            filtered_packets = [p for p in filtered_packets if ip_filter in p['src_ip'] or ip_filter in p['dst_ip']]
        
        return jsonify({
            'packets': filtered_packets,
            'total': packet_stats['total'],
            'stats': {
                'low': packet_stats['low'],
                'moderate': packet_stats['moderate'],
                'high': packet_stats['high'],
                'protocols': dict(packet_stats['protocols'])
            },
            'capturing': capture_active
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle PCAP file upload"""
    try:
        if 'file' not in request.files:
            return jsonify({'status': 'error', 'message': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'status': 'error', 'message': 'No file selected'}), 400
        
        if not file.filename.endswith('.pcap'):
            return jsonify({'status': 'error', 'message': 'Only .pcap files are supported'}), 400
        
        # Save the file
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)
        
        return jsonify({
            'status': 'success',
            'message': 'File uploaded successfully',
            'filename': file.filename
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/analyze', methods=['POST'])
def analyze_pcap():
    """Analyze uploaded PCAP file"""
    try:
        data = request.get_json()
        filename = data.get('filename')
        
        if not filename:
            return jsonify({'status': 'error', 'message': 'No filename provided'}), 400
        
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        if not os.path.exists(filepath):
            return jsonify({'status': 'error', 'message': 'File not found'}), 404
        
        # Analyze PCAP file
        packets_list = []
        analysis_stats = {
            'total': 0,
            'low': 0,
            'moderate': 0,
            'high': 0,
            'protocols': defaultdict(int),
            'by_time': defaultdict(int)
        }
        
        try:
            pcap_packets = rdpcap(filepath)
            
            for packet in pcap_packets:
                packet_info = {
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'src_ip': 'N/A',
                    'dst_ip': 'N/A',
                    'protocol': 'Unknown',
                    'src_port': 'N/A',
                    'dst_port': 'N/A',
                    'size': len(packet),
                }
                
                # Extract IP layer information
                if IP in packet:
                    packet_info['src_ip'] = packet[IP].src
                    packet_info['dst_ip'] = packet[IP].dst
                    
                    # Extract protocol information
                    if TCP in packet:
                        packet_info['protocol'] = 'TCP'
                        packet_info['src_port'] = packet[TCP].sport
                        packet_info['dst_port'] = packet[TCP].dport
                        analysis_stats['protocols']['TCP'] += 1
                    elif UDP in packet:
                        packet_info['protocol'] = 'UDP'
                        packet_info['src_port'] = packet[UDP].sport
                        packet_info['dst_port'] = packet[UDP].dport
                        analysis_stats['protocols']['UDP'] += 1
                    elif ICMP in packet:
                        packet_info['protocol'] = 'ICMP'
                        analysis_stats['protocols']['ICMP'] += 1
                    else:
                        packet_info['protocol'] = 'Other'
                        analysis_stats['protocols']['Other'] += 1
                else:
                    packet_info['protocol'] = 'Non-IP'
                
                # Classify threat level
                threat_level, threat_reasons = classify_threat(packet_info)
                packet_info['threat_level'] = threat_level
                packet_info['threat_reasons'] = threat_reasons
                
                # Update statistics
                analysis_stats['total'] += 1
                if threat_level == 'LOW':
                    analysis_stats['low'] += 1
                elif threat_level == 'MODERATE':
                    analysis_stats['moderate'] += 1
                elif threat_level == 'HIGH':
                    analysis_stats['high'] += 1
                
                packets_list.append(packet_info)
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Error reading PCAP file: {str(e)}'
            }), 500
        
        return jsonify({
            'status': 'success',
            'packets': packets_list[:100],  # Return first 100 packets
            'total': len(packets_list),
            'stats': {
                'low': analysis_stats['low'],
                'moderate': analysis_stats['moderate'],
                'high': analysis_stats['high'],
                'protocols': dict(analysis_stats['protocols'])
            }
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/export_csv', methods=['GET'])
def export_csv():
    """Export captured packets to CSV"""
    try:
        output = StringIO()
        writer = csv.DictWriter(output, fieldnames=[
            'timestamp', 'src_ip', 'dst_ip', 'protocol', 
            'src_port', 'dst_port', 'size', 'threat_level'
        ])
        writer.writeheader()
        
        for packet in captured_packets:
            writer.writerow({
                'timestamp': packet.get('timestamp'),
                'src_ip': packet.get('src_ip'),
                'dst_ip': packet.get('dst_ip'),
                'protocol': packet.get('protocol'),
                'src_port': packet.get('src_port'),
                'dst_port': packet.get('dst_port'),
                'size': packet.get('size'),
                'threat_level': packet.get('threat_level')
            })
        
        return output.getvalue(), 200, {
            'Content-Disposition': 'attachment; filename=packets.csv',
            'Content-Type': 'text/csv'
        }
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/stats', methods=['GET'])
def get_stats():
    """Get overall statistics"""
    try:
        return jsonify({
            'total_packets': packet_stats['total'],
            'threats': {
                'low': packet_stats['low'],
                'moderate': packet_stats['moderate'],
                'high': packet_stats['high']
            },
            'protocols': dict(packet_stats['protocols']),
            'capturing': capture_active
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
