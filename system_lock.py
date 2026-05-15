# system_lock.py
import keyboard
import threading
import time
from config import BLOCKED_KEYS, BLOCKED_APPS, SYSTEM_CONFIG
from utils import kill_blocked_processes

class SystemLockdown:
    def __init__(self, logger=None, on_violation=None):
        self.logger = logger
        self.on_violation = on_violation
        self.is_locked = False
        self.emergency_exit_pressed = False
        self.monitor_thread = None
        self.blocked_hooks = []
        
    def lock_system(self):
        """Enable system lockdown"""
        if self.is_locked:
            return
        
        print("🔒 Initiating System Lockdown...")
        self.is_locked = True
        
        # Block all specified keys
        self._block_keys()
        
        # Setup emergency exit
        self._setup_emergency_exit()
        
        # Start process monitoring
        self._start_process_monitor()
        
        print("✅ System Locked Successfully")
    
    def unlock_system(self):
        """Disable system lockdown"""
        if not self.is_locked:
            return
        
        print("🔓 Releasing System Lockdown...")
        self.is_locked = False
        
        # Unhook all keyboard blocks
        for hook in self.blocked_hooks:
            try:
                keyboard.unhook(hook)
            except:
                pass
        self.blocked_hooks.clear()
        
        # Unhook emergency exit
        try:
            keyboard.unhook_all()
        except:
            pass
        
        print("✅ System Unlocked Successfully")
    
    def _block_keys(self):
        """Block specified keyboard combinations"""
        for key_combo in BLOCKED_KEYS:
            try:
                hook = keyboard.block_key(key_combo)
                self.blocked_hooks.append(hook)
                
                # Also add callback to log attempts
                keyboard.add_hotkey(key_combo, 
                                   lambda k=key_combo: self._on_blocked_key(k),
                                   suppress=True)
            except Exception as e:
                print(f"Could not block {key_combo}: {e}")
    
    def _on_blocked_key(self, key):
        """Handle blocked key press"""
        if self.logger:
            self.logger.log_key_press(key)
        
        if self.on_violation:
            self.on_violation(f"Blocked key attempt: {key}")
    
    def _setup_emergency_exit(self):
        """Setup emergency exit combination"""
        exit_combo = '+'.join(SYSTEM_CONFIG['EMERGENCY_EXIT'])
        
        keyboard.add_hotkey(exit_combo, self._emergency_exit)
        print(f"🆘 Emergency Exit: {exit_combo}")
    
    def _emergency_exit(self):
        """Emergency exit handler"""
        self.emergency_exit_pressed = True
        print("🚨 EMERGENCY EXIT ACTIVATED")
        self.unlock_system()
    
    def _start_process_monitor(self):
        """Start background process monitoring"""
        self.monitor_thread = threading.Thread(target=self._monitor_processes, 
                                               daemon=True)
        self.monitor_thread.start()
    
    def _monitor_processes(self):
        """Monitor and kill blocked processes"""
        while self.is_locked:
            killed = kill_blocked_processes()
            
            if killed and self.logger:
                for app in killed:
                    self.logger.log_violation('blocked_app_attempt', 
                                             f"Attempted to open: {app}")
                
                if self.on_violation:
                    self.on_violation(f"Blocked {len(killed)} application(s)")
            
            time.sleep(2)  # Check every 2 seconds
    
    def is_emergency_exit(self):
        """Check if emergency exit was pressed"""
        return self.emergency_exit_pressed


class WindowController:
    """Control window behavior"""
    
    @staticmethod
    def make_topmost(window):
        """Keep window always on top"""
        window.attributes('-topmost', True)
    
    @staticmethod
    def disable_alt_f4(window):
        """Disable Alt+F4 for window"""
        def dummy(event=None):
            return "break"
        
        window.protocol("WM_DELETE_WINDOW", dummy)
    
    @staticmethod
    def fullscreen(window):
        """Make window fullscreen"""
        window.attributes('-fullscreen', True)
        window.state('zoomed')
    
    @staticmethod
    def hide_taskbar():
        """Hide Windows taskbar"""
        try:
            import ctypes
            from ctypes import wintypes
            
            SPI_SETWORKAREA = 0x002F
            
            # Get taskbar window
            taskbar = ctypes.windll.user32.FindWindowW("Shell_TrayWnd", None)
            
            if taskbar:
                # Hide taskbar
                ctypes.windll.user32.ShowWindow(taskbar, 0)
                
                # Adjust work area
                rect = wintypes.RECT(0, 0, 
                                    ctypes.windll.user32.GetSystemMetrics(0),
                                    ctypes.windll.user32.GetSystemMetrics(1))
                
                ctypes.windll.user32.SystemParametersInfoW(
                    SPI_SETWORKAREA, 0, ctypes.byref(rect), 0
                )
        except Exception as e:
            print(f"Could not hide taskbar: {e}")
    
    @staticmethod
    def show_taskbar():
        """Show Windows taskbar"""
        try:
            import ctypes
            
            taskbar = ctypes.windll.user32.FindWindowW("Shell_TrayWnd", None)
            
            if taskbar:
                ctypes.windll.user32.ShowWindow(taskbar, 5)  # SW_SHOW
        except Exception as e:
            print(f"Could not show taskbar: {e}")