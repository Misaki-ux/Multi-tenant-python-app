"""
File Hash Checker Module
Compute and verify file hashes (MD5, SHA1, SHA256)
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from typing import TYPE_CHECKING
import hashlib
from pathlib import Path
import threading

if TYPE_CHECKING:
    from main import ToolkitApp


class FileHashChecker(ttk.Frame):
    """File hash computation and verification"""
    
    def __init__(self, parent, app: 'ToolkitApp'):
        """
        Initialize file hash checker
        
        Args:
            parent: Parent widget
            app: Main application instance
        """
        super().__init__(parent)
        self.app = app
        
        self.current_file = None
        self.computing = False
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create hash checker widgets"""
        # Header
        header = ttk.Frame(self)
        header.pack(fill="x", padx=10, pady=10)
        
        back_btn = ttk.Button(header, text="← Back", command=self.app.show_dashboard, width=10)
        back_btn.pack(side="left")
        
        title_label = ttk.Label(header, text="🔍 File Hash Checker", font=("Segoe UI", 16, "bold"))
        title_label.pack(side="left", padx=20)
        
        # Main content
        content = ttk.Frame(self, padding=20)
        content.pack(fill="both", expand=True, padx=10, pady=10)
        
        # File selection
        file_frame = ttk.LabelFrame(content, text="File Selection", padding=15)
        file_frame.pack(fill="x", pady=(0, 20))
        
        file_inner = ttk.Frame(file_frame)
        file_inner.pack(fill="x")
        
        ttk.Label(file_inner, text="File:").pack(side="left", padx=(0, 5))
        self.file_var = tk.StringVar()
        file_entry = ttk.Entry(file_inner, textvariable=self.file_var, state="readonly")
        file_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        ttk.Button(file_inner, text="Browse...", command=self._browse_file, width=12).pack(side="left")
        
        # File info
        self.file_info_label = ttk.Label(file_frame, text="", font=("Segoe UI", 9), foreground="gray")
        self.file_info_label.pack(anchor="w", pady=(10, 0))
        
        # Hash algorithms
        algo_frame = ttk.LabelFrame(content, text="Hash Algorithms", padding=15)
        algo_frame.pack(fill="x", pady=(0, 20))
        
        self.md5_var = tk.BooleanVar(value=True)
        self.sha1_var = tk.BooleanVar(value=True)
        self.sha256_var = tk.BooleanVar(value=True)
        
        ttk.Checkbutton(algo_frame, text="MD5", variable=self.md5_var).pack(anchor="w", pady=2)
        ttk.Checkbutton(algo_frame, text="SHA-1", variable=self.sha1_var).pack(anchor="w", pady=2)
        ttk.Checkbutton(algo_frame, text="SHA-256", variable=self.sha256_var).pack(anchor="w", pady=2)
        
        # Compute button
        self.compute_btn = ttk.Button(content, text="🔐 Compute Hashes", command=self._compute_hashes, state="disabled")
        self.compute_btn.pack(pady=10)
        
        # Progress
        self.progress_var = tk.StringVar(value="")
        self.progress_label = ttk.Label(content, textvariable=self.progress_var, font=("Segoe UI", 9))
        self.progress_label.pack(pady=5)
        
        # Results
        results_frame = ttk.LabelFrame(content, text="Hash Results", padding=15)
        results_frame.pack(fill="both", expand=True, pady=(0, 20))
        
        self.results_text = tk.Text(results_frame, height=10, width=70, state="disabled", font=("Courier", 9))
        results_scrollbar = ttk.Scrollbar(results_frame, command=self.results_text.yview)
        self.results_text.configure(yscrollcommand=results_scrollbar.set)
        
        self.results_text.pack(side="left", fill="both", expand=True)
        results_scrollbar.pack(side="right", fill="y")
        
        # Verification
        verify_frame = ttk.LabelFrame(content, text="Hash Verification", padding=15)
        verify_frame.pack(fill="x")
        
        ttk.Label(verify_frame, text="Compare with known hash:").pack(anchor="w", pady=(0, 5))
        
        verify_inner = ttk.Frame(verify_frame)
        verify_inner.pack(fill="x")
        
        self.verify_var = tk.StringVar()
        verify_entry = ttk.Entry(verify_inner, textvariable=self.verify_var)
        verify_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        ttk.Button(verify_inner, text="Verify", command=self._verify_hash, width=12).pack(side="left")
        
        self.verify_result_label = ttk.Label(verify_frame, text="", font=("Segoe UI", 10, "bold"))
        self.verify_result_label.pack(anchor="w", pady=(10, 0))
    
    def _browse_file(self):
        """Browse for file"""
        filename = filedialog.askopenfilename(
            title="Select File",
            filetypes=[("All Files", "*.*")]
        )
        
        if filename:
            self.current_file = Path(filename)
            self.file_var.set(str(self.current_file))
            
            # Show file info
            size = self.current_file.stat().st_size
            size_str = self._format_size(size)
            self.file_info_label.config(text=f"Size: {size_str}")
            
            # Enable compute button
            self.compute_btn.config(state="normal")
            
            # Clear previous results
            self.results_text.config(state="normal")
            self.results_text.delete("1.0", tk.END)
            self.results_text.config(state="disabled")
            self.verify_result_label.config(text="")
    
    def _format_size(self, size: int) -> str:
        """Format byte size to human readable"""
        size_float = float(size)
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_float < 1024.0:
                return f"{size_float:.2f} {unit}"
            size_float /= 1024.0
        return f"{size_float:.2f} PB"
    
    def _compute_hashes(self):
        """Compute file hashes"""
        if not self.current_file or not self.current_file.exists():
            messagebox.showerror("Error", "Please select a valid file")
            return
        
        if not any([self.md5_var.get(), self.sha1_var.get(), self.sha256_var.get()]):
            messagebox.showwarning("No Algorithm", "Please select at least one hash algorithm")
            return
        
        if self.computing:
            return
        
        # Disable button
        self.compute_btn.config(state="disabled")
        self.computing = True
        
        # Clear results
        self.results_text.config(state="normal")
        self.results_text.delete("1.0", tk.END)
        self.results_text.insert("1.0", "Computing hashes...\n\n")
        self.results_text.config(state="disabled")
        
        # Compute in thread
        thread = threading.Thread(target=self._compute_hashes_thread, daemon=True)
        thread.start()
    
    def _compute_hashes_thread(self):
        """Compute hashes in background thread"""
        try:
            results = {}
            
            # Prepare hash objects
            hashers = {}
            if self.md5_var.get():
                hashers['MD5'] = hashlib.md5()
            if self.sha1_var.get():
                hashers['SHA-1'] = hashlib.sha1()
            if self.sha256_var.get():
                hashers['SHA-256'] = hashlib.sha256()
            
            # Read file in chunks
            if not self.current_file:
                return
            file_size = self.current_file.stat().st_size
            chunk_size = 8192
            bytes_read = 0
            
            with open(self.current_file, 'rb') as f:
                while True:
                    chunk = f.read(chunk_size)
                    if not chunk:
                        break
                    
                    for hasher in hashers.values():
                        hasher.update(chunk)
                    
                    bytes_read += len(chunk)
                    progress = (bytes_read / file_size) * 100
                    self.after(0, lambda p=progress: self.progress_var.set(f"Progress: {p:.1f}%"))
            
            # Get results
            for name, hasher in hashers.items():
                results[name] = hasher.hexdigest()
            
            # Update UI
            self.after(0, lambda: self._display_results(results))
            
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Error", f"Failed to compute hashes: {str(e)}"))
        finally:
            self.after(0, lambda: self._finish_computing())
    
    def _display_results(self, results: dict):
        """Display hash results"""
        self.results_text.config(state="normal")
        self.results_text.delete("1.0", tk.END)
        
        if self.current_file:
            self.results_text.insert("1.0", f"File: {self.current_file.name}\n")
            self.results_text.insert(tk.END, f"Path: {self.current_file}\n\n")
        else:
            self.results_text.insert("1.0", "File: Unknown\n\n")
        self.results_text.insert(tk.END, "="*70 + "\n\n")
        
        for algo, hash_value in results.items():
            self.results_text.insert(tk.END, f"{algo}:\n")
            self.results_text.insert(tk.END, f"  {hash_value}\n\n")
        
        self.results_text.config(state="disabled")
        
        # Store for verification
        self.computed_hashes = results
    
    def _finish_computing(self):
        """Finish computing process"""
        self.computing = False
        self.compute_btn.config(state="normal")
        self.progress_var.set("Complete!")
    
    def _verify_hash(self):
        """Verify hash against known value"""
        known_hash = self.verify_var.get().strip().lower()
        
        if not known_hash:
            messagebox.showwarning("Input Required", "Please enter a hash to verify")
            return
        
        if not hasattr(self, 'computed_hashes') or not self.computed_hashes:
            messagebox.showwarning("No Hashes", "Please compute hashes first")
            return
        
        # Check against all computed hashes
        match_found = False
        matched_algo = None
        
        for algo, hash_value in self.computed_hashes.items():
            if hash_value.lower() == known_hash:
                match_found = True
                matched_algo = algo
                break
        
        if match_found:
            self.verify_result_label.config(
                text=f"✓ MATCH! ({matched_algo})",
                foreground="green"
            )
            messagebox.showinfo("Verification Success", f"Hash matches!\n\nAlgorithm: {matched_algo}")
        else:
            self.verify_result_label.config(
                text="✗ NO MATCH",
                foreground="red"
            )
            messagebox.showwarning("Verification Failed", "Hash does not match any computed hash")

# Made with Bob
