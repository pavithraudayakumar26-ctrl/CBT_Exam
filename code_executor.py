# code_executor.py
import subprocess
import sys
import os
import tempfile
import shutil
from pathlib import Path
from config import SUPPORTED_LANGUAGES, TEMP_DIR
from utils import get_temp_file_path, check_command_exists

class CodeExecutor:
    def __init__(self):
        self.temp_dir = TEMP_DIR
        self.supported = self._check_available_languages()
    
    def _check_available_languages(self):
        """Check which languages are available"""
        available = {}
        
        # Check Python
        available['python'] = check_command_exists('python') or check_command_exists('python3')
        
        # Check C/C++
        available['c'] = check_command_exists('gcc')
        available['cpp'] = check_command_exists('g++')
        
        # Check Java
        available['java'] = check_command_exists('javac')
        
        # Check JavaScript
        available['javascript'] = check_command_exists('node')
        
        return available
    
    def execute(self, code, language, timeout=10):
        """Execute code in specified language"""
        if language not in self.supported or not self.supported[language]:
            return {
                'success': False,
                'output': f"Error: {language} compiler/interpreter not found.\n"
                         f"Please install {language} and add to PATH.",
                'error': 'Compiler not available'
            }
        
        executor_method = getattr(self, f'_execute_{language}', None)
        
        if not executor_method:
            return {
                'success': False,
                'output': f"Error: Execution not implemented for {language}",
                'error': 'Not implemented'
            }
        
        try:
            return executor_method(code, timeout)
        except Exception as e:
            return {
                'success': False,
                'output': f"Execution Error: {str(e)}",
                'error': str(e)
            }
    
    def _execute_python(self, code, timeout):
        """Execute Python code"""
        temp_file = get_temp_file_path('.py')
        
        try:
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(code)
            
            # Use current Python interpreter
            result = subprocess.run(
                [sys.executable, str(temp_file)],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=self.temp_dir
            )
            
            output = result.stdout
            if result.stderr:
                output += "\n" + result.stderr
            
            return {
                'success': result.returncode == 0,
                'output': output or "Code executed successfully (no output)",
                'error': result.stderr if result.returncode != 0 else None
            }
        
        finally:
            if temp_file.exists():
                temp_file.unlink()
    
    def _execute_c(self, code, timeout):
        """Execute C code"""
        temp_source = get_temp_file_path('.c')
        temp_exe = temp_source.with_suffix('.exe')
        
        try:
            # Write source
            with open(temp_source, 'w', encoding='utf-8') as f:
                f.write(code)
            
            # Compile
            compile_result = subprocess.run(
                ['gcc', str(temp_source), '-o', str(temp_exe)],
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            if compile_result.returncode != 0:
                return {
                    'success': False,
                    'output': f"Compilation Error:\n{compile_result.stderr}",
                    'error': compile_result.stderr
                }
            
            # Execute
            run_result = subprocess.run(
                [str(temp_exe)],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=self.temp_dir
            )
            
            output = run_result.stdout
            if run_result.stderr:
                output += "\n" + run_result.stderr
            
            return {
                'success': run_result.returncode == 0,
                'output': output or "Code executed successfully (no output)",
                'error': run_result.stderr if run_result.returncode != 0 else None
            }
        
        finally:
            if temp_source.exists():
                temp_source.unlink()
            if temp_exe.exists():
                temp_exe.unlink()
    
    def _execute_cpp(self, code, timeout):
        """Execute C++ code"""
        temp_source = get_temp_file_path('.cpp')
        temp_exe = temp_source.with_suffix('.exe')
        
        try:
            # Write source
            with open(temp_source, 'w', encoding='utf-8') as f:
                f.write(code)
            
            # Compile
            compile_result = subprocess.run(
                ['g++', str(temp_source), '-o', str(temp_exe)],
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            if compile_result.returncode != 0:
                return {
                    'success': False,
                    'output': f"Compilation Error:\n{compile_result.stderr}",
                    'error': compile_result.stderr
                }
            
            # Execute
            run_result = subprocess.run(
                [str(temp_exe)],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=self.temp_dir
            )
            
            output = run_result.stdout
            if run_result.stderr:
                output += "\n" + run_result.stderr
            
            return {
                'success': run_result.returncode == 0,
                'output': output or "Code executed successfully (no output)",
                'error': run_result.stderr if run_result.returncode != 0 else None
            }
        
        finally:
            if temp_source.exists():
                temp_source.unlink()
            if temp_exe.exists():
                temp_exe.unlink()
    
    def _execute_java(self, code, timeout):
        """Execute Java code"""
        # Extract class name from code
        import re
        match = re.search(r'public\s+class\s+(\w+)', code)
        
        if not match:
            return {
                'success': False,
                'output': "Error: No public class found. Java code must have a public class.",
                'error': 'Invalid Java code'
            }
        
        class_name = match.group(1)
        temp_source = self.temp_dir / f"{class_name}.java"
        
        try:
            # Write source
            with open(temp_source, 'w', encoding='utf-8') as f:
                f.write(code)
            
            # Compile
            compile_result = subprocess.run(
                ['javac', str(temp_source)],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=self.temp_dir
            )
            
            if compile_result.returncode != 0:
                return {
                    'success': False,
                    'output': f"Compilation Error:\n{compile_result.stderr}",
                    'error': compile_result.stderr
                }
            
            # Execute
            run_result = subprocess.run(
                ['java', class_name],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=self.temp_dir
            )
            
            output = run_result.stdout
            if run_result.stderr:
                output += "\n" + run_result.stderr
            
            return {
                'success': run_result.returncode == 0,
                'output': output or "Code executed successfully (no output)",
                'error': run_result.stderr if run_result.returncode != 0 else None
            }
        
        finally:
            if temp_source.exists():
                temp_source.unlink()
            class_file = self.temp_dir / f"{class_name}.class"
            if class_file.exists():
                class_file.unlink()
    
    def _execute_javascript(self, code, timeout):
        """Execute JavaScript code"""
        temp_file = get_temp_file_path('.js')
        
        try:
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(code)
            
            result = subprocess.run(
                ['node', str(temp_file)],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=self.temp_dir
            )
            
            output = result.stdout
            if result.stderr:
                output += "\n" + result.stderr
            
            return {
                'success': result.returncode == 0,
                'output': output or "Code executed successfully (no output)",
                'error': result.stderr if result.returncode != 0 else None
            }
        
        finally:
            if temp_file.exists():
                temp_file.unlink()
    
    def install_package(self, package_name, language='python'):
        """Install package (primarily for Python)"""
        if language == 'python':
            try:
                result = subprocess.run(
                    [sys.executable, '-m', 'pip', 'install', package_name],
                    capture_output=True,
                    text=True,
                    timeout=60
                )
                
                return {
                    'success': result.returncode == 0,
                    'output': result.stdout + "\n" + result.stderr
                }
            except Exception as e:
                return {
                    'success': False,
                    'output': f"Installation failed: {str(e)}"
                }
        else:
            return {
                'success': False,
                'output': f"Package installation not supported for {language}"
            }
    
    def get_available_languages(self):
        """Get list of available languages"""
        return [lang for lang, available in self.supported.items() if available]