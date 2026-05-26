"""
Startup Optimizer Module
Manages Windows startup items: registry, startup folders, services
"""

import tkinter as tk
from tkinter import ttk, messagebox
import winreg
import os
from pathlib import Path
from typing import List, Dict, Optional
import subprocess


class StartupItem:
    """Represents a startup item"""
    
    def __init__(self, name: str, path: str, location: str, enabled: bool = True):
        self.name = name
        self.path = path
        self.location = location  # "registry", "startup_folder", "service"
        self.enabled = enabled
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "name": self.name,
            "path": self.path,
            "location": self.location,
            "enabled": self.enabled
        }


class StartupOptimizer(ttk.Frame):
    """Startup optimizer UI"""
    
    # Registry paths for startup items
    REGISTRY_PATHS = [
        (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"),
        (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\RunOnce"),
        (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run"),
        (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\RunOnce"),
    ]
    
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.startup_items: List[StartupItem] = []
        
        self._setup_ui()
        self._scan_startup_items()
    
    def _setup_ui(self):
        """Setup the startup optimizer UI"""
        # Main container
        container = ttk.Frame(self, padding=20)
        container.pack(fill="both", expand=True)
        
        # Header
        header = ttk.Frame(container)
        header.pack(fill="x", pady=(0, 20))
        
        title = tk.Label(header, text="⚡ Startup Optimizer", 
                       font=("Segoe UI", 24, "bold"),
                       bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                       fg="white" if self.app.settings.get("theme") == "dark" else "black")
        title.pack(side="left")
        
        # Back button
        back_btn = ttk.Button(header, text="← Back", command=self.app.show_dashboard)
        back_btn.pack(side="right")
        
        # Scan button
        ttk.Button(header, text="🔄 Rescan", command=self._scan_startup_items).pack(side="right", padx=5)
        
        # Statistics
        stats_frame = ttk.LabelFrame(container, text="Statistics", padding=15)
        stats_frame.pack(fill="x", pady=(0, 15))
        
        self.stats_label = tk.Label(stats_frame, text="Scanning...",
                                   font=("Segoe UI", 9),
                                   bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                                   fg="white" if self.app.settings.get("theme") == "dark" else "black")
        self.stats_label.pack(side="left")
        
        # Startup items list
        list_frame = ttk.LabelFrame(container, text="Startup Items", padding=15)
        list_frame.pack(fill="both", expand=True)
        
        # Treeview for items
        columns = ("name", "location", "path", "status")
        self.items_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        
        self.items_tree.heading("name", text="Name")
        self.items_tree.heading("location", text="Location")
        self.items_tree.heading("path", text="Path")
        self.items_tree.heading("status", text="Status")
        
        self.items_tree.column("name", width=200)
        self.items_tree.column("location", width=120)
        self.items_tree.column("path", width=300)
        self.items_tree.column("status", width=80)
        
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.items_tree.yview)
        self.items_tree.configure(yscrollcommand=scrollbar.set)
        
        self.items_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Actions
        actions_frame = ttk.Frame(list_frame)
        actions_frame.pack(fill="x", pady=(10, 0))
        
        ttk.Button(actions_frame, text="🔓 Disable", 
                 command=self.disable_selected).pack(side="left", padx=5)
        ttk.Button(actions_frame, text="🔒 Enable", 
                 command=self.enable_selected).pack(side="left", padx=5)
        ttk.Button(actions_frame, text="🗑️ Delete", 
                 command=self.delete_selected).pack(side="left", padx=5)
        ttk.Button(actions_frame, text="📂 Open Location", 
                 command=self.open_location).pack(side="left", padx=5)
        
        # Services section
        services_frame = ttk.LabelFrame(container, text="Windows Services", padding=15)
        services_frame.pack(fill="both", expand=True, pady=(15, 0))
        
        ttk.Button(services_frame, text="🔍 List Services", 
                 command=self.list_services).pack(side="left", padx=5)
        
        self.services_label = tk.Label(services_frame, text="Click to list services",
                                      font=("Segoe UI", 9),
                                      bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                                      fg="white" if self.app.settings.get("theme") == "dark" else "black")
        self.services_label.pack(side="left", padx=10)
    
    def _scan_startup_items(self):
        """Scan all startup items"""
        self.startup_items.clear()
        
        # Scan registry
        for hkey, path in self.REGISTRY_PATHS:
            try:
                with winreg.OpenKey(hkey, path) as key:
                    i = 0
                    while True:
                        try:
                            name, value, _ = winreg.EnumValue(key, i)
                            location = "Registry (HKCU)" if hkey == winreg.HKEY_CURRENT_USER else "Registry (HKLM)"
                            self.startup_items.append(StartupItem(name, value, location))
                            i += 1
                        except OSError:
                            break
            except Exception as e:
                print(f"Error reading registry {path}: {e}")
        
        # Scan startup folders
        startup_folders = [
            Path(os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup")),
            Path(os.path.expandvars(r"%PROGRAMDATA%\Microsoft\Windows\Start Menu\Programs\Startup"))
        ]
        
        for folder in startup_folders:
            if folder.exists():
                for item in folder.glob("*"):
                    if item.is_file():
                        self.startup_items.append(
                            StartupItem(item.name, str(item), "Startup Folder")
                        )
        
        # Update UI
        self._update_items_list()
        self._update_stats()
    
    def _update_items_list(self):
        """Update the items list in UI"""
        # Clear current list
        for item in self.items_tree.get_children():
            self.items_tree.delete(item)
        
        # Add items
        for item in self.startup_items:
            status = "Enabled" if item.enabled else "Disabled"
            self.items_tree.insert("", "end", values=(
                item.name,
                item.location,
                item.path[:50] + "..." if len(item.path) > 50 else item.path,
                status
            ))
    
    def _update_stats(self):
        """Update statistics"""
        enabled = sum(1 for item in self.startup_items if item.enabled)
        disabled = len(self.startup_items) - enabled
        
        registry_count = sum(1 for item in self.startup_items if "Registry" in item.location)
        folder_count = sum(1 for item in self.startup_items if "Folder" in item.location)
        
        stats = f"Total: {len(self.startup_items)} | Enabled: {enabled} | Disabled: {disabled} | " \
               f"Registry: {registry_count} | Folders: {folder_count}"
        
        self.stats_label.config(text=stats)
    
    def disable_selected(self):
        """Disable selected startup item"""
        selection = self.items_tree.selection()
        
        if not selection:
            messagebox.showwarning("No Selection", "Please select an item to disable.")
            return
        
        item = selection[0]
        name = self.items_tree.item(item, "values")[0]
        
        # Find the startup item
        for startup_item in self.startup_items:
            if startup_item.name == name:
                # Disable by moving to registry RunOnce or deleting
                try:
                    if "Registry" in startup_item.location:
                        # Try to remove from registry
                        for hkey, path in self.REGISTRY_PATHS:
                            try:
                                with winreg.OpenKey(hkey, path, 0, winreg.KEY_SET_VALUE) as key:
                                    winreg.DeleteValue(key, name)
                                    messagebox.showinfo("Success", f"Disabled {name}")
                                    self._scan_startup_items()
                                    return
                            except Exception:
                                continue
                    elif "Folder" in startup_item.location:
                        # Move to disabled folder
                        disabled_folder = Path(os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\Disabled"))
                        disabled_folder.mkdir(exist_ok=True)
                        
                        src = Path(startup_item.path)
                        dst = disabled_folder / src.name
                        src.rename(dst)
                        
                        messagebox.showinfo("Success", f"Disabled {name}")
                        self._scan_startup_items()
                        return
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to disable {name}: {str(e)}")
                return
        
        messagebox.showerror("Error", "Item not found")
    
    def enable_selected(self):
        """Enable selected startup item"""
        messagebox.showinfo("Info", "To enable an item, move it back to the startup folder or add it to the registry manually.")
    
    def delete_selected(self):
        """Delete selected startup item"""
        selection = self.items_tree.selection()
        
        if not selection:
            messagebox.showwarning("No Selection", "Please select an item to delete.")
            return
        
        item = selection[0]
        name = self.items_tree.item(item, "values")[0]
        
        # Confirm
        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete {name}? This action cannot be undone."
        )
        
        if not confirm:
            return
        
        # Find and delete
        for startup_item in self.startup_items:
            if startup_item.name == name:
                try:
                    if "Registry" in startup_item.location:
                        for hkey, path in self.REGISTRY_PATHS:
                            try:
                                with winreg.OpenKey(hkey, path, 0, winreg.KEY_SET_VALUE) as key:
                                    winreg.DeleteValue(key, name)
                                    messagebox.showinfo("Success", f"Deleted {name}")
                                    self._scan_startup_items()
                                    return
                            except Exception:
                                continue
                    elif "Folder" in startup_item.location:
                        Path(startup_item.path).unlink()
                        messagebox.showinfo("Success", f"Deleted {name}")
                        self._scan_startup_items()
                        return
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to delete {name}: {str(e)}")
                return
        
        messagebox.showerror("Error", "Item not found")
    
    def open_location(self):
        """Open the location of selected item"""
        selection = self.items_tree.selection()
        
        if not selection:
            messagebox.showwarning("No Selection", "Please select an item.")
            return
        
        item = selection[0]
        path = self.items_tree.item(item, "values")[2]
        
        # Find full path
        for startup_item in self.startup_items:
            if startup_item.name == self.items_tree.item(item, "values")[0]:
                try:
                    if "Folder" in startup_item.location:
                        folder = Path(startup_item.path).parent
                        os.startfile(str(folder))
                    else:
                        # For registry items, try to find the file
                        if Path(startup_item.path).exists():
                            os.startfile(str(Path(startup_item.path).parent))
                        else:
                            messagebox.showinfo("Info", f"Path: {startup_item.path}")
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to open location: {str(e)}")
                return
    
    def list_services(self):
        """List Windows services"""
        try:
            result = subprocess.run(
                ["sc", "query", "type=", "service", "state=", "all"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                services = result.stdout
                
                # Show in messagebox
                messagebox.showinfo("Windows Services", 
                                   f"Total services listed. Check command output for details.\n\n"
                                   f"First 500 characters:\n{services[:500]}...")
                
                self.services_label.config(text=f"Services listed (use 'sc' command for details)")
            else:
                messagebox.showerror("Error", "Failed to list services")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to list services: {str(e)}")


# Made with Bob
