# main.py
"""
CBT Examination System - Main Entry Point
Run this file to launch the system
"""

import sys
import tkinter as tk
from tkinter import messagebox
import subprocess
from utils import is_admin, get_system_info
from config import UI_COLORS

class LauncherWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("CBT Exam System Launcher")
        self.root.geometry("600x500")
        self.root.configure(bg=UI_COLORS['bg_primary'])
        self.root.resizable(False, False)
        
        # Center window
        self.center_window()
        
        # Build UI
        self.build_ui()
    
    def center_window(self):
        """Center window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def build_ui(self):
        """Build launcher interface"""
        # Title
        title_frame = tk.Frame(self.root, bg=UI_COLORS['accent'], height=100)
        title_frame.pack(fill='x')
        title_frame.pack_propagate(False)
        
        tk.Label(title_frame,
                text="🎓 CBT EXAM SYSTEM",
                font=('Arial', 28, 'bold'),
                bg=UI_COLORS['accent'],
                fg='#ffffff').pack(pady=30)
        
        # Content
        content_frame = tk.Frame(self.root, bg=UI_COLORS['bg_primary'])
        content_frame.pack(fill='both', expand=True, padx=40, pady=30)
        
        # Info
        info_text = """
        Welcome to the Computer Based Test System
        
        Choose your role to continue:
        """
        
        tk.Label(content_frame,
                text=info_text,
                font=('Arial', 12),
                bg=UI_COLORS['bg_primary'],
                fg=UI_COLORS['text_secondary'],
                justify='center').pack(pady=20)
        
        # Admin button
        admin_btn = tk.Button(content_frame,
                             text="👨‍💼 ADMIN / TEACHER",
                             font=('Arial', 16, 'bold'),
                             bg=UI_COLORS['accent'],
                             fg='#ffffff',
                             command=self.launch_admin,
                             cursor='hand2',
                             relief=tk.FLAT,
                             padx=40,
                             pady=20)
        admin_btn.pack(pady=15, fill='x')
        
        # Hover effect
        admin_btn.bind('<Enter>', lambda e: admin_btn.config(bg='#ff5577'))
        admin_btn.bind('<Leave>', lambda e: admin_btn.config(bg=UI_COLORS['accent']))
        
        # Student button
        student_btn = tk.Button(content_frame,
                               text="👨‍🎓 STUDENT",
                               font=('Arial', 16, 'bold'),
                               bg=UI_COLORS['success'],
                               fg='#000000',
                               command=self.launch_student,
                               cursor='hand2',
                               relief=tk.FLAT,
                               padx=40,
                               pady=20)
        student_btn.pack(pady=15, fill='x')
        
        # Hover effect
        student_btn.bind('<Enter>', lambda e: student_btn.config(bg='#00f0ff'))
        student_btn.bind('<Leave>', lambda e: student_btn.config(bg=UI_COLORS['success']))
        
        # System info
        sys_info = get_system_info()
        info_label = tk.Label(content_frame,
                             text=f"System: {sys_info['platform']} ({sys_info['architecture']})\n"
                                  f"Python: {sys_info['python_version'].split()[0]}",
                             font=('Consolas', 9),
                             bg=UI_COLORS['bg_primary'],
                             fg=UI_COLORS['text_secondary'])
        info_label.pack(side='bottom', pady=10)
        
        # Check admin privileges
        if not is_admin():
            warning_label = tk.Label(content_frame,
                                    text="⚠️ Running without admin privileges\n"
                                         "Some features may be limited",
                                    font=('Arial', 9),
                                    bg=UI_COLORS['bg_primary'],
                                    fg=UI_COLORS['warning'])
            warning_label.pack(side='bottom')
    
    def launch_admin(self):
        """Launch admin panel"""
        self.root.destroy()
        
        from admin_panel import AdminPanel
        app = AdminPanel()
        app.run()
    
    def launch_student(self):
        """Launch student exam"""
        # Create dialog to get student info
        dialog = tk.Toplevel(self.root)
        dialog.title("Student Information")
        dialog.geometry("400x300")
        dialog.configure(bg=UI_COLORS['bg_primary'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (200)
        y = (dialog.winfo_screenheight() // 2) - (150)
        dialog.geometry(f'400x300+{x}+{y}')
        
        tk.Label(dialog,
                text="Enter Your Details",
                font=('Arial', 16, 'bold'),
                bg=UI_COLORS['bg_primary'],
                fg=UI_COLORS['text_primary']).pack(pady=20)
        
        # Student ID
        tk.Label(dialog,
                text="Student ID:",
                font=('Arial', 12),
                bg=UI_COLORS['bg_primary'],
                fg=UI_COLORS['text_secondary']).pack(pady=5)
        
        student_id_entry = tk.Entry(dialog,
                                    font=('Arial', 12),
                                    bg=UI_COLORS['bg_secondary'],
                                    fg=UI_COLORS['text_primary'],
                                    insertbackground=UI_COLORS['success'])
        student_id_entry.pack(pady=5, padx=40, fill='x')
        
        # Server IP
        tk.Label(dialog,
                text="Server IP (optional):",
                font=('Arial', 12),
                bg=UI_COLORS['bg_primary'],
                fg=UI_COLORS['text_secondary']).pack(pady=5)
        
        server_ip_entry = tk.Entry(dialog,
                                   font=('Arial', 12),
                                   bg=UI_COLORS['bg_secondary'],
                                   fg=UI_COLORS['text_primary'],
                                   insertbackground=UI_COLORS['success'])
        server_ip_entry.pack(pady=5, padx=40, fill='x')
        
        def start_exam():
            student_id = student_id_entry.get().strip()
            if not student_id:
                messagebox.showerror("Error", "Please enter Student ID!")
                return
            
            server_ip = server_ip_entry.get().strip() or None
            
            dialog.destroy()
            self.root.destroy()
            
            from student_exam import StudentExamWindow
            app = StudentExamWindow(student_id, server_ip)
            app.run()
        
        tk.Button(dialog,
                 text="START EXAM",
                 font=('Arial', 14, 'bold'),
                 bg=UI_COLORS['success'],
                 fg='#000000',
                 command=start_exam,
                 cursor='hand2',
                 relief=tk.FLAT,
                 padx=30,
                 pady=15).pack(pady=30)
    
    def run(self):
        """Run the launcher"""
        self.root.mainloop()


def check_dependencies():
    """Check if required packages are installed"""
    required_packages = [
        'keyboard',
        'psutil',
        'numpy',
    ]
    
    optional_packages = [
        'pyaudio',  # For audio monitoring
    ]
    
    missing = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print("❌ Missing required packages:")
        for pkg in missing:
            print(f"   - {pkg}")
        print("\nInstall with:")
        print(f"   pip install {' '.join(missing)}")
        
        response = input("\nDo you want to install them now? (y/n): ")
        if response.lower() == 'y':
            subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + missing)
            print("✅ Packages installed successfully!")
        else:
            print("⚠️ Cannot continue without required packages.")
            sys.exit(1)
    
    # Check optional packages
    missing_optional = []
    for package in optional_packages:
        try:
            __import__(package)
        except ImportError:
            missing_optional.append(package)
    
    if missing_optional:
        print("\n⚠️ Optional packages not found (some features will be disabled):")
        for pkg in missing_optional:
            print(f"   - {pkg}")
        print("\nYou can install them later with:")
        print(f"   pip install {' '.join(missing_optional)}")


def main():
    """Main entry point"""
    print("="*60)
    print("CBT Examination System v1.0")
    print("="*60)
    print()
    
    # Check dependencies
    print("Checking dependencies...")
    check_dependencies()
    print()
    
    # Check admin privileges
    if not is_admin():
        print("⚠️ WARNING: Not running as administrator!")
        print("   Some features (like Windows key blocking) may not work.")
        print("   For full functionality, run as administrator.")
        print()
    
    # Show system info
    sys_info = get_system_info()
    print("System Information:")
    print(f"   Platform: {sys_info['platform']}")
    print(f"   Architecture: {sys_info['architecture']}")
    print(f"   IP Address: {sys_info['ip']}")
    print(f"   Python: {sys_info['python_version'].split()[0]}")
    print()
    
    # Launch GUI
    print("Launching CBT System...")
    app = LauncherWindow()
    app.run()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Exiting...")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        input("\nPress Enter to exit...")
        sys.exit(1)