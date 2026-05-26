"""
Scenes Module
One-click environment changes: Work Mode, Gaming Mode, Travel Mode, Presentation Mode
Each changes: apps, audio, wallpapers, startup services, network config
"""

import tkinter as tk
from tkinter import ttk, messagebox
import json
from pathlib import Path


class Scenes(ttk.Frame):
    """Scenes module for one-click environment changes"""
    
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.scenes = []
        self._setup_ui()
        self._load_scenes()
    
    def _setup_ui(self):
        """Setup the scenes UI"""
        # Main container
        container = ttk.Frame(self, padding=20)
        container.pack(fill="both", expand=True)
        
        # Header
        header = ttk.Frame(container)
        header.pack(fill="x", pady=(0, 20))
        
        title = tk.Label(header, text="🎬 Scenes", 
                       font=("Segoe UI", 24, "bold"),
                       bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                       fg="white" if self.app.settings.get("theme") == "dark" else "black")
        title.pack(side="left")
        
        # Back button
        ttk.Button(header, text="← Back", command=self.app.show_dashboard).pack(side="right")
        
        # Scene cards
        scenes_frame = ttk.LabelFrame(container, text="Available Scenes", padding=15)
        scenes_frame.pack(fill="both", expand=True)
        
        # Create scene cards
        self._create_scene_card(scenes_frame, "Work Mode", "💼", 
                              "Optimized for productivity", 
                              ["Focus apps", "Quiet audio", "Minimal distractions"])
        self._create_scene_card(scenes_frame, "Gaming Mode", "🎮", 
                              "Maximum gaming performance", 
                              ["Gaming apps", "High performance", "RGB lighting"])
        self._create_scene_card(scenes_frame, "Travel Mode", "✈️", 
                              "Battery optimized for travel", 
                              ["Power saving", "VPN enabled", "Offline apps"])
        self._create_scene_card(scenes_frame, "Presentation Mode", "📊", 
                              "Clean presentation environment", 
                              ["Presentation tools", "Do not disturb", "Clean desktop"])
        
        # Custom scene button
        ttk.Button(scenes_frame, text="➕ Create Custom Scene", 
                 command=self.create_custom_scene).pack(fill="x", pady=10)
    
    def _create_scene_card(self, parent, name, icon, description, features):
        """Create a scene card"""
        card = tk.Frame(parent, 
                       bg="#2b2b2b" if self.app.settings.get("theme") == "dark" else "white",
                       highlightthickness=1,
                       highlightbackground="#3d3d3d" if self.app.settings.get("theme") == "dark" else "#dcdcdc")
        card.pack(fill="x", pady=5, padx=5)
        
        # Icon and info
        info_frame = tk.Frame(card, bg=card.cget("bg"))
        info_frame.pack(side="left", padx=10, pady=10)
        
        tk.Label(info_frame, text=icon, font=("Segoe UI", 32), bg=card.cget("bg")).pack(side="left", padx=5)
        
        text_frame = tk.Frame(info_frame, bg=card.cget("bg"))
        text_frame.pack(side="left", padx=10)
        
        tk.Label(text_frame, text=name, font=("Segoe UI", 12, "bold"),
                bg=card.cget("bg"), fg="white" if self.app.settings.get("theme") == "dark" else "black").pack(anchor="w")
        tk.Label(text_frame, text=description, font=("Segoe UI", 9),
                bg=card.cget("bg"), fg="#888888" if self.app.settings.get("theme") == "dark" else "#666666").pack(anchor="w")
        
        # Features
        features_frame = tk.Frame(text_frame, bg=card.cget("bg"))
        features_frame.pack(anchor="w", pady=(5, 0))
        
        for feature in features:
            tk.Label(features_frame, text=f"• {feature}", font=("Segoe UI", 8),
                    bg=card.cget("bg"), fg=self.app.settings.get_accent_color()).pack(anchor="w")
        
        # Activate button
        ttk.Button(card, text="▶️ Activate", command=lambda n=name: self.activate_scene(n)).pack(side="right", padx=10, pady=10)
    
    def activate_scene(self, scene_name):
        """Activate a scene"""
        messagebox.showinfo("Scene Activated", f"Activating {scene_name}...\n\n"
                           f"This will configure:\n"
                           f"• Applications\n"
                           f"• Audio settings\n"
                           f"• Wallpaper\n"
                           f"• Startup services\n"
                           f"• Network configuration\n\n"
                           f"Scene activation coming soon!")
    
    def create_custom_scene(self):
        """Create a custom scene"""
        dialog = tk.Toplevel(self.app.root)
        dialog.title("Create Custom Scene")
        dialog.geometry("500x400")
        
        # Center the window
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f"{width}x{height}+{x}+{y}")
        
        bg = "#2b2b2b" if self.app.settings.get("theme") == "dark" else "white"
        fg = "white" if self.app.settings.get("theme") == "dark" else "black"
        
        tk.Label(dialog, text="Scene Name:", bg=bg, fg=fg).pack(pady=5)
        name_entry = ttk.Entry(dialog)
        name_entry.pack(fill="x", padx=10)
        
        tk.Label(dialog, text="Icon (emoji):", bg=bg, fg=fg).pack(pady=5)
        icon_entry = ttk.Entry(dialog)
        icon_entry.pack(fill="x", padx=10)
        
        tk.Label(dialog, text="Description:", bg=bg, fg=fg).pack(pady=5)
        desc_entry = ttk.Entry(dialog)
        desc_entry.pack(fill="x", padx=10)
        
        tk.Label(dialog, text="Features (one per line):", bg=bg, fg=fg).pack(pady=5)
        features_text = tk.Text(dialog, height=5, font=("Consolas", 9), bg=bg, fg=fg)
        features_text.pack(fill="both", expand=True, padx=10)
        
        def save():
            name = name_entry.get()
            icon = icon_entry.get()
            description = desc_entry.get()
            features = features_text.get(1.0, tk.END).strip().split("\n")
            
            if name and icon and description:
                scene = {
                    "name": name,
                    "icon": icon,
                    "description": description,
                    "features": features
                }
                self.scenes.append(scene)
                dialog.destroy()
                messagebox.showinfo("Success", f"Scene '{name}' created!")
            else:
                messagebox.showerror("Error", "Please fill name, icon, and description")
        
        ttk.Button(dialog, text="Save Scene", command=save).pack(pady=10)
    
    def _load_scenes(self):
        """Load custom scenes from file"""
        try:
            scenes_file = Path("data") / "scenes.json"
            if scenes_file.exists():
                with open(scenes_file, "r") as f:
                    self.scenes = json.load(f)
        except Exception as e:
            print(f"Error loading scenes: {e}")


# Made with Bob
