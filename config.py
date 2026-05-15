# config.py
import os
from pathlib import Path

# System Configuration
SYSTEM_CONFIG = {
    'EMERGENCY_EXIT': ['ctrl', 'shift', 'q'],
    'MAX_VIOLATIONS': 5,
    'EXAM_DURATION': 3600,  # seconds (1 hour)
    'SERVER_PORT': 5555,
    'BUFFER_SIZE': 4096
}

# Blocked Keys Configuration
BLOCKED_KEYS = [
    'alt+tab',
    'alt+f4',
    'win',
    'ctrl+esc',
    'ctrl+shift+esc',
    'cmd',
    'left_windows',
    'right_windows'
]

# Blocked Applications
BLOCKED_APPS = [
    'chrome.exe', 'firefox.exe', 'msedge.exe', 'opera.exe',
    'brave.exe', 'iexplore.exe', 'safari.exe',
    'explorer.exe', 'taskmgr.exe', 'cmd.exe', 'powershell.exe',
    'regedit.exe', 'control.exe', 'msconfig.exe'
]

# Programming Languages Support
SUPPORTED_LANGUAGES = {
    'python': {
        'extension': '.py',
        'command': 'python',
        'icon': '🐍'
    },
    'c': {
        'extension': '.c',
        'command': 'gcc',
        'compile': 'gcc {file} -o {output}',
        'icon': '©'
    },
    'cpp': {
        'extension': '.cpp',
        'command': 'g++',
        'compile': 'g++ {file} -o {output}',
        'icon': 'C++'
    },
    'java': {
        'extension': '.java',
        'command': 'javac',
        'compile': 'javac {file}',
        'run': 'java {classname}',
        'icon': '☕'
    },
    'javascript': {
        'extension': '.js',
        'command': 'node',
        'icon': 'JS'
    }
}

# Paths
BASE_DIR = Path(__file__).parent
TEMP_DIR = BASE_DIR / 'temp_codes'
LOG_DIR = BASE_DIR / 'logs'
TEMP_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)

# UI Colors (Modern Dark Theme)
UI_COLORS = {
    'bg_primary': '#1a1a2e',
    'bg_secondary': '#16213e',
    'bg_tertiary': '#0f3460',
    'accent': '#e94560',
    'success': '#00d9ff',
    'warning': '#ffa500',
    'danger': '#ff4757',
    'text_primary': '#ffffff',
    'text_secondary': '#a8b2d1',
    'border': '#2d3561'
}

# Exam Instructions
EXAM_INSTRUCTIONS = """
📋 EXAMINATION INSTRUCTIONS

✅ DO's:
  • Keep your eyes on the screen
  • Type quietly and carefully
  • Use the built-in terminal for library installations
  • Save your work regularly using Ctrl+S
  • Read questions completely before answering

❌ DON'Ts:
  • Do NOT try to switch applications (Alt+Tab blocked)
  • Do NOT attempt to close the exam window (Alt+F4 blocked)
  • Do NOT open Task Manager (Ctrl+Shift+Esc blocked)
  • Do NOT talk or make unnecessary noise
  • Do NOT look away from screen frequently
  • Do NOT press Windows key or other system keys

⚠️ WARNING SYSTEM:
  • Maximum allowed violations: 5
  • Each violation will be logged with timestamp
  • Exceeding violation limit will AUTO-TERMINATE your exam
  • All activities are being monitored by AI

🔐 SECURITY FEATURES:
  • System is in LOCKDOWN mode
  • All browsers and system apps are blocked
  • Keyboard monitoring is ACTIVE
  • Audio monitoring is ACTIVE
  • Screen recording is ACTIVE (Admin only)

📝 CODING GUIDELINES:
  • You can write code in: Python, C, C++, Java, JavaScript
  • Use the RUN button to execute your code
  • Output will appear in the console below
  • Use the terminal for package installations (if allowed)

⏱ TIME MANAGEMENT:
  • Timer is displayed at the top
  • Exam will auto-submit when time expires
  • Make sure to complete all questions

🆘 EMERGENCY:
  • In case of technical issues, raise your hand
  • Admin can remotely assist you
  • Emergency exit: Admin only

Press 'START EXAM' when you're ready to begin.
Good luck! 🎓
"""