"""
Automation Builder Module
Visual flow system: Trigger → Action → Condition → Notification
"""

import tkinter as tk
from tkinter import ttk, messagebox
import json


class AutomationBuilder(ttk.Frame):
    """Automation builder module with visual flow system"""
    
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.automations = []
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the automation builder UI"""
        # Main container
        container = ttk.Frame(self, padding=20)
        container.pack(fill="both", expand=True)
        
        # Header
        header = ttk.Frame(container)
        header.pack(fill="x", pady=(0, 20))
        
        title = tk.Label(header, text="⚡ Automation Builder", 
                       font=("Segoe UI", 24, "bold"),
                       bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                       fg="white" if self.app.settings.get("theme") == "dark" else "black")
        title.pack(side="left")
        
        # Back button
        ttk.Button(header, text="← Back", command=self.app.show_dashboard).pack(side="right")
        
        # Automation list
        list_frame = ttk.LabelFrame(container, text="Saved Automations", padding=15)
        list_frame.pack(fill="x", pady=(0, 15))
        
        ttk.Button(list_frame, text="➕ New Automation", command=self.new_automation).pack(fill="x", pady=5)
        
        # Automation canvas
        canvas_frame = ttk.LabelFrame(container, text="Automation Flow", padding=15)
        canvas_frame.pack(fill="both", expand=True)
        
        self.canvas = tk.Canvas(canvas_frame, 
                               bg="#2b2b2b" if self.app.settings.get("theme") == "dark" else "white",
                               height=400)
        self.canvas.pack(fill="both", expand=True)
        
        # Flow elements
        self._draw_flow_example()
        
        # Controls
        controls_frame = ttk.Frame(container)
        controls_frame.pack(fill="x", pady=10)
        
        ttk.Button(controls_frame, text="💾 Save Automation", command=self.save_automation).pack(side="left", padx=5)
        ttk.Button(controls_frame, text="▶️ Test Automation", command=self.test_automation).pack(side="left", padx=5)
        ttk.Button(controls_frame, text="🗑️ Delete", command=self.delete_automation).pack(side="left", padx=5)
    
    def _draw_flow_example(self):
        """Draw example automation flow"""
        self.canvas.delete("all")
        
        # Draw nodes
        nodes = [
            {"x": 50, "y": 200, "text": "Trigger", "color": "#2196F3"},
            {"x": 200, "y": 200, "text": "Action", "color": "#4CAF50"},
            {"x": 350, "y": 200, "text": "Condition", "color": "#FF9800"},
            {"x": 500, "y": 200, "text": "Notification", "color": "#9C27B0"}
        ]
        
        for node in nodes:
            self.canvas.create_rectangle(node["x"], node["y"], node["x"] + 100, node["y"] + 50,
                                      fill=node["color"], outline="white")
            self.canvas.create_text(node["x"] + 50, node["y"] + 25, text=node["text"],
                                  fill="white", font=("Segoe UI", 10, "bold"))
        
        # Draw arrows
        for i in range(len(nodes) - 1):
            self.canvas.create_line(nodes[i]["x"] + 100, nodes[i]["y"] + 25,
                                  nodes[i+1]["x"], nodes[i+1]["y"] + 25,
                                  arrow=tk.LAST, fill="white", width=2)
        
        # Example text
        self.canvas.create_text(300, 50, text="Example: USB plugged → Backup files",
                              fill="white" if self.app.settings.get("theme") == "dark" else "black",
                              font=("Segoe UI", 12))
    
    def new_automation(self):
        """Create new automation"""
        messagebox.showinfo("New Automation", "Automation builder coming soon!\n\n"
                           "This will allow you to create visual automations with:\n"
                           "• Triggers (USB plugged, file change, time, etc.)\n"
                           "• Actions (backup, delete, run script, etc.)\n"
                           "• Conditions (file type, size, etc.)\n"
                           "• Notifications (alert, email, etc.)")
    
    def save_automation(self):
        """Save current automation"""
        messagebox.showinfo("Save Automation", "Save functionality coming soon!")
    
    def test_automation(self):
        """Test current automation"""
        messagebox.showinfo("Test Automation", "Test functionality coming soon!")
    
    def delete_automation(self):
        """Delete selected automation"""
        messagebox.showinfo("Delete Automation", "Delete functionality coming soon!")


# Made with Bob
