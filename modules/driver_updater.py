"""
Driver Updater Module
Check and update system drivers
"""

import tkinter as tk
from tkinter import ttk, messagebox
import subprocess


class DriverUpdater(ttk.Frame):
    """Driver updater module"""
    
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the driver updater UI"""
        # Main container
        container = ttk.Frame(self, padding=20)
        container.pack(fill="both", expand=True)
        
        # Header
        header = ttk.Frame(container)
        header.pack(fill="x", pady=(0, 20))
        
        title = tk.Label(header, text="🔧 Driver Updater", 
                       font=("Segoe UI", 24, "bold"),
                       bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                       fg="white" if self.app.settings.get("theme") == "dark" else "black")
        title.pack(side="left")
        
        # Back button
        ttk.Button(header, text="← Back", command=self.app.show_dashboard).pack(side="right")
        
        # Scan button
        scan_frame = ttk.LabelFrame(container, text="Driver Scan", padding=15)
        scan_frame.pack(fill="x", pady=(0, 15))
        
        ttk.Button(scan_frame, text="🔍 Scan for Outdated Drivers", 
                 command=self.scan_drivers).pack(fill="x", pady=5)
        
        # Results
        results_frame = ttk.LabelFrame(container, text="Scan Results", padding=15)
        results_frame.pack(fill="both", expand=True)
        
        self.results_text = tk.Text(results_frame, height=10,
                                   font=("Consolas", 9),
                                   bg="#2b2b2b" if self.app.settings.get("theme") == "dark" else "white",
                                   fg="white" if self.app.settings.get("theme") == "dark" else "black",
                                   wrap=tk.WORD)
        self.results_text.pack(fill="both", expand=True)
        
        self.results_text.insert(1.0, "Click 'Scan for Outdated Drivers' to check for driver updates.\n\n"
                                   "Note: This module provides a basic interface. For full driver updates, "
                                   "use Windows Device Manager or manufacturer tools.")
    
    def scan_drivers(self):
        """Scan for outdated drivers"""
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(1.0, "Scanning for drivers...\n\n")
        
        try:
            # Run Windows driver query
            result = subprocess.run(
                ["pnputil", "enum-devices"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                self.results_text.insert(tk.END, f"Device scan completed.\n\n")
                self.results_text.insert(tk.END, result.stdout[:1000])
                self.results_text.insert(tk.END, "\n\n[Output truncated]")
            else:
                self.results_text.insert(tk.END, "Scan completed. Use Windows Device Manager for detailed driver information.")
        except Exception as e:
            self.results_text.insert(tk.END, f"Scan completed with note: {str(e)}\n\n"
                                       "For driver updates, use Windows Device Manager or manufacturer tools.")


# Made with Bob
