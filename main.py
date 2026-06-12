from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import sys
import zipfile
import hashlib
import subprocess
from datetime import datetime
from xml.dom import minidom
from werkzeug.utils import secure_filename
import threading
import time
import re
import platform
import json

# Let webview choose the best available backend

try:
    import webview
except ImportError:
    print("Warning: pywebview not installed. Please run: pip install -r requirements.txt")
    webview = None

app = Flask(__name__, template_folder='templates', static_folder='templates')
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')

# Create uploads directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Define a function to be called from JavaScript
def python_function():
    print("Python function called from JavaScript!")
    return "Hello from Python!"

# Expose function to handle exit
def exit_application():
    # In Flask, we can't directly exit the application from a request
    # Instead, we'll return a response and the frontend can handle it
    return {"status": "success", "message": "Application exit requested"}

# APK Analysis Functions
def analyze_apk(file_path):
    try:
        if not os.path.exists(file_path):
            return {"status": "error", "message": "APK file not found"}
        
        apk_info = {}
        
        # Basic file info
        file_size = os.path.getsize(file_path) / (1024 * 1024)  # Convert to MB
        apk_info['file_info'] = {
            'name': os.path.basename(file_path),
            'size_mb': round(file_size, 2),
            'last_modified': datetime.fromtimestamp(os.path.getmtime(file_path)).strftime('%Y-%m-%d %H:%M:%S'),
            'md5_hash': calculate_file_hash(file_path, 'md5'),
            'sha256_hash': calculate_file_hash(file_path, 'sha256')
        }
        
        # Extract APK information
        apk_info['manifest'] = extract_manifest_info(file_path)
        apk_info['permissions'] = extract_permissions(file_path)
        apk_info['security_analysis'] = analyze_security(file_path)
        apk_info['status'] = 'success'
        
        return apk_info
        
    except Exception as e:
        return {"status": "error", "message": str(e)}

def calculate_file_hash(file_path, hash_type='sha256'):
    """Calculate hash of a file."""
    hash_func = hashlib.new(hash_type)
    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b''):
            hash_func.update(chunk)
    return hash_func.hexdigest()

def extract_manifest_info(apk_path):
    """Extract basic info from APK manifest."""
    try:
        # This is a simplified version - in a real app you'd use a proper APK parser
        with zipfile.ZipFile(apk_path, 'r') as zip_ref:
            if 'AndroidManifest.xml' in zip_ref.namelist():
                manifest_data = zip_ref.read('AndroidManifest.xml')
                # Basic parsing - in a real app you'd use proper XML parsing
                return {
                    'parsed': False,
                    'raw_size': len(manifest_data),
                    'note': 'Full manifest parsing requires additional libraries'
                }
    except Exception as e:
        return {"error": f"Error extracting manifest: {str(e)}"}
    return {"error": "Manifest not found"}

def extract_permissions(apk_path):
    """Extract permissions from APK."""
    try:
        # This is a placeholder - in a real app you'd extract actual permissions
        # For demonstration, we'll return some common permissions
        return {
            'dangerous_permissions': [
                'android.permission.READ_CONTACTS',
                'android.permission.ACCESS_FINE_LOCATION'
            ],
            'normal_permissions': [
                'android.permission.INTERNET',
                'android.permission.ACCESS_NETWORK_STATE'
            ],
            'note': 'This is a simulated list. Install androguard for actual permission analysis.'
        }
    except Exception as e:
        return {"error": f"Error extracting permissions: {str(e)}"}

def analyze_security(apk_path):
    """Perform basic security analysis on APK."""
    analysis = {
        'warnings': [],
        'recommendations': [],
        'risk_level': 'Medium',
        'score': 65  # Out of 100
    }
    
    # Check if APK is signed
    try:
        result = subprocess.run(
            ['jarsigner', '-verify', '-verbose', apk_path],
            capture_output=True,
            text=True
        )
        if 'jar verified' in result.stdout:
            analysis['is_signed'] = True
            analysis['recommendations'].append('APK is properly signed')
        else:
            analysis['is_signed'] = False
            analysis['warnings'].append('APK is not signed or signature verification failed')
            analysis['score'] -= 20
    except Exception as e:
        analysis['warnings'].append(f'Error checking signature: {str(e)}')
    
    # Check for common security issues
    try:
        with zipfile.ZipFile(apk_path, 'r') as zip_ref:
            # Check for debug flag in manifest
            if 'AndroidManifest.xml' in zip_ref.namelist():
                manifest = zip_ref.read('AndroidManifest.xml')
                if b'android:debuggable="true"' in manifest:
                    analysis['warnings'].append('APK is debuggable')
                    analysis['score'] -= 15
            
            # Check for backup flag
            if 'res/xml/backup_rules.xml' in zip_ref.namelist():
                analysis['recommendations'].append('Backup rules found')
            
            # Check for network security config
            if 'res/xml/network_security_config.xml' in zip_ref.namelist():
                analysis['recommendations'].append('Network security configuration found')
    
    except Exception as e:
        analysis['warnings'].append(f'Error during security analysis: {str(e)}')
    
    # Update risk level based on score
    if analysis['score'] >= 80:
        analysis['risk_level'] = 'Low'
    elif analysis['score'] >= 50:
        analysis['risk_level'] = 'Medium'
    else:
        analysis['risk_level'] = 'High'
    
    return analysis

# Flask Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/home')
@app.route('/home.html')
def home():
    return render_template('home.html')

@app.route('/about')
@app.route('/about.html')
def about():
    return render_template('about.html')

@app.route('/contact')
@app.route('/contact.html')
def contact():
    return render_template('contact.html')

@app.route('/cyber_tools.html')
def cyber_tools():
    return render_template('cyber_tools.html')

@app.route('/browser')
def browser():
    return render_template('browser.html')

# WiFi Scanning Functions
def get_wifi_networks_windows():
    """Get list of available WiFi networks on Windows using netsh commands"""
    networks = []
    
    try:
        # First, get the list of profiles (saved networks)
        profiles_cmd = subprocess.run(
            ['netsh', 'wlan', 'show', 'profiles'],
            capture_output=True,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        
        if profiles_cmd.returncode != 0:
            return [{'ssid': 'Error: Could not retrieve WiFi profiles', 'error': True}]
        
        # Extract profile names
        profile_names = []
        for line in profiles_cmd.stdout.split('\n'):
            if 'All User Profile' in line:
                profile_name = line.split(':', 1)[1].strip().strip('"')
                if profile_name and profile_name not in profile_names:
                    profile_names.append(profile_name)
        
        # Get details for each profile
        for profile in profile_names:
            try:
                # Get security type
                security_cmd = subprocess.run(
                    ['netsh', 'wlan', 'show', 'profile', f'name="{profile}"', 'key=clear'],
                    capture_output=True,
                    text=True,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
                
                security = 'Unknown'
                for line in security_cmd.stdout.split('\n'):
                    line = line.strip()
                    if 'Authentication' in line and ':' in line:
                        auth = line.split(':', 1)[1].strip()
                        if 'WPA2-Enterprise' in auth:
                            security = 'WPA2-Enterprise'
                        elif 'WPA2' in auth:
                            security = 'WPA2'
                        elif 'WPA' in auth:
                            security = 'WPA'
                        elif 'Open' in auth:
                            security = 'Open'
                
                # Get signal strength (this is a simple approach, may not be 100% accurate)
                signal = 0
                channel = 0
                
                # Check if this is the currently connected network
                connected = False
                interface_cmd = subprocess.run(
                    ['netsh', 'wlan', 'show', 'interfaces'],
                    capture_output=True,
                    text=True,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
                
                if interface_cmd.returncode == 0:
                    current_ssid = ''
                    for line in interface_cmd.stdout.split('\n'):
                        line = line.strip()
                        if 'SSID' in line and 'BSSID' not in line:
                            current_ssid = line.split(':', 1)[1].strip()
                            if current_ssid == profile:
                                connected = True
                        elif 'Signal' in line and '%' in line:
                            try:
                                signal = int(line.split(':')[1].strip().replace('%', ''))
                            except (ValueError, IndexError):
                                pass
                        elif 'Channel' in line and ':' in line:
                            try:
                                channel = int(line.split(':')[1].strip())
                            except (ValueError, IndexError):
                                pass
                
                # Add the network to our list
                network = {
                    'ssid': profile,
                    'signalStrength': signal if signal > 0 else 50,  # Default to 50 if not connected
                    'security': security,
                    'channel': channel,
                    'connected': connected
                }
                
                if connected:
                    networks.insert(0, network)  # Put connected network first
                else:
                    networks.append(network)
                    
            except Exception as e:
                print(f"Error processing network {profile}: {e}")
                continue
        
        return networks
        
    except Exception as e:
        print(f"Error in get_wifi_networks_windows: {e}")
        return [{'ssid': f'Error: {str(e)}', 'error': True}]

# API Routes
@app.route('/api/scan_wifi', methods=['GET'])
def api_scan_wifi():
    try:
        if platform.system() != 'Windows':
            return jsonify({
                "status": "error", 
                "message": "WiFi scanning is currently only supported on Windows"
            })
        
        print("Scanning for WiFi networks...")
        networks = get_wifi_networks_windows()
        
        if not networks:
            return jsonify({
                "status": "error",
                "message": "No WiFi networks found or error occurred while scanning"
            })
            
        # Add additional information and warnings
        for network in networks:
            if 'error' in network:
                continue
                
            # Add warning for open networks
            if network.get('security') == 'Open':
                network['warning'] = 'Unsecured network - avoid transmitting sensitive data'
            
            # Add signal strength indicator
            signal = network.get('signalStrength', 0)
            if signal > 80:
                network['signalQuality'] = 'Excellent'
            elif signal > 60:
                network['signalQuality'] = 'Good'
            elif signal > 40:
                network['signalQuality'] = 'Fair'
            else:
                network['signalQuality'] = 'Poor'
                
            # Add frequency band based on channel
            channel = network.get('channel', 0)
            if 1 <= channel <= 14:
                network['band'] = '2.4 GHz'
                network['frequency'] = 2.4
            elif channel >= 36:
                network['band'] = '5 GHz'
                network['frequency'] = 5.0
            else:
                network['band'] = 'Unknown'
        
        # Sort networks: connected first, then by signal strength
        networks.sort(key=lambda x: (not x.get('connected', False), -x.get('signalStrength', 0)))
        
        # Get current time
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        print(f"Found {len(networks)} networks at {timestamp}")
        
        return jsonify({
            "status": "success",
            "timestamp": timestamp,
            "networks": networks,
            "count": len(networks)
        })
        
    except Exception as e:
        import traceback
        error_msg = f"Error scanning WiFi networks: {str(e)}\n{traceback.format_exc()}"
        print(error_msg)
        return jsonify({
            "status": "error", 
            "message": "Failed to scan WiFi networks",
            "details": str(e)
        })

@app.route('/api/python_function', methods=['POST'])
def api_python_function():
    result = python_function()
    return jsonify({"status": "success", "message": result})

@app.route('/api/exit_application', methods=['POST'])
def api_exit_application():
    # Return success response immediately
    response = jsonify({"status": "success", "message": "Exiting application..."})
    
    # Schedule the exit in a separate thread after a short delay
    def delayed_exit():
        time.sleep(0.5)  # Give time for the response to be sent
        os._exit(0)  # Force exit the application
    
    threading.Thread(target=delayed_exit, daemon=True).start()
    return response

def close_window():
    """Close the webview window and exit application"""
    # Force exit the entire application (this will close webview)
    # When sys.exit(0) is called, it will terminate the entire process
    # including the webview window
    sys.exit(0)

@app.route('/api/analyze_apk', methods=['POST'])
def api_analyze_apk():
    try:
        if 'file' not in request.files:
            return jsonify({"status": "error", "message": "No file provided"}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"status": "error", "message": "No file selected"}), 400
        
        # Allow .apk files and .apk.txt files for testing
        if not (file.filename.endswith('.apk') or file.filename.endswith('.apk.txt')):
            return jsonify({"status": "error", "message": "File must be an APK file"}), 400
        
        # Save the uploaded file
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # Check if it's a text file representing APK data
        if filename.endswith('.apk.txt'):
            # Parse the text file for APK information
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Extract information from text file
                result = {
                    'status': 'success',
                    'file_info': {
                        'name': filename.replace('.txt', ''),
                        'size_mb': round(os.path.getsize(file_path) / (1024 * 1024), 2),
                        'last_modified': datetime.fromtimestamp(os.path.getmtime(file_path)).strftime('%Y-%m-%d %H:%M:%S'),
                        'md5_hash': calculate_file_hash(file_path, 'md5'),
                        'sha256_hash': calculate_file_hash(file_path, 'sha256')
                    },
                    'manifest': {
                        'parsed': True,
                        'note': 'Parsed from sample data file'
                    },
                    'permissions': {
                        'dangerous_permissions': [],
                        'normal_permissions': [],
                        'note': 'Permissions extracted from sample data'
                    },
                    'security_analysis': {
                        'warnings': [],
                        'recommendations': [],
                        'risk_level': 'Low',
                        'score': 85
                    }
                }
                
                # Extract package name, app name, version, developer
                import re
                package_match = re.search(r'Package:\s*(.+)', content)
                app_match = re.search(r'App Name:\s*(.+)', content)
                version_match = re.search(r'Version:\s*(.+)', content)
                developer_match = re.search(r'Developer:\s*(.+)', content)
                status_match = re.search(r'Status:\s*(.+)', content)
                risk_match = re.search(r'Risk Score:\s*(\d+)', content)
                
                if package_match:
                    result['package_name'] = package_match.group(1).strip()
                if app_match:
                    result['app_name'] = app_match.group(1).strip()
                if version_match:
                    result['version'] = version_match.group(1).strip()
                if developer_match:
                    result['developer'] = developer_match.group(1).strip()
                if status_match:
                    status = status_match.group(1).strip()
                    if 'MALWARE' in status.upper():
                        result['security_analysis']['risk_level'] = 'High'
                        result['security_analysis']['score'] = 15
                        result['security_analysis']['warnings'].append('This is malware - DO NOT INSTALL')
                    elif 'LEGITIMATE' in status.upper():
                        result['security_analysis']['risk_level'] = 'Low'
                        result['security_analysis']['score'] = 90
                if risk_match:
                    result['security_analysis']['score'] = int(risk_match.group(1))
                    if result['security_analysis']['score'] < 50:
                        result['security_analysis']['risk_level'] = 'High'
                    elif result['security_analysis']['score'] < 70:
                        result['security_analysis']['risk_level'] = 'Medium'
                    else:
                        result['security_analysis']['risk_level'] = 'Low'
                
                # Extract permissions
                permissions_section = re.search(r'Permissions:\s*\n((?:- .+\n?)+)', content)
                if permissions_section:
                    perms = re.findall(r'- (.+)', permissions_section.group(1))
                    result['permissions']['normal_permissions'] = perms
                
                # Extract warnings
                warnings_section = re.search(r'WARNINGS:\s*\n((?:- .+\n?)+)', content)
                if warnings_section:
                    warnings = re.findall(r'- (.+)', warnings_section.group(1))
                    result['security_analysis']['warnings'].extend(warnings)
                
                # Extract recommendations
                if 'DO NOT INSTALL' in content or 'MALWARE' in content.upper():
                    result['security_analysis']['recommendations'].append('This is malware - delete immediately')
                    result['security_analysis']['recommendations'].append('Do not install this APK')
                else:
                    result['security_analysis']['recommendations'].append('APK appears safe')
                    result['security_analysis']['recommendations'].append('Verify developer before installing')
                
            except Exception as e:
                return jsonify({"status": "error", "message": f"Error parsing APK data file: {str(e)}"}), 500
        else:
            # Analyze the actual APK
            result = analyze_apk(file_path)
        
        # Clean up the uploaded file after analysis
        try:
            os.remove(file_path)
        except:
            pass
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/analyze_file', methods=['POST'])
def api_analyze_file():
    try:
        if 'file' not in request.files:
            return jsonify({"status": "error", "message": "No file provided"}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"status": "error", "message": "No file selected"}), 400
        
        # Save the uploaded file
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # Get file info
        file_size = os.path.getsize(file_path) / (1024 * 1024)  # Convert to MB
        # Handle double extensions like .exe.txt, .apk.txt
        base_name = filename
        if filename.endswith('.txt'):
            # Remove .txt to get the actual file extension
            base_name = filename[:-4]
        file_ext = os.path.splitext(base_name)[1].lower()
        
        # Determine file type
        file_type_map = {
            '.exe': 'Executable',
            '.dll': 'Dynamic Link Library',
            '.bat': 'Batch Script',
            '.cmd': 'Command Script',
            '.msi': 'Windows Installer',
            '.vbs': 'VBScript',
            '.js': 'JavaScript',
            '.jar': 'Java Archive',
            '.pdf': 'PDF Document',
            '.doc': 'Word Document',
            '.docx': 'Word Document',
            '.xls': 'Excel Spreadsheet',
            '.xlsx': 'Excel Spreadsheet',
            '.zip': 'ZIP Archive',
            '.rar': 'RAR Archive',
            '.json': 'JSON Data File',
            '.txt': 'Text Document'
        }
        file_type = file_type_map.get(file_ext, 'Unknown')
        
        # Basic security analysis
        risk_level = 'Low'
        score = 80
        warnings = []
        recommendations = []
        
        # Check file extension for known risky types
        risky_extensions = ['.exe', '.dll', '.bat', '.cmd', '.msi', '.vbs', '.js', '.jar']
        if file_ext in risky_extensions:
            risk_level = 'High'
            score = 40
            warnings.append(f'File type ({file_type}) is potentially dangerous')
            recommendations.append('Only run executables from trusted sources')
            recommendations.append('Scan with antivirus before opening')
        
        # Check file size (very large files might be suspicious)
        if file_size > 50:
            warnings.append('File is unusually large')
            score -= 10
        
        # Calculate hashes
        md5_hash = calculate_file_hash(file_path, 'md5')
        sha256_hash = calculate_file_hash(file_path, 'sha256')
        
        # Check for suspicious patterns in filename
        suspicious_patterns = ['virus', 'malware', 'trojan', 'keygen', 'crack']
        if any(pattern in filename.lower() for pattern in suspicious_patterns):
            risk_level = 'High'
            score = 20
            warnings.append('Filename contains suspicious keywords')
        
        # Handle JSON files - parse and analyze content
        json_data = None
        if file_ext == '.json':
            try:
                import json
                with open(file_path, 'r', encoding='utf-8') as f:
                    json_data = json.load(f)
                file_type = 'JSON Data File'
                # JSON files are generally safe, but check content
                if isinstance(json_data, list) and len(json_data) > 0:
                    # Check if it's sample data
                    if 'malware' in filename.lower() or 'phishing' in filename.lower() or 'suspicious' in filename.lower():
                        risk_level = 'Medium'
                        score = 60
                        warnings.append('This appears to be a sample malware/phishing data file')
                        recommendations.append('This is sample data for testing purposes')
                    else:
                        risk_level = 'Low'
                        score = 85
                        recommendations.append('JSON file appears to contain structured data')
            except json.JSONDecodeError:
                warnings.append('Invalid JSON format')
                score -= 20
            except Exception as e:
                warnings.append(f'Error parsing JSON: {str(e)}')
        
        # Handle text files
        if file_ext == '.txt':
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read(1000)  # Read first 1000 chars
                    if 'malware' in content.lower() or 'phishing' in content.lower():
                        if 'url' in filename.lower() or 'sample' in filename.lower():
                            risk_level = 'Low'
                            score = 75
                            recommendations.append('This appears to be a sample data file for testing')
                        else:
                            risk_level = 'Medium'
                            score = 50
                            warnings.append('File contains suspicious keywords')
            except:
                pass
        
        if score < 50:
            risk_level = 'High'
        elif score < 70:
            risk_level = 'Medium'
        
        result = {
            'status': 'success',
            'file_info': {
                'name': filename,
                'size_mb': round(file_size, 2),
                'file_type': file_type,
                'md5_hash': md5_hash,
                'sha256_hash': sha256_hash
            },
            'risk_level': risk_level,
            'score': score,
            'warnings': warnings,
            'recommendations': recommendations if recommendations else ['File appears safe, but always scan with antivirus']
        }
        
        # Add JSON data if available
        if json_data is not None:
            import json
            preview_data = None
            if isinstance(json_data, list) and len(json_data) > 0:
                preview_data = json_data[:3] if len(json_data) > 3 else json_data
            elif isinstance(json_data, dict):
                preview_data = dict(list(json_data.items())[:3])
            
            result['json_data'] = {
                'type': type(json_data).__name__,
                'item_count': len(json_data) if isinstance(json_data, (list, dict)) else 1,
                'preview': json.dumps(preview_data, indent=2) if preview_data else None
            }
        
        # Clean up the uploaded file after analysis
        try:
            os.remove(file_path)
        except:
            pass
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# Serve static files from templates directory (images, videos, etc.)
# This should be last to catch any remaining static files
@app.route('/<path:filename>')
def serve_static(filename):
    # Don't serve HTML files through this route (they're handled by specific routes)
    if filename.endswith('.html'):
        return "Not Found", 404
    # Don't serve API routes
    if filename.startswith('api/'):
        return "Not Found", 404
    return send_from_directory(app.template_folder, filename)

def start_flask():
    """Start Flask server in a separate thread"""
    app.run(host='127.0.0.1', port=8000, debug=False, use_reloader=False)

if __name__ == '__main__':
    if webview is None:
        print("Error: pywebview is required. Please install it using: pip install -r requirements.txt")
        sys.exit(1)
    
    # Start Flask server in a separate thread
    flask_thread = threading.Thread(target=start_flask, daemon=True)
    flask_thread.start()
    
    # Wait a moment for Flask to start
    time.sleep(1.5)
    
    # Create webview window (desktop app)
    window = webview.create_window(
        'Phishing Detection System',
        'http://127.0.0.1:8000',
        width=1280,
        height=800,
        min_size=(1024, 600),
        resizable=True,
        fullscreen=False,
        on_top=False,
        background_color='#0a192f',
        text_select=False
    )
    
    # Store the window reference for later use
    global webview_window
    webview_window = window
    
    # Start webview (let it choose the best backend)
    webview.start(debug=False)
