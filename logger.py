# logger.py
import json
import time
from datetime import datetime
from pathlib import Path
from config import LOG_DIR

class ExamLogger:
    def __init__(self, student_id, exam_id):
        self.student_id = student_id
        self.exam_id = exam_id
        self.log_file = LOG_DIR / f"{student_id}_{exam_id}_{int(time.time())}.json"
        self.violations = []
        self.activities = []
        self.start_time = time.time()
        
        self.init_log()
    
    def init_log(self):
        """Initialize log file"""
        initial_data = {
            'student_id': self.student_id,
            'exam_id': self.exam_id,
            'start_time': datetime.now().isoformat(),
            'violations': [],
            'activities': [],
            'system_info': self._get_system_info()
        }
        
        with open(self.log_file, 'w') as f:
            json.dump(initial_data, f, indent=2)
    
    def log_violation(self, violation_type, details=""):
        """Log a violation"""
        violation = {
            'timestamp': datetime.now().isoformat(),
            'elapsed_time': round(time.time() - self.start_time, 2),
            'type': violation_type,
            'details': details,
            'count': len(self.violations) + 1
        }
        
        self.violations.append(violation)
        self._update_log()
        return len(self.violations)
    
    def log_activity(self, activity_type, data=None):
        """Log general activity"""
        activity = {
            'timestamp': datetime.now().isoformat(),
            'elapsed_time': round(time.time() - self.start_time, 2),
            'type': activity_type,
            'data': data
        }
        
        self.activities.append(activity)
        self._update_log()
    
    def log_code_execution(self, language, code, output, success):
        """Log code execution"""
        self.log_activity('code_execution', {
            'language': language,
            'code_length': len(code),
            'output_length': len(output),
            'success': success
        })
    
    def log_key_press(self, key):
        """Log suspicious key press"""
        self.log_violation('blocked_key_attempt', f"Attempted to press: {key}")
    
    def log_noise_detected(self, noise_level):
        """Log noise detection"""
        if noise_level > 0.5:  # Threshold
            self.log_violation('excessive_noise', f"Noise level: {noise_level:.2f}")
    
    def log_exam_end(self, reason="completed"):
        """Log exam completion"""
        end_data = {
            'end_time': datetime.now().isoformat(),
            'total_time': round(time.time() - self.start_time, 2),
            'reason': reason,
            'total_violations': len(self.violations),
            'total_activities': len(self.activities)
        }
        
        self.log_activity('exam_ended', end_data)
    
    def get_violation_count(self):
        """Get current violation count"""
        return len(self.violations)
    
    def _update_log(self):
        """Update log file"""
        try:
            with open(self.log_file, 'r') as f:
                data = json.load(f)
            
            data['violations'] = self.violations
            data['activities'] = self.activities
            data['last_updated'] = datetime.now().isoformat()
            
            with open(self.log_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error updating log: {e}")
    
    def _get_system_info(self):
        """Get system information"""
        from utils import get_system_info
        return get_system_info()
    
    def generate_report(self):
        """Generate exam report"""
        return {
            'student_id': self.student_id,
            'exam_id': self.exam_id,
            'duration': round(time.time() - self.start_time, 2),
            'violations': len(self.violations),
            'violation_details': self.violations,
            'activities': len(self.activities),
            'log_file': str(self.log_file)
        }