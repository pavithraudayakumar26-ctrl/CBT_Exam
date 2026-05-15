# ai_monitor.py
import threading
import time
import numpy as np
import keyboard
from collections import deque

class AIMonitor:
    """AI-based monitoring without camera"""
    
    def __init__(self, logger=None, on_violation=None):
        self.logger = logger
        self.on_violation = on_violation
        self.is_monitoring = False
        
        # Monitoring threads
        self.audio_thread = None
        self.keyboard_thread = None
        
        # Audio monitoring
        self.noise_threshold = 0.02
        self.noise_violations = 0
        self.last_noise_time = 0
        
        # Keyboard monitoring
        self.key_buffer = deque(maxlen=100)
        self.suspicious_patterns = [
            ['ctrl', 'c'],  # Copy attempts
            ['ctrl', 'v'],  # Paste attempts (might be cheating)
            ['alt', 'tab'],  # Switch attempts
            ['windows', 'd'],  # Desktop
        ]
        self.rapid_typing_threshold = 20  # keys per second
        self.last_key_times = deque(maxlen=50)
    
    def start_monitoring(self):
        """Start all monitoring"""
        if self.is_monitoring:
            return
        
        print("👁 Starting AI Monitoring...")
        self.is_monitoring = True
        
        # Start audio monitoring
        self._start_audio_monitor()
        
        # Start keyboard monitoring
        self._start_keyboard_monitor()
        
        print("✅ AI Monitoring Active")
    
    def stop_monitoring(self):
        """Stop all monitoring"""
        if not self.is_monitoring:
            return
        
        print("🛑 Stopping AI Monitoring...")
        self.is_monitoring = False
        
        time.sleep(1)  # Let threads finish
        
        print("✅ AI Monitoring Stopped")
    
    def _start_audio_monitor(self):
        """Start audio monitoring thread"""
        self.audio_thread = threading.Thread(target=self._monitor_audio, daemon=True)
        self.audio_thread.start()
    
    def _monitor_audio(self):
        """Monitor audio for excessive noise"""
        try:
            import pyaudio
            
            CHUNK = 1024
            FORMAT = pyaudio.paInt16
            CHANNELS = 1
            RATE = 44100
            
            audio = pyaudio.PyAudio()
            
            stream = audio.open(
                format=FORMAT,
                channels=CHANNELS,
                rate=RATE,
                input=True,
                frames_per_buffer=CHUNK
            )
            
            print("🎤 Audio monitoring started")
            
            while self.is_monitoring:
                try:
                    data = stream.read(CHUNK, exception_on_overflow=False)
                    audio_data = np.frombuffer(data, dtype=np.int16)
                    
                    # Calculate RMS (Root Mean Square) for volume
                    rms = np.sqrt(np.mean(audio_data**2))
                    normalized_rms = rms / 32768.0  # Normalize to 0-1
                    
                    # Check if noise exceeds threshold
                    current_time = time.time()
                    if normalized_rms > self.noise_threshold:
                        # Avoid spam - only log if last noise was >3 seconds ago
                        if current_time - self.last_noise_time > 3:
                            self._handle_noise_violation(normalized_rms)
                            self.last_noise_time = current_time
                
                except Exception as e:
                    print(f"Audio monitoring error: {e}")
                    time.sleep(0.1)
            
            stream.stop_stream()
            stream.close()
            audio.terminate()
        
        except ImportError:
            print("⚠ PyAudio not installed. Audio monitoring disabled.")
            print("Install with: pip install pyaudio")
        except Exception as e:
            print(f"⚠ Audio monitoring failed: {e}")
    
    def _handle_noise_violation(self, noise_level):
        """Handle noise violation"""
        self.noise_violations += 1
        
        if self.logger:
            self.logger.log_violation('excessive_noise', 
                                     f"Noise level: {noise_level:.3f}")
        
        if self.on_violation:
            self.on_violation(f"🔊 Excessive noise detected ({noise_level:.2f})")
    
    def _start_keyboard_monitor(self):
        """Start keyboard pattern monitoring"""
        keyboard.hook(self._on_key_event)
    
    def _on_key_event(self, event):
        """Handle keyboard events"""
        if not self.is_monitoring:
            return
        
        if event.event_type == 'down':
            current_time = time.time()
            self.key_buffer.append(event.name)
            self.last_key_times.append(current_time)
            
            # Check for suspicious patterns
            self._check_key_patterns()
            
            # Check for rapid typing (might indicate paste or macro)
            self._check_typing_speed()
    
    def _check_key_patterns(self):
        """Check for suspicious key patterns"""
        recent_keys = list(self.key_buffer)[-10:]
        
        for pattern in self.suspicious_patterns:
            if self._pattern_in_keys(pattern, recent_keys):
                self._handle_suspicious_pattern(pattern)
    
    def _pattern_in_keys(self, pattern, keys):
        """Check if pattern exists in recent keys"""
        pattern_str = ''.join(pattern)
        keys_str = ''.join(keys)
        return pattern_str in keys_str
    
    def _handle_suspicious_pattern(self, pattern):
        """Handle suspicious key pattern"""
        pattern_name = '+'.join(pattern)
        
        if self.logger:
            self.logger.log_violation('suspicious_keys', 
                                     f"Pattern detected: {pattern_name}")
        
        if self.on_violation:
            self.on_violation(f"⌨️ Suspicious key pattern: {pattern_name}")
    
    def _check_typing_speed(self):
        """Check if typing is suspiciously fast"""
        if len(self.last_key_times) < 20:
            return
        
        time_window = 1.0  # 1 second
        current_time = time.time()
        
        # Count keys in last second
        recent_keys = [t for t in self.last_key_times 
                      if current_time - t < time_window]
        
        keys_per_second = len(recent_keys)
        
        if keys_per_second > self.rapid_typing_threshold:
            self._handle_rapid_typing(keys_per_second)
    
    def _handle_rapid_typing(self, speed):
        """Handle rapid typing detection"""
        if self.logger:
            self.logger.log_violation('rapid_typing', 
                                     f"Speed: {speed} keys/second")
        
        if self.on_violation:
            self.on_violation(f"⚡ Rapid typing detected ({speed} keys/s)")
    
    def get_statistics(self):
        """Get monitoring statistics"""
        return {
            'noise_violations': self.noise_violations,
            'total_keystrokes': len(self.key_buffer),
            'monitoring_active': self.is_monitoring
        }