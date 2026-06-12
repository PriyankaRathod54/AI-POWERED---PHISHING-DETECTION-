import subprocess

def get_wifi_networks():
    """Get list of available WiFi networks on Windows using netsh commands"""
    try:
        # First, get the list of profiles (saved networks)
        profiles_cmd = subprocess.run(
            ['netsh', 'wlan', 'show', 'profiles'],
            capture_output=True,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        
        if profiles_cmd.returncode != 0:
            print("Error: Could not retrieve WiFi profiles")
            return []
        
        # Extract profile names
        profile_names = []
        for line in profiles_cmd.stdout.split('\n'):
            if 'All User Profile' in line:
                profile_name = line.split(':', 1)[1].strip().strip('"')
                if profile_name and profile_name not in profile_names:
                    profile_names.append(profile_name)
        
        print(f"Found {len(profile_names)} saved WiFi networks:")
        
        # Get currently connected network
        interface_cmd = subprocess.run(
            ['netsh', 'wlan', 'show', 'interfaces'],
            capture_output=True,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        
        current_ssid = ''
        if interface_cmd.returncode == 0:
            for line in interface_cmd.stdout.split('\n'):
                line = line.strip()
                if 'SSID' in line and 'BSSID' not in line:
                    current_ssid = line.split(':', 1)[1].strip()
                    print(f"\nCurrently connected to: {current_ssid}")
                    break
        
        # Print all networks
        print("\nAll saved networks:")
        for i, profile in enumerate(profile_names, 1):
            print(f"{i}. {profile}" + (" (Connected)" if profile == current_ssid else ""))
        
        return profile_names
        
    except Exception as e:
        print(f"Error: {e}")
        return []

if __name__ == "__main__":
    print("WiFi Network Scanner")
    print("====================")
    get_wifi_networks()
