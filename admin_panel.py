# student_exam.py
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import time
from config import UI_COLORS, EXAM_INSTRUCTIONS, SYSTEM_CONFIG, SUPPORTED_LANGUAGES
from system_lock import SystemLockdown, WindowController
from code_executor import CodeExecutor
from ai_monitor import AIMonitor
from logger import ExamLogger
from network_manager import ExamClient
from utils import format_time

class StudentExamWindow:
    def __init__(self, student_id, server_ip=None):
        self.student_id = student_id
        self.server_ip = server_ip
        
        self.root = tk.Tk()
        self.root.title(f"CBT Exam - {student_id}")
        
        # Initialize components
        self.logger = ExamLogger(student_id, "exam_001")
        self.executor = CodeExecutor()
        self.lockdown = SystemLockdown(logger=self.logger, 
                                       on_violation=self.handle_violation)
        self.ai_monitor = AIMonitor(logger=self.logger,
                                    on_violation=self.handle_violation)
        
        # Network client (optional)
        self.client = None
        if server_ip:
            self.client = ExamClient(server_ip, student_id)
            self.client.on_command = self.handle_server_command
        
        # Exam state
        self.exam_started = False
        self.exam_time_left = SYSTEM_CONFIG['EXAM_DURATION']
        self.violation_count = 0
        self.timer_running = False
        
        # Show instructions first
        self.show_instructions()
    
    def show_instructions(self):
        """Show instruction page"""
        # Make fullscreen
        WindowController.fullscreen(self.root)
        WindowController.make_topmost(self.root)
        WindowController.disable_alt_f4(self.root)
        
        # Instruction frame
        inst_frame = tk.Frame(self.root, bg=UI_COLORS['bg_primary'])
        inst_frame.pack(fill='both', expand=True)
        
        # Title
        title = tk.Label(inst_frame, 
                        text="📋 EXAMINATION INSTRUCTIONS",
                        font=('Arial', 28, 'bold'),
                        bg=UI_COLORS['bg_primary'],
                        fg=UI_COLORS['accent'])
        title.pack(pady=30)
        
        # Instructions text
        inst_text = scrolledtext.ScrolledText(inst_frame,
                                              font=('Consolas', 11),
                                              bg=UI_COLORS['bg_secondary'],
                                              fg=UI_COLORS['text_primary'],
                                              wrap=tk.WORD,
                                              height=25,
                                              borderwidth=0,
                                              insertbackground=UI_COLORS['success'])
        inst_text.pack(padx=50, pady=20, fill='both', expand=True)
        inst_text.insert('1.0', EXAM_INSTRUCTIONS)
        inst_text.config(state='disabled')
        
        # Start button
        start_btn = tk.Button(inst_frame,
                             text="✅ START EXAM",
                             font=('Arial', 18, 'bold'),
                             bg=UI_COLORS['success'],
                             fg='#000000',
                             command=self.start_exam,
                             cursor='hand2',
                             relief=tk.FLAT,
                             padx=50,
                             pady=15)
        start_btn.pack(pady=30)
        
        # Hover effects
        start_btn.bind('<Enter>', lambda e: start_btn.config(bg='#00f0ff'))
        start_btn.bind('<Leave>', lambda e: start_btn.config(bg=UI_COLORS['success']))
    
    def start_exam(self):
        """Start the exam"""
        if self.exam_started:
            return
        
        # Clear instruction window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Connect to server if provided
        if self.client and self.server_ip:
            if not self.client.connect():
                messagebox.showerror("Connection Error", 
                                   "Failed to connect to exam server!")
                self.root.destroy()
                return
        
        # Build exam interface
        self.build_exam_interface()
        
        # Start lockdown
        self.lockdown.lock_system()
        
        # Start AI monitoring
        self.ai_monitor.start_monitoring()
        
        # Start timer
        self.exam_started = True
        self.start_timer()
        
        # Log exam start
        self.logger.log_activity('exam_started')
        
        print(f"✅ Exam started for {self.student_id}")
    
    def build_exam_interface(self):
        """Build the main exam interface"""
        # Main container
        main_frame = tk.Frame(self.root, bg=UI_COLORS['bg_primary'])
        main_frame.pack(fill='both', expand=True)
        
        # Top bar (Timer, Student Info, Violations)
        self.build_top_bar(main_frame)
        
        # Code editor section
        self.build_code_editor(main_frame)
        
        # Control panel
        self.build_control_panel(main_frame)
        
        # Output console
        self.build_output_console(main_frame)
    
    def build_top_bar(self, parent):
        """Build top status bar"""
        top_bar = tk.Frame(parent, bg=UI_COLORS['bg_secondary'], height=60)
        top_bar.pack(fill='x', padx=10, pady=10)
        top_bar.pack_propagate(False)
        
        # Student ID
        student_label = tk.Label(top_bar,
                                text=f"👤 {self.student_id}",
                                font=('Arial', 14, 'bold'),
                                bg=UI_COLORS['bg_secondary'],
                                fg=UI_COLORS['text_primary'])
        student_label.pack(side='left', padx=20)
        
        # Timer
        self.timer_label = tk.Label(top_bar,
                                    text="⏱ 00:00:00",
                                    font=('Arial', 20, 'bold'),
                                    bg=UI_COLORS['bg_secondary'],
                                    fg=UI_COLORS['success'])
        self.timer_label.pack(side='left', expand=True)
        
        # Violations
        self.violation_label = tk.Label(top_bar,
                                       text=f"⚠️ Violations: 0/{SYSTEM_CONFIG['MAX_VIOLATIONS']}",
                                       font=('Arial', 14, 'bold'),
                                       bg=UI_COLORS['bg_secondary'],
                                       fg=UI_COLORS['warning'])
        self.violation_label.pack(side='right', padx=20)
    
    def build_code_editor(self, parent):
        """Build code editor section"""
        editor_frame = tk.Frame(parent, bg=UI_COLORS['bg_primary'])
        editor_frame.pack(fill='both', expand=True, padx=10)
        
        # Language selector
        lang_frame = tk.Frame(editor_frame, bg=UI_COLORS['bg_primary'])
        lang_frame.pack(fill='x', pady=5)
        
        tk.Label(lang_frame, 
                text="Language:",
                font=('Arial', 12),
                bg=UI_COLORS['bg_primary'],
                fg=UI_COLORS['text_secondary']).pack(side='left', padx=5)
        
        self.lang_var = tk.StringVar(value='python')
        available_langs = self.executor.get_available_languages()
        
        for lang in available_langs:
            icon = SUPPORTED_LANGUAGES[lang]['icon']
            rb = tk.Radiobutton(lang_frame,
                               text=f"{icon} {lang.upper()}",
                               variable=self.lang_var,
                               value=lang,
                               font=('Arial', 11),
                               bg=UI_COLORS['bg_primary'],
                               fg=UI_COLORS['text_primary'],
                               selectcolor=UI_COLORS['bg_tertiary'],
                               activebackground=UI_COLORS['bg_primary'])
            rb.pack(side='left', padx=10)
        
        # Code editor
        self.code_editor = scrolledtext.ScrolledText(editor_frame,
                                                     font=('Consolas', 12),
                                                     bg=UI_COLORS['bg_secondary'],
                                                     fg=UI_COLORS['text_primary'],
                                                     insertbackground=UI_COLORS['success'],
                                                     selectbackground=UI_COLORS['bg_tertiary'],
                                                     wrap=tk.NONE,
                                                     height=15)
        self.code_editor.pack(fill='both', expand=True, pady=5)
        
        # Add line numbers effect
        self.code_editor.insert('1.0', '# Write your code here\n\n')
    
    def build_control_panel(self, parent):
        """Build control panel with buttons"""
        control_frame = tk.Frame(parent, bg=UI_COLORS['bg_primary'])
        control_frame.pack(fill='x', padx=10, pady=10)
        
        # RUN button
        run_btn = tk.Button(control_frame,
                           text="▶️ RUN CODE",
                           font=('Arial', 14, 'bold'),
                           bg=UI_COLORS['success'],
                           fg='#000000',
                           command=self.run_code,
                           cursor='hand2',
                           relief=tk.FLAT,
                           padx=30,
                           pady=10)
        run_btn.pack(side='left', padx=5)
        
        # Clear button
        clear_btn = tk.Button(control_frame,
                             text="🗑️ CLEAR",
                             font=('Arial', 12),
                             bg=UI_COLORS['bg_tertiary'],
                             fg=UI_COLORS['text_primary'],
                             command=self.clear_code,
                             cursor='hand2',
                             relief=tk.FLAT,
                             padx=20,
                             pady=10)
        clear_btn.pack(side='left', padx=5)
        
        # Save button
        save_btn = tk.Button(control_frame,
                            text="💾 SAVE",
                            font=('Arial', 12),
                            bg=UI_COLORS['bg_tertiary'],
                            fg=UI_COLORS['text_primary'],
                            command=self.save_code,
                            cursor='hand2',
                            relief=tk.FLAT,
                            padx=20,
                            pady=10)
        save_btn.pack(side='left', padx=5)
        
        # Terminal button (for package installation)
        term_btn = tk.Button(control_frame,
                            text="💻 TERMINAL",
                            font=('Arial', 12),
                            bg=UI_COLORS['bg_tertiary'],
                            fg=UI_COLORS['text_primary'],
                            command=self.open_terminal,
                            cursor='hand2',
                            relief=tk.FLAT,
                            padx=20,
                            pady=10)
        term_btn.pack(side='left', padx=5)
    
    def build_output_console(self, parent):
        """Build output console"""
        output_frame = tk.Frame(parent, bg=UI_COLORS['bg_primary'])
        output_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Label
        tk.Label(output_frame,
                text="📟 OUTPUT CONSOLE",
                font=('Arial', 12, 'bold'),
                bg=UI_COLORS['bg_primary'],
                fg=UI_COLORS['text_secondary']).pack(anchor='w', pady=5)
        
        # Console
        self.output_console = scrolledtext.ScrolledText(output_frame,
                                                        font=('Consolas', 11),
                                                        bg='#000000',
                                                        fg='#00ff00',
                                                        height=10,
                                                        wrap=tk.WORD,
                                                        insertbackground='#00ff00')
        self.output_console.pack(fill='both', expand=True)
        self.output_console.insert('1.0', '>>> Ready to execute code...\n')
        self.output_console.config(state='disabled')
    
    def run_code(self):
        """Execute the code"""
        code = self.code_editor.get('1.0', 'end-1c')
        language = self.lang_var.get()
        
        if not code.strip():
            self.write_output("❌ No code to execute!\n", 'error')
            return
        
        self.write_output(f"\n{'='*60}\n", 'info')
        self.write_output(f"▶️ Executing {language.upper()} code...\n", 'info')
        self.write_output(f"{'='*60}\n\n", 'info')
        
        # Execute in separate thread
        threading.Thread(target=self._execute_code_thread,
                        args=(code, language),
                        daemon=True).start()
    
    def _execute_code_thread(self, code, language):
        """Execute code in background thread"""
        result = self.executor.execute(code, language)
        
        # Log execution
        self.logger.log_code_execution(language, code, 
                                       result['output'], 
                                       result['success'])
        
        # Display output
        if result['success']:
            self.write_output(result['output'] + "\n", 'success')
            self.write_output("\n✅ Execution completed successfully\n", 'success')
        else:
            self.write_output(result['output'] + "\n", 'error')
            self.write_output("\n❌ Execution failed\n", 'error')
    
    def write_output(self, text, msg_type='normal'):
        """Write to output console"""
        self.output_console.config(state='normal')
        
        if msg_type == 'error':
            self.output_console.insert('end', text, 'error')
            self.output_console.tag_config('error', foreground='#ff4757')
        elif msg_type == 'success':
            self.output_console.insert('end', text, 'success')
            self.output_console.tag_config('success', foreground='#00d9ff')
        elif msg_type == 'info':
            self.output_console.insert('end', text, 'info')
            self.output_console.tag_config('info', foreground='#ffa500')
        else:
            self.output_console.insert('end', text)
        
        self.output_console.see('end')
        self.output_console.config(state='disabled')
    
    def clear_code(self):
        """Clear code editor"""
        self.code_editor.delete('1.0', 'end')
        self.code_editor.insert('1.0', '# Write your code here\n\n')
    
    def save_code(self):
        """Save current code"""
        code = self.code_editor.get('1.0', 'end-1c')
        language = self.lang_var.get()
        
        from utils import get_temp_file_path
        filepath = get_temp_file_path(
            SUPPORTED_LANGUAGES[language]['extension'],
            self.student_id
        )
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(code)
        
        self.write_output(f"💾 Code saved to: {filepath}\n", 'info')
        self.logger.log_activity('code_saved', {'filepath': str(filepath)})
    
    def open_terminal(self):
        """Open terminal dialog for package installation"""
        term_window = tk.Toplevel(self.root)
        term_window.title("Terminal - Package Installation")
        term_window.geometry("600x400")
        term_window.configure(bg=UI_COLORS['bg_primary'])
        
        WindowController.make_topmost(term_window)
        
        # Instructions
        tk.Label(term_window,
                text="📦 Install Python Packages",
                font=('Arial', 14, 'bold'),
                bg=UI_COLORS['bg_primary'],
                fg=UI_COLORS['accent']).pack(pady=10)
        
        tk.Label(term_window,
                text="Enter package name (e.g., numpy, matplotlib)",
                font=('Arial', 10),
                bg=UI_COLORS['bg_primary'],
                fg=UI_COLORS['text_secondary']).pack()
        
        # Input
        input_frame = tk.Frame(term_window, bg=UI_COLORS['bg_primary'])
        input_frame.pack(fill='x', padx=20, pady=10)
        
        package_entry = tk.Entry(input_frame,
                                font=('Consolas', 12),
                                bg=UI_COLORS['bg_secondary'],
                                fg=UI_COLORS['text_primary'],
                                insertbackground=UI_COLORS['success'])
        package_entry.pack(side='left', fill='x', expand=True, padx=5)
        
        # Output
        term_output = scrolledtext.ScrolledText(term_window,
                                                font=('Consolas', 10),
                                                bg='#000000',
                                                fg='#00ff00',
                                                height=15)
        term_output.pack(fill='both', expand=True, padx=20, pady=10)
        
        def install_package():
            package = package_entry.get().strip()
            if not package:
                return
            
            term_output.insert('end', f"\n>>> Installing {package}...\n")
            term_output.see('end')
            
            result = self.executor.install_package(package)
            term_output.insert('end', result['output'] + '\n')
            term_output.see('end')
            
            package_entry.delete(0, 'end')
        
        install_btn = tk.Button(input_frame,
                               text="INSTALL",
                               font=('Arial', 11, 'bold'),
                               bg=UI_COLORS['success'],
                               fg='#000000',
                               command=install_package,
                               padx=20)
        install_btn.pack(side='right')
    
    def start_timer(self):
        """Start exam timer"""
        self.timer_running = True
        threading.Thread(target=self._timer_thread, daemon=True).start()
    
    def _timer_thread(self):
        """Timer countdown thread"""
        while self.timer_running and self.exam_time_left > 0:
            time.sleep(1)
            self.exam_time_left -= 1
            
            # Update timer display
            time_str = format_time(self.exam_time_left)
            self.timer_label.config(text=f"⏱ {time_str}")
            
            # Change color when time is running out
            if self.exam_time_left <= 300:  # 5 minutes
                self.timer_label.config(fg=UI_COLORS['danger'])
            elif self.exam_time_left <= 600:  # 10 minutes
                self.timer_label.config(fg=UI_COLORS['warning'])
        
        if self.exam_time_left <= 0:
            self.end_exam("time_expired")
    
    def handle_violation(self, message):
        """Handle violation from monitoring systems"""
        self.violation_count += 1
        
        # Update violation display
        self.violation_label.config(
            text=f"⚠️ Violations: {self.violation_count}/{SYSTEM_CONFIG['MAX_VIOLATIONS']}"
        )
        
        # Change color based on severity
        if self.violation_count >= SYSTEM_CONFIG['MAX_VIOLATIONS']:
            self.violation_label.config(fg=UI_COLORS['danger'])
            self.end_exam("max_violations")
        elif self.violation_count >= SYSTEM_CONFIG['MAX_VIOLATIONS'] - 2:
            self.violation_label.config(fg=UI_COLORS['danger'])
        
        # Show warning
        self.write_output(f"\n⚠️ WARNING: {message}\n", 'error')
        
        # Send to server
        if self.client:
            self.client.send_violation('violation', message)
    
    def handle_server_command(self, command, data):
        """Handle commands from server"""
        if command == 'end_exam':
            self.end_exam("admin_termination")
    
    def end_exam(self, reason):
        """End the exam"""
        if not self.exam_started:
            return
        
        self.exam_started = False
        self.timer_running = False
        
        # Log exam end
        self.logger.log_exam_end(reason)
        
        # Send to server
        if self.client:
            self.client.send_exam_ended(reason)
        
        # Stop monitoring
        self.ai_monitor.stop_monitoring()
        
        # Release lockdown
        self.lockdown.unlock_system()
        
        # Show result
        messagebox.showinfo("Exam Ended", 
                          f"Your exam has ended.\nReason: {reason}\n\n"
                          f"Total violations: {self.violation_count}\n"
                          f"Time used: {format_time(SYSTEM_CONFIG['EXAM_DURATION'] - self.exam_time_left)}")
        
        self.root.destroy()
    
    def run(self):
        """Run the application"""
        self.root.mainloop()


if __name__ == "__main__":
    # Test mode
    student_id = input("Enter Student ID: ")
    server_ip = input("Enter Server IP (or press Enter to skip): ").strip() or None
    
    app = StudentExamWindow(student_id, server_ip)
    app.run()