"""
File Space Analyzer Module
TreeSize-style visualization of folder space usage
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
from pathlib import Path
import threading
from typing import TYPE_CHECKING, Dict

if TYPE_CHECKING:
    from main import ToolkitApp

class FileSpaceAnalyzer(ttk.Frame):
    def __init__(self, parent, app: 'ToolkitApp'):
        super().__init__(parent)
        self.app = app
        self.scanning = False
        self._create_widgets()

    def _create_widgets(self):
        header = ttk.Frame(self)
        header.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(header, text="← Back", command=self.app.show_dashboard, width=10).pack(side="left")
        ttk.Label(header, text="📂 File Space Analyzer", font=("Segoe UI", 16, "bold")).pack(side="left", padx=20)
        
        # Controls
        controls = ttk.Frame(self, padding=10)
        controls.pack(fill="x")
        
        ttk.Button(controls, text="📁 Select Folder to Scan", command=self._start_scan).pack(side="left", padx=5)
        self.progress_label = ttk.Label(controls, text="Ready")
        self.progress_label.pack(side="left", padx=20)
        
        # Treeview
        tree_frame = ttk.Frame(self, padding=10)
        tree_frame.pack(fill="both", expand=True)
        
        columns = ("name", "size", "type", "path")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="tree headings")
        
        self.tree.heading("#0", text="📁")
        self.tree.heading("name", text="Folder/File Name")
        self.tree.heading("size", text="Size")
        self.tree.heading("type", text="Type")
        self.tree.heading("path", text="Full Path")
        
        self.tree.column("#0", width=40)
        self.tree.column("name", width=400)
        self.tree.column("size", width=120, anchor="e")
        self.tree.column("type", width=100)
        self.tree.column("path", width=600)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Single click to expand/collapse folders
        self.tree.bind("<Button-1>", self._on_click)
        # Double click to open file
        self.tree.bind("<Double-1>", self._on_double_click)

    def _format_size(self, size_bytes):
        if size_bytes == 0: return "0 B"
        units = ("B", "KB", "MB", "GB", "TB")
        import math
        i = int(math.floor(math.log(size_bytes, 1024)))
        p = math.pow(1024, i)
        s = round(size_bytes / p, 2)
        return f"{s} {units[i]}"

    def _get_dir_size(self, path):
        total = 0
        try:
            for entry in os.scandir(path):
                if entry.is_file():
                    total += entry.stat().st_size
                elif entry.is_dir():
                    total += self._get_dir_size(entry.path)
        except (PermissionError, OSError):
            pass
        return total

    def _start_scan(self):
        if self.scanning: return
        folder = filedialog.askdirectory()
        if not folder: return
        
        self.scanning = True
        self.progress_label.config(text="Scanning... please wait.")
        self.tree.delete(*self.tree.get_children())
        
        threading.Thread(target=self._scan_thread, args=(folder,), daemon=True).start()

    def _scan_thread(self, root_path):
        try:
            self.root_path = root_path
            entries = []
            for item in os.scandir(root_path):
                if item.is_dir():
                    size = self._get_dir_size(item.path)
                    entries.append((item.name, size, "Folder", item.path))
                else:
                    size = item.stat().st_size
                    entries.append((item.name, size, "File", item.path))
            
            # Sort by size descending
            entries.sort(key=lambda x: x[1], reverse=True)
            
            self.after(0, lambda: self._populate_tree(entries, ""))
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Scan Error", str(e)))
        finally:
            self.scanning = False
            self.after(0, lambda: self.progress_label.config(text="Scan complete."))

    def _populate_tree(self, entries, parent=""):
        for name, size, dtype, path in entries:
            if dtype == "Folder":
                # Create folder node with children placeholder
                folder_id = self.tree.insert(parent, "end", text="📁", 
                                           values=(name, self._format_size(size), dtype, path),
                                           open=False)
                # Add a placeholder child to indicate it can be expanded
                self.tree.insert(folder_id, "end", text="Loading...", values=("", "", "", ""))
                self.tree.item(folder_id, tags=("folder",))
            else:
                # Create file node
                self.tree.insert(parent, "end", text="📄", 
                               values=(name, self._format_size(size), dtype, path),
                               tags=("file",))
        
        # Configure tags for styling
        self.tree.tag_configure("folder", foreground="#0078d4")
        self.tree.tag_configure("file", foreground="black")

    def _on_click(self, event):
        """Handle single click to expand/collapse folders"""
        item_id = self.tree.focus()
        if not item_id: return
        
        values = self.tree.item(item_id, "values")
        dtype = values[2]
        
        if dtype == "Folder":
            # Check if folder is being expanded
            if self.tree.item(item_id, "open"):
                # Folder is being collapsed
                self.tree.item(item_id, open=False)
            else:
                # Folder is being expanded - load children
                self._load_folder_children(item_id, values[3])
    
    def _load_folder_children(self, parent_id, folder_path):
        """Load children of a folder when expanded"""
        # Remove placeholder
        children = self.tree.get_children(parent_id)
        if children:
            self.tree.delete(children[0])
        
        try:
            entries = []
            for item in os.scandir(folder_path):
                if item.is_dir():
                    size = self._get_dir_size(item.path)
                    entries.append((item.name, size, "Folder", item.path))
                else:
                    size = item.stat().st_size
                    entries.append((item.name, size, "File", item.path))
            
            # Sort by size descending
            entries.sort(key=lambda x: x[1], reverse=True)
            
            for name, size, dtype, path in entries:
                if dtype == "Folder":
                    # Create folder node with children placeholder
                    folder_id = self.tree.insert(parent_id, "end", text="📁", 
                                               values=(name, self._format_size(size), dtype, path),
                                               open=False)
                    # Add a placeholder child to indicate it can be expanded
                    self.tree.insert(folder_id, "end", text="Loading...", values=("", "", "", ""))
                    self.tree.item(folder_id, tags=("folder",))
                else:
                    # Create file node
                    self.tree.insert(parent_id, "end", text="📄", 
                                   values=(name, self._format_size(size), dtype, path),
                                   tags=("file",))
            
            # Expand the folder
            self.tree.item(parent_id, open=True)
        except (PermissionError, OSError) as e:
            self.tree.insert(parent_id, "end", text="Access Denied", values=("", "", "", ""))

    def _on_double_click(self, event):
        """Handle double click to open file/folder"""
        item_id = self.tree.focus()
        if not item_id: return
        
        values = self.tree.item(item_id, "values")
        path = values[3]
        dtype = values[2]
        
        if dtype == "Folder":
            # Open folder in file explorer
            os.startfile(path)
        else:
            # Open file with default application
            os.startfile(path)