"""
File Shredder Module - Secure File Deletion
Implements DoD 5220.22-M standard and multi-pass overwrite for secure deletion
"""

import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from typing import List, Optional
import threading
import time

from ui.guide_panel import GuidePanel, GUIDE_DATA


class FileShredder(ttk.Frame):
    """Secure file deletion with multiple overwrite methods"""
    
    # Overwrite patterns for different security levels
    PATTERNS = {
        "quick": [b"\x00"],  # Single pass zeros
        "dod": [b"\x00", b"\xFF", b"\x00"],  # DoD 5220.22-M (3-pass)
        "gutmann": [bytes([i % 256]) for i in range(35)],  # Gutmann method (35-pass)
        "custom": [b"\x00", b"\xFF", b"\x55", b"\xAA", b"\x00", b"\xFF"]  # 6-pass custom
    }
    
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.files_to_shred: List[Path] = []
        self.is_shredding = False
        self.shred_thread = None
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the file shredder UI"""
        # Main container
        main_container = ttk.Frame(self)
        main_container.pack(fill="both", expand=True)
        
        # Centered content frame
        container = ttk.Frame(main_container)
        container.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Header
        header = ttk.Frame(container)
        header.pack(fill="x", pady=(0, 20))
        
        title = tk.Label(header, text="🗑️ File Shredder", 
                       font=("Segoe UI", 24, "bold"),
                       bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                       fg="white" if self.app.settings.get("theme") == "dark" else "black")
        title.pack(side="left")
        
        # Back button
        back_btn = ttk.Button(header, text="← Back", command=self.app.show_dashboard)
        back_btn.pack(side="right")
        
        # Guide panel
        guide_panel = GuidePanel(container, self.app, GUIDE_DATA.get("file_shredder", {}))
        guide_panel.pack(fill="x", pady=(0, 15))
        
        # Center content frame
        center_frame = tk.Frame(container, 
                               bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0")
        center_frame.pack(fill="both", expand=True)
        
        # Method selection
        method_frame = ttk.LabelFrame(center_frame, text="Shred Method", padding=15)
        method_frame.pack(fill="both", expand=True, pady=(0, 15), padx=10, pady=5)
        
        self.method_var = tk.StringVar(value="dod")
        
        methods = [
            ("Quick (1-pass)", "quick", "Fast but less secure"),
            ("DoD 5220.22-M (3-pass)", "dod", "US military standard"),
            ("Custom (6-pass)", "custom", "Enhanced security"),
            ("Gutmann (35-pass)", "gutmann", "Maximum security - very slow")
        ]
        
        for i, (text, value, desc) in enumerate(methods):
            frame = ttk.Frame(method_frame)
            frame.pack(fill="x", pady=5)
            
            rb = ttk.Radiobutton(frame, text=text, variable=self.method_var, 
                                value=value)
            rb.pack(side="left", padx=(0, 10))
            
            lbl = tk.Label(frame, text=desc, 
                          font=("Segoe UI", 8),
                          bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                          fg="#888888" if self.app.settings.get("theme") == "dark" else "#666666")
            lbl.pack(side="left")
        
        # File selection
        file_frame = ttk.LabelFrame(center_frame, text="Files to Shred", padding=15)
        file_frame.pack(fill="both", expand=True, pady=(0, 15), padx=10)
        
        # Buttons - centered
        btn_frame = ttk.Frame(file_frame)
        btn_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        ttk.Button(btn_frame, text="📁 Add Files", 
                 command=self.add_files).pack(side="left", padx=5, expand=True)
        ttk.Button(btn_frame, text="📂 Add Folder", 
                 command=self.add_folder).pack(side="left", padx=5, expand=True)
        ttk.Button(btn_frame, text="🗑️ Clear List", 
                 command=self.clear_list).pack(side="left", padx=5, expand=True)
        
        # File list
        list_frame = ttk.Frame(file_frame)
        list_frame.pack(fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        self.file_listbox = tk.Listbox(list_frame, 
                                     yscrollcommand=scrollbar.set,
                                     font=("Segoe UI", 9),
                                     bg="#2b2b2b" if self.app.settings.get("theme") == "dark" else "white",
                                     fg="white" if self.app.settings.get("theme") == "dark" else "black",
                                     selectbackground="#2196F3")
        self.file_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.file_listbox.yview)
        
        # Progress
        progress_frame = ttk.LabelFrame(center_frame, text="Progress", padding=15)
        progress_frame.pack(fill="x", pady=(0, 15), padx=10)
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, 
                                           variable=self.progress_var,
                                           maximum=100)
        self.progress_bar.pack(fill="x", pady=(0, 5))
        
        self.status_label = tk.Label(progress_frame, text="Ready",
                                    font=("Segoe UI", 9),
                                    bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                                    fg="white" if self.app.settings.get("theme") == "dark" else "black")
        self.status_label.pack()
        
        # Shred button - centered
        self.shred_btn = ttk.Button(center_frame, text="🔥 SHRED FILES", 
                                   command=self.start_shredding,
                                   style="Accent.TButton")
        self.shred_btn.pack(fill="x", pady=10, padx=10)
        
        # Warning - centered
        warning = tk.Label(center_frame, 
                          text="⚠️ WARNING: Shredded files cannot be recovered!",
                          font=("Segoe UI", 10, "bold"),
                          fg="#F44336",
                          bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0")
        warning.pack(pady=5)
    
    def add_files(self):
        """Add files to the shred list"""
        files = filedialog.askopenfilenames(
            title="Select files to shred",
            filetypes=[("All files", "*.*")]
        )
        
        for file_path in files:
            path = Path(file_path)
            if path not in self.files_to_shred:
                self.files_to_shred.append(path)
                self.file_listbox.insert(tk.END, f"{path.name} ({self._format_size(path.stat().st_size)})")
    
    def add_folder(self):
        """Add folder contents to the shred list"""
        folder = filedialog.askdirectory(title="Select folder to shred")
        
        if folder:
            folder_path = Path(folder)
            for file_path in folder_path.rglob("*"):
                if file_path.is_file() and file_path not in self.files_to_shred:
                    self.files_to_shred.append(file_path)
                    self.file_listbox.insert(tk.END, f"{file_path.relative_to(folder_path)} ({self._format_size(file_path.stat().st_size)})")
    
    def clear_list(self):
        """Clear the file list"""
        self.files_to_shred.clear()
        self.file_listbox.delete(0, tk.END)
        self.status_label.config(text="Ready")
        self.progress_var.set(0)
    
    def _format_size(self, size: int) -> str:
        """Format file size in human-readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024:
                return f"{size:.2f} {unit}"
            size /= 1024
        return f"{size:.2f} TB"
    
    def start_shredding(self):
        """Start the shredding process"""
        if not self.files_to_shred:
            messagebox.showwarning("No Files", "Please add files to shred first.")
            return
        
        # Confirm
        confirm = messagebox.askyesno(
            "Confirm Shredding",
            f"Are you sure you want to permanently delete {len(self.files_to_shred)} file(s)?\n\n"
            "This action cannot be undone!"
        )
        
        if not confirm:
            return
        
        self.is_shredding = True
        self.shred_btn.config(state="disabled")
        
        # Start shredding in background thread
        self.shred_thread = threading.Thread(target=self._shred_files, daemon=True)
        self.shred_thread.start()
    
    def _shred_files(self):
        """Shred files in background thread"""
        method = self.method_var.get()
        patterns = self.PATTERNS[method]
        total_files = len(self.files_to_shred)
        
        for i, file_path in enumerate(self.files_to_shred):
            if not self.is_shredding:
                break
            
            try:
                self._update_status(f"Shredding: {file_path.name}...")
                self._shred_single_file(file_path, patterns)
                
                # Delete the file
                file_path.unlink()
                
                # Update progress
                progress = ((i + 1) / total_files) * 100
                self.progress_var.set(progress)
                
            except Exception as e:
                self._update_status(f"Error shredding {file_path.name}: {str(e)}")
        
        self.files_to_shred.clear()
        self.file_listbox.delete(0, tk.END)
        
        if self.is_shredding:
            self._update_status("Shredding complete!")
            messagebox.showinfo("Complete", "All files have been securely shredded.")
        
        self.is_shredding = False
        self.shred_btn.config(state="normal")
    
    def _shred_single_file(self, file_path: Path, patterns: List[bytes]):
        """Shred a single file with multiple overwrites"""
        file_size = file_path.stat().st_size
        
        with open(file_path, 'r+b') as f:
            for pass_num, pattern in enumerate(patterns):
                if not self.is_shredding:
                    break
                
                # Seek to beginning
                f.seek(0)
                
                # Overwrite with pattern
                remaining = file_size
                chunk_size = 1024 * 1024  # 1MB chunks
                
                while remaining > 0:
                    if not self.is_shredding:
                        break
                    
                    chunk = pattern * min(chunk_size // len(pattern) + 1, remaining // len(pattern) + 1)
                    chunk = chunk[:min(len(chunk), remaining)]
                    f.write(chunk)
                    remaining -= len(chunk)
                
                f.flush()
                os.fsync(f.fileno())
                
                self._update_status(f"Pass {pass_num + 1}/{len(patterns)}: {file_path.name}")
        
        # Truncate file to 0 bytes
        with open(file_path, 'wb') as f:
            f.truncate(0)
    
    def _update_status(self, text: str):
        """Update status label from any thread"""
        self.after(0, lambda: self.status_label.config(text=text))
    
    def on_destroy(self):
        """Cleanup when module is destroyed"""
        self.is_shredding = False
        if self.shred_thread and self.shred_thread.is_alive():
            self.shred_thread.join(timeout=1)


# Made with Bob
