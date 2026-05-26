"""
Custom Script Runner
Import and execute personalized Python scripts
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import subprocess
import sys
import os
import threading
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from main import ToolkitApp

class CustomScriptRunner(ttk.Frame):
    def __init__(self, parent, app: 'ToolkitApp'):
        super().__init__(parent)
        self.app = app
        self.script_path = tk.StringVar()
        self._create_widgets()

    def _create_widgets(self):
        header = ttk.Frame(self)
        header.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(header, text="← Back", command=self.app.show_dashboard, width=10).pack(side="left")
        ttk.Label(header, text="🐍 Custom Script Runner", font=("Segoe UI", 16, "bold")).pack(side="left", padx=20)
        
        content = ttk.Frame(self, padding=20)
        content.pack(fill="both", expand=True)
        
        # Script Selection
        file_frame = ttk.LabelFrame(content, text="Script Configuration", padding=15)
        file_frame.pack(fill="x", pady=(0, 20))
        
        ttk.Label(file_frame, text="Select Python Script:").pack(anchor="w")
        entry_frame = ttk.Frame(file_frame)
        entry_frame.pack(fill="x", pady=5)
        
        ttk.Entry(entry_frame, textvariable=self.script_path).pack(side="left", fill="x", expand=True, padx=(0, 5))
        ttk.Button(entry_frame, text="Browse", command=self._browse_script).pack(side="left")
        
        ttk.Label(file_frame, text="Arguments (Optional):").pack(anchor="w", pady=(10, 0))
        self.args_var = tk.StringVar()
        ttk.Entry(file_frame, textvariable=self.args_var).pack(fill="x", pady=5)
        
        # Actions
        btn_frame = ttk.Frame(content)
        btn_frame.pack(fill="x", pady=(0, 10))
        
        self.run_btn = ttk.Button(btn_frame, text="▶ Run Script", style="Accent.TButton", command=self._execute_script)
        self.run_btn.pack(side="left", padx=5)
        
        ttk.Button(btn_frame, text="🗑 Clear Console", command=self._clear_console).pack(side="left", padx=5)
        
        # Console Output
        ttk.Label(content, text="Console Output:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(10, 5))
        self.console = scrolledtext.ScrolledText(content, bg="black", fg="#00FF00", font=("Consolas", 10), insertbackground="white")
        self.console.pack(fill="both", expand=True)

    def _browse_script(self):
        path = filedialog.askopenfilename(filetypes=[("Python Scripts", "*.py")])
        if path:
            self.script_path.set(path)

    def _clear_console(self):
        self.console.delete("1.0", tk.END)

    def _execute_script(self):
        path = self.script_path.get().strip()
        if not path or not os.path.exists(path):
            messagebox.showwarning("File Missing", "Please select a valid Python script.")
            return
            
        self.run_btn.config(state="disabled")
        self.console.insert(tk.END, f"\n--- Starting: {os.path.basename(path)} ---\n")
        
        threading.Thread(target=self._run_thread, args=(path,), daemon=True).start()

    def _run_thread(self, path):
        args = self.args_var.get().split()
        cmd = [sys.executable, "-u", path] + args
        
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True
            )
            
            for line in process.stdout:
                self._append_console(line)
            
            process.wait()
            self._append_console(f"\n--- Process finished with exit code {process.returncode} ---\n")
            
        except Exception as e:
            self._append_console(f"ERROR: {str(e)}\n")
        finally:
            self.after(0, lambda: self.run_btn.config(state="normal"))

    def _append_console(self, text):
        self.after(0, lambda: self._do_append(text))

    def _do_append(self, text):
        self.console.insert(tk.END, text)
        self.console.see(tk.END)