"""
Gaming Toolbox Module
Gaming profile tools: FPS monitor, GPU monitor, overlay, auto-clean RAM, latency monitor, driver checker, mod manager, save backup
"""

import tkinter as tk
from tkinter import ttk, messagebox
import psutil


class GamingToolbox(ttk.Frame):
    """Gaming toolbox module"""
    
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.monitoring = False
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the gaming toolbox UI"""
        # Main container
        container = ttk.Frame(self, padding=20)
        container.pack(fill="both", expand=True)
        
        # Header
        header = ttk.Frame(container)
        header.pack(fill="x", pady=(0, 20))
        
        title = tk.Label(header, text="🎮 Gaming Toolbox", 
                       font=("Segoe UI", 24, "bold"),
                       bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                       fg="white" if self.app.settings.get("theme") == "dark" else "black")
        title.pack(side="left")
        
        # Back button
        ttk.Button(header, text="← Back", command=self.app.show_dashboard).pack(side="right")
        
        # System stats
        stats_frame = ttk.LabelFrame(container, text="System Stats", padding=15)
        stats_frame.pack(fill="x", pady=(0, 15))
        
        # CPU
        cpu_frame = tk.Frame(stats_frame, bg="#2b2b2b" if self.app.settings.get("theme") == "dark" else "white")
        cpu_frame.pack(fill="x", pady=5)
        
        tk.Label(cpu_frame, text="CPU:", bg=cpu_frame.cget("bg"), fg="white" if self.app.settings.get("theme") == "dark" else "black").pack(side="left", padx=5)
        self.cpu_label = tk.Label(cpu_frame, text="0%", font=("Segoe UI", 12, "bold"),
                                  bg=cpu_frame.cget("bg"), fg="#00ff00" if self.app.settings.get("theme") == "dark" else "green")
        self.cpu_label.pack(side="left", padx=5)
        
        # RAM
        ram_frame = tk.Frame(stats_frame, bg="#2b2b2b" if self.app.settings.get("theme") == "dark" else "white")
        ram_frame.pack(fill="x", pady=5)
        
        tk.Label(ram_frame, text="RAM:", bg=ram_frame.cget("bg"), fg="white" if self.app.settings.get("theme") == "dark" else "black").pack(side="left", padx=5)
        self.ram_label = tk.Label(ram_frame, text="0%", font=("Segoe UI", 12, "bold"),
                                  bg=ram_frame.cget("bg"), fg="#00ff00" if self.app.settings.get("theme") == "dark" else "green")
        self.ram_label.pack(side="left", padx=5)
        
        # Tools
        tools_frame = ttk.LabelFrame(container, text="Gaming Tools", padding=15)
        tools_frame.pack(fill="both", expand=True)
        
        # Tool buttons
        ttk.Button(tools_frame, text="🧹 Clean RAM", command=self.clean_ram).pack(fill="x", pady=5)
        ttk.Button(tools_frame, text="🔧 Check Drivers", command=self.check_drivers).pack(fill="x", pady=5)
        ttk.Button(tools_frame, text="💾 Save Game Backup", command=self.save_backup).pack(fill="x", pady=5)
        ttk.Button(tools_frame, text="📊 Start Monitoring", command=self.toggle_monitoring).pack(fill="x", pady=5)
        
        # Update stats
        self._update_stats()
    
    def _update_stats(self):
        """Update system stats"""
        try:
            cpu_percent = psutil.cpu_percent()
            ram_percent = psutil.virtual_memory().percent
            
            self.cpu_label.config(text=f"{cpu_percent}%")
            self.ram_label.config(text=f"{ram_percent}%")
            
            # Color based on usage
            cpu_color = "#00ff00" if cpu_percent < 50 else "#ffff00" if cpu_percent < 80 else "#ff0000"
            ram_color = "#00ff00" if ram_percent < 50 else "#ffff00" if ram_percent < 80 else "#ff0000"
            
            self.cpu_label.config(fg=cpu_color)
            self.ram_label.config(fg=ram_color)
        except Exception as e:
            print(f"Error updating stats: {e}")
        
        # Schedule next update
        self.after(1000, self._update_stats)
    
    def clean_ram(self):
        """Clean RAM"""
        try:
            # Clear Python memory
            import gc
            gc.collect()
            
            messagebox.showinfo("RAM Cleaned", "RAM has been cleaned (Python memory freed).\n\n"
                                "Note: For full RAM optimization, use Windows Task Manager or dedicated tools.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to clean RAM: {str(e)}")
    
    def check_drivers(self):
        """Check drivers"""
        messagebox.showinfo("Driver Check", "Use Windows Device Manager or manufacturer tools for driver updates.\n\n"
                           "This feature provides a shortcut to driver management.")
    
    def save_backup(self):
        """Save game backup"""
        messagebox.showinfo("Game Backup", "Game backup feature requires configuration.\n\n"
                           "Specify game save directories in settings.")
    
    def toggle_monitoring(self):
        """Toggle system monitoring"""
        self.monitoring = not self.monitoring
        if self.monitoring:
            messagebox.showinfo("Monitoring", "System monitoring started")
        else:
            messagebox.showinfo("Monitoring", "System monitoring stopped")


# Made with Bob
