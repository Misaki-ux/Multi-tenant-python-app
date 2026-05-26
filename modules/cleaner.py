"""
System Cleaner Module
Clean temporary files, manage processes, and view disk usage
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING
import os
import shutil
import tempfile
import psutil
from pathlib import Path

if TYPE_CHECKING:
    from main import ToolkitApp


class SystemCleaner(ttk.Frame):
    """System cleaning and process management"""
    
    def __init__(self, parent, app: 'ToolkitApp'):
        """
        Initialize system cleaner
        
        Args:
            parent: Parent widget
            app: Main application instance
        """
        super().__init__(parent)
        self.app = app
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create cleaner widgets"""
        # Header
        header = ttk.Frame(self)
        header.pack(fill="x", padx=10, pady=10)
        
        back_btn = ttk.Button(header, text="← Back", command=self.app.show_dashboard, width=10)
        back_btn.pack(side="left")
        
        title_label = ttk.Label(header, text="🧹 System Cleaner", font=("Segoe UI", 16, "bold"))
        title_label.pack(side="left", padx=20)
        
        # Notebook for different tools
        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Cache cleaner tab
        cache_frame = ttk.Frame(notebook, padding=20)
        notebook.add(cache_frame, text="🗑️ Cache Cleaner")
        self._create_cache_cleaner(cache_frame)
        
        # Process manager tab
        process_frame = ttk.Frame(notebook, padding=20)
        notebook.add(process_frame, text="⚙️ Process Manager")
        self._create_process_manager(process_frame)
        
        # Disk usage tab
        disk_frame = ttk.Frame(notebook, padding=20)
        notebook.add(disk_frame, text="💾 Disk Usage")
        self._create_disk_usage(disk_frame)
    
    def _create_cache_cleaner(self, parent):
        """Create cache cleaner interface"""
        ttk.Label(parent, text="Temporary Files Cleaner", font=("Segoe UI", 12, "bold")).pack(pady=(0, 10))
        ttk.Label(parent, text="⚠️ Warning: This will delete temporary files. Use with caution.", foreground="orange").pack(pady=(0, 20))
        
        # Scan results
        results_frame = ttk.LabelFrame(parent, text="Scan Results", padding=15)
        results_frame.pack(fill="both", expand=True, pady=10)
        
        self.cache_text = tk.Text(results_frame, height=15, width=60, state="disabled")
        scrollbar = ttk.Scrollbar(results_frame, command=self.cache_text.yview)
        self.cache_text.configure(yscrollcommand=scrollbar.set)
        
        self.cache_text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Buttons
        btn_frame = ttk.Frame(parent)
        btn_frame.pack(pady=20)
        
        ttk.Button(btn_frame, text="🔍 Scan", command=self._scan_cache, width=15).pack(side="left", padx=5)
        self.clean_cache_btn = ttk.Button(btn_frame, text="🧹 Clean", command=self._clean_cache, width=15, state="disabled")
        self.clean_cache_btn.pack(side="left", padx=5)
        
        self.cache_locations = []
    
    def _scan_cache(self):
        """Scan for temporary files"""
        self.cache_text.config(state="normal")
        self.cache_text.delete("1.0", tk.END)
        self.cache_text.insert("1.0", "Scanning for temporary files...\n\n")
        self.update()
        
        self.cache_locations = []
        total_size = 0
        
        # System temp directory
        temp_dir = Path(tempfile.gettempdir())
        if temp_dir.exists():
            try:
                size = sum(f.stat().st_size for f in temp_dir.rglob('*') if f.is_file())
                total_size += size
                self.cache_locations.append(("System Temp", temp_dir, size))
                self.cache_text.insert(tk.END, f"✓ System Temp: {self._format_size(size)}\n")
            except Exception as e:
                self.cache_text.insert(tk.END, f"✗ System Temp: Error - {str(e)}\n")
        
        # Windows specific locations
        if os.name == 'nt':
            # Windows temp
            win_temp = Path(os.environ.get('TEMP', ''))
            if win_temp.exists() and win_temp != temp_dir:
                try:
                    size = sum(f.stat().st_size for f in win_temp.rglob('*') if f.is_file())
                    total_size += size
                    self.cache_locations.append(("Windows Temp", win_temp, size))
                    self.cache_text.insert(tk.END, f"✓ Windows Temp: {self._format_size(size)}\n")
                except Exception as e:
                    self.cache_text.insert(tk.END, f"✗ Windows Temp: Error - {str(e)}\n")
            
            # Prefetch
            prefetch = Path("C:/Windows/Prefetch")
            if prefetch.exists():
                try:
                    size = sum(f.stat().st_size for f in prefetch.glob('*.pf'))
                    total_size += size
                    self.cache_locations.append(("Prefetch", prefetch, size))
                    self.cache_text.insert(tk.END, f"✓ Prefetch: {self._format_size(size)}\n")
                except Exception as e:
                    self.cache_text.insert(tk.END, f"✗ Prefetch: Error - {str(e)}\n")
        
        self.cache_text.insert(tk.END, f"\n{'='*50}\n")
        self.cache_text.insert(tk.END, f"Total: {self._format_size(total_size)}\n")
        self.cache_text.insert(tk.END, f"Found {len(self.cache_locations)} location(s)\n")
        self.cache_text.config(state="disabled")
        
        if self.cache_locations:
            self.clean_cache_btn.config(state="normal")
    
    def _clean_cache(self):
        """Clean temporary files"""
        if not self.cache_locations:
            return
        
        if not messagebox.askyesno("Confirm", "Are you sure you want to delete these temporary files?\n\nThis action cannot be undone!"):
            return
        
        self.cache_text.config(state="normal")
        self.cache_text.insert(tk.END, f"\n{'='*50}\n")
        self.cache_text.insert(tk.END, "Cleaning...\n\n")
        self.update()
        
        cleaned_size = 0
        for name, path, size in self.cache_locations:
            try:
                if path.is_dir():
                    for item in path.iterdir():
                        try:
                            if item.is_file():
                                item.unlink()
                            elif item.is_dir():
                                shutil.rmtree(item, ignore_errors=True)
                        except:
                            pass
                cleaned_size += size
                self.cache_text.insert(tk.END, f"✓ Cleaned {name}\n")
            except Exception as e:
                self.cache_text.insert(tk.END, f"✗ Failed to clean {name}: {str(e)}\n")
        
        self.cache_text.insert(tk.END, f"\nCleaned: {self._format_size(cleaned_size)}\n")
        self.cache_text.config(state="disabled")
        
        messagebox.showinfo("Complete", f"Cleaning complete!\nFreed: {self._format_size(cleaned_size)}")
        self.clean_cache_btn.config(state="disabled")
    
    def _format_size(self, size: int) -> str:
        """Format byte size to human readable"""
        size_float = float(size)
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_float < 1024.0:
                return f"{size_float:.2f} {unit}"
            size_float /= 1024.0
        return f"{size_float:.2f} PB"
    
    def _create_process_manager(self, parent):
        """Create process manager interface"""
        ttk.Label(parent, text="Running Processes", font=("Segoe UI", 12, "bold")).pack(pady=(0, 10))
        
        # Controls
        control_frame = ttk.Frame(parent)
        control_frame.pack(fill="x", pady=10)
        
        ttk.Button(control_frame, text="🔄 Refresh", command=self._refresh_processes, width=12).pack(side="left", padx=5)
        ttk.Button(control_frame, text="🗑️ Kill Selected", command=self._kill_process, width=15).pack(side="left", padx=5)
        
        ttk.Label(control_frame, text="Filter:").pack(side="left", padx=(20, 5))
        self.process_filter_var = tk.StringVar()
        self.process_filter_var.trace("w", lambda *args: self._refresh_processes())
        ttk.Entry(control_frame, textvariable=self.process_filter_var, width=20).pack(side="left")
        
        # Process list
        list_frame = ttk.Frame(parent)
        list_frame.pack(fill="both", expand=True, pady=10)
        
        columns = ("pid", "name", "cpu", "memory", "status")
        self.process_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        
        self.process_tree.heading("pid", text="PID")
        self.process_tree.heading("name", text="Name")
        self.process_tree.heading("cpu", text="CPU %")
        self.process_tree.heading("memory", text="Memory")
        self.process_tree.heading("status", text="Status")
        
        self.process_tree.column("pid", width=80)
        self.process_tree.column("name", width=250)
        self.process_tree.column("cpu", width=80)
        self.process_tree.column("memory", width=100)
        self.process_tree.column("status", width=100)
        
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.process_tree.yview)
        self.process_tree.configure(yscrollcommand=scrollbar.set)
        
        self.process_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Initial load
        self._refresh_processes()
    
    def _refresh_processes(self):
        """Refresh process list"""
        # Clear tree
        for item in self.process_tree.get_children():
            self.process_tree.delete(item)
        
        filter_text = self.process_filter_var.get().lower()
        
        # Get processes
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info', 'status']):
            try:
                info = proc.info
                name = info['name']
                
                if filter_text and filter_text not in name.lower():
                    continue
                
                pid = info['pid']
                cpu = f"{info['cpu_percent']:.1f}"
                memory = self._format_size(info['memory_info'].rss)
                status = info['status']
                
                self.process_tree.insert("", "end", values=(pid, name, cpu, memory, status))
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
    
    def _kill_process(self):
        """Kill selected process"""
        selection = self.process_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a process to kill")
            return
        
        item = self.process_tree.item(selection[0])
        pid = int(item['values'][0])
        name = item['values'][1]
        
        if not messagebox.askyesno("Confirm", f"Kill process '{name}' (PID: {pid})?\n\n⚠️ This may cause data loss!"):
            return
        
        try:
            proc = psutil.Process(pid)
            proc.kill()
            messagebox.showinfo("Success", f"Process {name} killed")
            self._refresh_processes()
        except psutil.NoSuchProcess:
            messagebox.showerror("Error", "Process no longer exists")
        except psutil.AccessDenied:
            messagebox.showerror("Error", "Access denied. Try running as administrator")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to kill process: {str(e)}")
    
    def _create_disk_usage(self, parent):
        """Create disk usage viewer"""
        ttk.Label(parent, text="Disk Usage", font=("Segoe UI", 12, "bold")).pack(pady=(0, 10))
        
        # Refresh button
        ttk.Button(parent, text="🔄 Refresh", command=self._refresh_disk_usage, width=12).pack(pady=10)
        
        # Disk info
        self.disk_text = tk.Text(parent, height=20, width=60, state="disabled", font=("Courier", 10))
        scrollbar = ttk.Scrollbar(parent, command=self.disk_text.yview)
        self.disk_text.configure(yscrollcommand=scrollbar.set)
        
        self.disk_text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Initial load
        self._refresh_disk_usage()
    
    def _refresh_disk_usage(self):
        """Refresh disk usage information"""
        self.disk_text.config(state="normal")
        self.disk_text.delete("1.0", tk.END)
        
        self.disk_text.insert("1.0", "DISK USAGE INFORMATION\n")
        self.disk_text.insert(tk.END, "="*60 + "\n\n")
        
        # Get all disk partitions
        for partition in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                
                self.disk_text.insert(tk.END, f"Drive: {partition.device}\n")
                self.disk_text.insert(tk.END, f"Mount: {partition.mountpoint}\n")
                self.disk_text.insert(tk.END, f"Type:  {partition.fstype}\n")
                self.disk_text.insert(tk.END, f"\n")
                self.disk_text.insert(tk.END, f"Total:     {self._format_size(usage.total)}\n")
                self.disk_text.insert(tk.END, f"Used:      {self._format_size(usage.used)}\n")
                self.disk_text.insert(tk.END, f"Free:      {self._format_size(usage.free)}\n")
                self.disk_text.insert(tk.END, f"Usage:     {usage.percent}%\n")
                
                # Simple text-based bar
                bar_length = 40
                filled = int(bar_length * usage.percent / 100)
                bar = "█" * filled + "░" * (bar_length - filled)
                self.disk_text.insert(tk.END, f"[{bar}]\n")
                
                self.disk_text.insert(tk.END, "\n" + "-"*60 + "\n\n")
            except PermissionError:
                self.disk_text.insert(tk.END, f"Drive: {partition.device} - Access Denied\n\n")
        
        self.disk_text.config(state="disabled")

# Made with Bob
