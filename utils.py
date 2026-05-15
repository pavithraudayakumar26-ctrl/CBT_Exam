# utils.py
import platform
import sys
import subprocess
import socket
import ctypes

def is_admin():
    """Check if running with admin privileges"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def get_system_info():
    """Get system information"""
    return {
        'platform': platform.system(),
        'architecture': platform.architecture()[0],
        'machine': platform.machine(),
        'processor': platform.processor(),
        'python_version': sys.version,
        'is_64bit': sys.maxsize > 2**32,
        'hostname': socket.gethostname(),
        'ip': get_local_ip()
    }

def get_local_ip():
    """Get local IP address"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

def check_command_exists(command):
    """Check if a command exists in PATH"""
    try:
        subprocess.run([command, '--version'], 
                      capture_output=True, 
                      timeout=2)
        return True
    except:
        return False

def format_time(seconds):
    """Format seconds to HH:MM:SS"""
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"

def sanitize_filename(filename):
    """Remove invalid characters from filename"""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    return filename

def get_temp_file_path(extension, student_id="student"):
    """Generate temporary file path"""
    from config import TEMP_DIR
    import time
    timestamp = int(time.time())
    filename = f"{student_id}_{timestamp}{extension}"
    return TEMP_DIR / filename

def kill_blocked_processes():
    """Kill blocked applications if running"""
    from config import BLOCKED_APPS
    import psutil
    
    killed = []
    for proc in psutil.process_iter(['name']):
        try:
            if proc.info['name'].lower() in [app.lower() for app in BLOCKED_APPS]:
                proc.kill()
                killed.append(proc.info['name'])
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return killed

def disable_windows_key():
    """Disable Windows key using registry (requires admin)"""
    if not is_admin():
        return False
    
    try:
        import winreg
        key_path = r"System\CurrentControlSet\Control\Keyboard Layout"
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path, 0, 
                            winreg.KEY_SET_VALUE)
        
        # Scancode map to disable Windows keys
        value = bytes([
            0x00, 0x00, 0x00, 0x00,
            0x00, 0x00, 0x00, 0x00,
            0x03, 0x00, 0x00, 0x00,
            0x00, 0x00, 0x5B, 0xE0,
            0x00, 0x00, 0x5C, 0xE0,
            0x00, 0x00, 0x00, 0x00
        ])
        
        winreg.SetValueEx(key, "Scancode Map", 0, winreg.REG_BINARY, value)
        winreg.CloseKey(key)
        return True
    except Exception as e:
        print(f"Error disabling Windows key: {e}")
        return False

def enable_windows_key():
    """Re-enable Windows key"""
    if not is_admin():
        return False
    
    try:
        import winreg
        key_path = r"System\CurrentControlSet\Control\Keyboard Layout"
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path, 0,
                            winreg.KEY_SET_VALUE)
        
        try:
            winreg.DeleteValue(key, "Scancode Map")
        except FileNotFoundError:
            pass
        
        winreg.CloseKey(key)
        return True
    except Exception as e:
        print(f"Error enabling Windows key: {e}")
        return False