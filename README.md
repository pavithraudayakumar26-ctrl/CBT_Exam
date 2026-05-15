# 🎓 CBT Examination System - Complete Guide

## 📋 Table of Contents
1. [System Overview](#system-overview)
2. [Requirements](#requirements)
3. [Installation](#installation)
4. [Setup Guide](#setup-guide)
5. [Usage Instructions](#usage-instructions)
6. [Troubleshooting](#troubleshooting)
7. [Sample Outputs](#sample-outputs)

---

## 🔍 System Overview

A comprehensive Computer-Based Test (CBT) system for programming exams with:

### ✨ Key Features
- **Desktop Application** (Windows 32-bit & 64-bit support)
- **Server-Client Architecture** (LAN/WiFi support)
- **Multi-Language Support** (Python, C, C++, Java, JavaScript)
- **System Lockdown** (Blocks Alt+Tab, Alt+F4, Windows key, Task Manager)
- **AI Monitoring** (Audio monitoring, keyboard pattern detection)
- **Real-time Code Execution** with output console
- **Built-in Terminal** for library installation
- **Automatic Violation Detection** with configurable limits
- **Comprehensive Logging** for exam review
- **Beautiful Modern UI** with dark theme

---

## 💻 Requirements

### System Requirements
- **OS**: Windows 7/8/10/11 (32-bit or 64-bit)
- **RAM**: Minimum 2GB (4GB recommended)
- **Storage**: 500MB free space
- **Network**: LAN/WiFi for multi-system setup

### Software Requirements
- **Python 3.7 or higher** ([Download Python](https://www.python.org/downloads/))
- **Git** (optional, for cloning repository)

### Optional Compilers (for multi-language support)
- **GCC/MinGW** for C/C++ ([Download MinGW](https://sourceforge.net/projects/mingw/))
- **JDK** for Java ([Download JDK](https://www.oracle.com/java/technologies/downloads/))
- **Node.js** for JavaScript ([Download Node.js](https://nodejs.org/))

---

## 📥 Installation

### Step 1: Install Python

1. Download Python from [python.org](https://www.python.org/downloads/)
2. **IMPORTANT**: Check "Add Python to PATH" during installation
3. Verify installation:
   ```bash
   python --version
   ```

### Step 2: Download CBT System

**Option A: Download ZIP**
1. Download all files and place them in a folder (e.g., `C:\CBT_System\`)

**Option B: Clone with Git**
```bash
git clone <repository-url>
cd cbt_system
```

### Step 3: Install Required Packages

Open Command Prompt **as Administrator** in the project folder:

```bash
# Navigate to project folder
cd C:\CBT_System

# Install required packages
pip install keyboard psutil numpy

# Install optional packages (for audio monitoring)
pip install pyaudio
```

**Note for PyAudio**: If PyAudio installation fails:
```bash
# For Windows 64-bit
pip install pipwin
pipwin install pyaudio

# Or download pre-built wheel from:
# https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
```

### Step 4: Install Compilers (Optional)

**For C/C++ Support:**
1. Download MinGW from [sourceforge.net/projects/mingw](https://sourceforge.net/projects/mingw/)
2. Install and add to PATH: `C:\MinGW\bin`
3. Verify:
   ```bash
   gcc --version
   g++ --version
   ```

**For Java Support:**
1. Download JDK from [oracle.com](https://www.oracle.com/java/technologies/downloads/)
2. Install and add to PATH
3. Verify:
   ```bash
   javac -version
   java -version
   ```

**For JavaScript Support:**
1. Download Node.js from [nodejs.org](https://nodejs.org/)
2. Install (automatically adds to PATH)
3. Verify:
   ```bash
   node --version
   ```

---

## 🚀 Setup Guide

### Network Setup (for Multi-System Exams)

#### Admin/Teacher System (Server):
1. Connect to LAN/WiFi network
2. Note your IP address:
   ```bash
   ipconfig
   # Look for "IPv4 Address" (e.g., 192.168.1.100)
   ```

#### Student Systems (Clients):
1. Connect to same LAN/WiFi network
2. Must be able to ping server:
   ```bash
   ping 192.168.1.100
   ```

### Firewall Configuration

**On Server System:**
```bash
# Allow Python through firewall
# Windows Firewall > Allow an app > Add Python
```

Or disable firewall temporarily (not recommended for production):
```bash
# Control Panel > Windows Defender Firewall > Turn off
```

---

## 📖 Usage Instructions

### Starting the System

**Method 1: Run main.py**
```bash
# Right-click Command Prompt > Run as Administrator
cd C:\CBT_System
python main.py
```

**Method 2: Double-click main.py**
- Right-click `main.py` > Run as Administrator

### Admin/Teacher Workflow

1. **Launch as Admin**
   - Choose "ADMIN / TEACHER" from launcher

2. **Start Server**
   - Click "▶️ START SERVER"
   - Note the IP address displayed (e.g., `192.168.1.100:5555`)
   - Share this IP with students

3. **Wait for Students to Connect**
   - Students will appear in "CONNECTED CLIENTS" panel
   - Monitor connection status

4. **Start Exam**
   - Once all students connected, click "📢 START EXAM (ALL)"
   - This will simultaneously start exam on all connected systems

5. **Monitor During Exam**
   - Watch system logs for violations
   - Monitor client status
   - View real-time statistics

6. **End Exam**
   - Click "🛑 END EXAM (ALL)" to terminate all exams
   - Or wait for timer to expire

### Student Workflow

1. **Launch as Student**
   - Choose "👨‍🎓 STUDENT" from launcher

2. **Enter Details**
   - **Student ID**: Your unique ID (e.g., "STU001")
   - **Server IP**: Admin's IP address (e.g., "192.168.1.100")
     - Leave blank if not using network mode

3. **Read Instructions**
   - Carefully read all DO's and DON'Ts
   - Understand violation rules

4. **Start Exam**
   - Click "✅ START EXAM"
   - System will enter lockdown mode
   - Monitoring will activate

5. **During Exam**
   - **Write Code**: Use the code editor
   - **Select Language**: Choose from available languages
   - **Run Code**: Click "▶️ RUN CODE" to execute
   - **View Output**: Check console for results
   - **Install Packages**: Use "💻 TERMINAL" if needed
   - **Save Work**: Click "💾 SAVE" regularly

6. **Exam Completion**
   - Exam ends automatically when:
     - Timer expires
     - Violations exceed limit (5)
     - Admin terminates exam
   - All logs are saved automatically

### Emergency Exit

**Admin Emergency Exit:**
- Press `Ctrl + Shift + Q` to exit immediately
- Only works if you're the admin

**System Recovery:**
If system gets stuck:
1. Press `Ctrl + Alt + Delete`
2. Open Task Manager (may need to try multiple times)
3. End Python process
4. Restart computer if necessary

---

## 🛠 Troubleshooting

### Common Issues

#### 1. "Module not found" Error
**Problem**: Missing required packages

**Solution**:
```bash
pip install keyboard psutil numpy pyaudio
```

#### 2. "Permission Denied" / Limited Functionality
**Problem**: Not running as administrator

**Solution**:
- Right-click Python/CMD > "Run as Administrator"
- Some features (Windows key blocking) require admin rights

#### 3. PyAudio Installation Fails
**Problem**: PyAudio has no pre-built wheel for your Python version

**Solution A** (Recommended):
```bash
pip install pipwin
pipwin install pyaudio
```

**Solution B**:
Download from [gohlke's website](https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio):
- Choose matching Python version and architecture
- Example: `PyAudio‑0.2.11‑cp310‑cp310‑win_amd64.whl` for Python 3.10 64-bit
```bash
pip install PyAudio‑0.2.11‑cp310‑cp310‑win_amd64.whl
```

**Solution C** (Skip audio monitoring):
- System will work without PyAudio
- Audio monitoring will be disabled

#### 4. Compiler Not Found (C/C++/Java/JavaScript)
**Problem**: Language compiler not in PATH

**Solution**:
```bash
# Check PATH
echo %PATH%

# Add to PATH manually
# Control Panel > System > Advanced > Environment Variables
# Add compiler path (e.g., C:\MinGW\bin)
```

#### 5. Students Can't Connect to Server
**Problem**: Network/firewall issues

**Solution**:
1. Check firewall settings
2. Ensure same network
3. Test ping:
   ```bash
   ping <server_ip>
   ```
4. Check server is running
5. Verify port 5555 is open

#### 6. System Doesn't Lock Properly
**Problem**: Not running with admin privileges

**Solution**:
- Must run as Administrator for full lockdown
- Windows key blocking requires registry access (admin only)

#### 7. Code Execution Timeout
**Problem**: Code takes too long (>10 seconds)

**Solution**:
- Infinite loops will timeout
- Check code logic
- Optimize algorithms

#### 8. "Windows key still works"
**Problem**: Registry-based blocking needs system restart

**Solution**:
- Restart computer after first run
- Or accept keyboard-based blocking (less effective)

---

## 📊 Sample Outputs

### Admin Panel Output

```
============================================================
CBT Examination System v1.0
============================================================

Checking dependencies...

System Information:
   Platform: Windows
   Architecture: 64bit
   IP Address: 192.168.1.100
   Python: 3.10.5

Launching CBT System...

[ADMIN PANEL OPENED]

✅ Server started on 192.168.1.100:5555
📡 Students should connect to: 192.168.1.100:5555

[10:30:15] System initialized. Ready to start server.
[10:30:20] ✅ Server started successfully
[10:30:20] 📡 Students can connect to: 192.168.1.100:5555
[10:32:45] ✅ Client connected: STU001 from ('192.168.1.101', 54321)
[10:33:12] ✅ Client connected: STU002 from ('192.168.1.102', 54322)
[10:35:00] 📢 START EXAM broadcast to 2 client(s)
[10:35:30] ⚠️ Violation from STU001: Blocked key attempt: alt+tab
[11:35:00] ✅ Exam ended for STU001: time_expired
[11:35:02] ✅ Exam ended for STU002: time_expired

Connected Clients: 2
Active Exams: 2

[CLIENT LIST]
┌──────────┬──────────────────────┬──────────────┬────────────────┐
│ ID       │ Address              │ Status       │ Connected Time │
├──────────┼──────────────────────┼──────────────┼────────────────┤
│ STU001   │ 192.168.1.101:54321  │ ✅ Connected │ 01:02:15       │
│ STU002   │ 192.168.1.102:54322  │ ✅ Connected │ 01:01:48       │
└──────────┴──────────────────────┴──────────────┴────────────────┘
```

### Student Exam Output

```
🔒 Initiating System Lockdown...
✅ System Locked Successfully
🆘 Emergency Exit: ctrl+shift+q
👁 Starting AI Monitoring...
🎤 Audio monitoring started
✅ AI Monitoring Active
✅ Connected to server at 192.168.1.100:5555
✅ Connected to exam server

[EXAM STARTED]

⏱ 00:59:45
👤 STU001
⚠️ Violations: 0/5

[CODE EDITOR - Python Selected]

# Write your code here

def factorial(n):
    if n == 0:
        return 1
    return n * factorial(n-1)

print(factorial(5))

[RUN CODE CLICKED]

============================================================
▶️ Executing PYTHON code...
============================================================

120

✅ Execution completed successfully

[VIOLATION OCCURRED]

⚠️ WARNING: 🔊 Excessive noise detected (0.65)

⚠️ Violations: 1/5

[EXAM ENDED]
Your exam has ended.
Reason: time_expired

Total violations: 1
Time used: 01:00:00

💾 Logs saved to: logs/STU001_exam_001_1234567890.json
```

### Log File Sample (JSON)

```json
{
  "student_id": "STU001",
  "exam_id": "exam_001",
  "start_time": "2026-01-24T10:35:00.123456",
  "violations": [
    {
      "timestamp": "2026-01-24T10:35:30.456789",
      "elapsed_time": 30.33,
      "type": "blocked_key_attempt",
      "details": "Attempted to press: alt+tab",
      "count": 1
    },
    {
      "timestamp": "2026-01-24T10:45:15.789012",
      "elapsed_time": 615.67,
      "type": "excessive_noise",
      "details": "Noise level: 0.65",
      "count": 2
    }
  ],
  "activities": [
    {
      "timestamp": "2026-01-24T10:35:00.123456",
      "elapsed_time": 0.0,
      "type": "exam_started",
      "data": null
    },
    {
      "timestamp": "2026-01-24T10:36:22.345678",
      "elapsed_time": 82.22,
      "type": "code_execution",
      "data": {
        "language": "python",
        "code_length": 87,
        "output_length": 25,
        "success": true
      }
    },
    {
      "timestamp": "2026-01-24T11:35:00.123456",
      "elapsed_time": 3600.0,
      "type": "exam_ended",
      "data": {
        "end_time": "2026-01-24T11:35:00.123456",
        "total_time": 3600.0,
        "reason": "time_expired",
        "total_violations": 2,
        "total_activities": 15
      }
    }
  ],
  "system_info": {
    "platform": "Windows",
    "architecture": "64bit",
    "machine": "AMD64",
    "processor": "Intel64 Family 6 Model 142 Stepping 10, GenuineIntel",
    "python_version": "3.10.5 (tags/v3.10.5:f377153, Jun  6 2022, 16:14:13) [MSC v.1929 64 bit (AMD64)]",
    "is_64bit": true,
    "hostname": "STUDENT-PC",
    "ip": "192.168.1.101"
  },
  "last_updated": "2026-01-24T11:35:00.123456"
}
```

---

## 🔐 Security Notes

1. **Admin Privileges Required**: For full system lockdown
2. **Emergency Exit**: `Ctrl + Shift + Q` (admin only)
3. **Temporary Changes**: All system modifications are reversed after exam
4. **No Permanent Damage**: System is safe and reversible
5. **Network Security**: Use private network for exams
6. **Log Privacy**: Logs contain student activities - handle securely

---

## 📝 Best Practices

### For Administrators:
1. Test system before actual exam
2. Ensure stable network connection
3. Have backup system ready
4. Brief students about rules beforehand
5. Monitor logs after exam
6. Keep emergency contact (IT support)

### For Students:
1. Read instructions carefully
2. Test your code before final submission
3. Save work regularly
4. Don't trigger violations unnecessarily
5. Raise hand for technical issues (don't try to fix yourself)

---

## 🆘 Support

For issues not covered in troubleshooting:

1. Check log files in `logs/` folder
2. Review system requirements
3. Ensure all dependencies installed
4. Run with administrator privileges
5. Check network connectivity (for multi-system)

---

## 📜 License & Credits

**CBT Examination System v1.0**

Created for educational institutions to conduct fair and secure programming examinations.

**Dependencies:**
- keyboard (MIT License)
- psutil (BSD License)
- numpy (BSD License)
- pyaudio (MIT License)
- tkinter (Python Standard Library)

---

## 🎯 Quick Start Checklist

- [ ] Python 3.7+ installed
- [ ] All required packages installed (`keyboard`, `psutil`, `numpy`)
- [ ] PyAudio installed (optional, for audio monitoring)
- [ ] Compilers installed (for C/C++/Java/JavaScript support)
- [ ] Running as Administrator
- [ ] Firewall configured (for network mode)
- [ ] Network tested (for multi-system setup)
- [ ] Emergency exit tested (`Ctrl+Shift+Q`)
- [ ] Sample exam conducted

**Ready to conduct exam!** 🎓