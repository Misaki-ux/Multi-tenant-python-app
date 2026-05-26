"""
Plugin Marketplace Module
Where apps become platforms - modules, themes, automation packs, OCR models, AI prompts
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path
import json
import shutil
import importlib.util
import sys
import os
from typing import Dict, List, Optional


class PluginManager:
    """Manages plugin installation, loading, and metadata"""
    
    def __init__(self, app):
        self.app = app
        self.plugins_dir = Path(__file__).parent.parent / "plugins"
        self.installed_plugins_file = Path(__file__).parent.parent / "data" / "installed_plugins.json"
        self.installed_plugins = self._load_installed_plugins()
        
        # Ensure plugins directory exists
        self.plugins_dir.mkdir(exist_ok=True)
    
    def _load_installed_plugins(self) -> Dict:
        """Load installed plugins metadata"""
        if self.installed_plugins_file.exists():
            with open(self.installed_plugins_file, 'r') as f:
                return json.load(f)
        return {}
    
    def _save_installed_plugins(self):
        """Save installed plugins metadata"""
        self.installed_plugins_file.parent.mkdir(exist_ok=True)
        with open(self.installed_plugins_file, 'w') as f:
            json.dump(self.installed_plugins, f, indent=2)
    
    def get_available_plugins(self, category: str = "all") -> List[Dict]:
        """Get available plugins from marketplace"""
        # This would normally fetch from a remote server
        # For now, return built-in available plugins
        plugins = [
            {
                "id": "weather_widget",
                "name": "Weather Widget",
                "icon": "🌤️",
                "description": "Real-time weather widget for desktop",
                "category": "Module",
                "version": "1.0.0",
                "author": "SleekAI",
                "installed": self.is_installed("weather_widget")
            },
            {
                "id": "vpn_manager",
                "name": "VPN Manager",
                "icon": "🔒",
                "description": "Manage VPN connections easily",
                "category": "Module",
                "version": "1.0.0",
                "author": "SleekAI",
                "installed": self.is_installed("vpn_manager")
            },
            {
                "id": "git_tools",
                "name": "Git Tools",
                "icon": "📂",
                "description": "Git integration and tools",
                "category": "Module",
                "version": "1.0.0",
                "author": "SleekAI",
                "installed": self.is_installed("git_tools")
            },
            {
                "id": "dark_theme_pro",
                "name": "Dark Theme Pro",
                "icon": "🌙",
                "description": "Enhanced dark theme",
                "category": "Theme",
                "version": "1.0.0",
                "author": "SleekAI",
                "installed": self.is_installed("dark_theme_pro")
            },
            {
                "id": "productivity_pack",
                "name": "Productivity Pack",
                "icon": "⚡",
                "description": "Automation for productivity",
                "category": "Automation",
                "version": "1.0.0",
                "author": "SleekAI",
                "installed": self.is_installed("productivity_pack")
            },
            {
                "id": "ocr_plus",
                "name": "OCR Plus",
                "icon": "👁️",
                "description": "Advanced OCR models",
                "category": "OCR",
                "version": "1.0.0",
                "author": "SleekAI",
                "installed": self.is_installed("ocr_plus")
            }
        ]
        
        if category != "all":
            return [p for p in plugins if p["category"] == category]
        return plugins
    
    def is_installed(self, plugin_id: str) -> bool:
        """Check if a plugin is installed"""
        return plugin_id in self.installed_plugins
    
    def install_plugin(self, plugin_id: str) -> bool:
        """Install a plugin"""
        if self.is_installed(plugin_id):
            return False
        
        # Simulate plugin installation
        # In a real implementation, this would download from a server
        self.installed_plugins[plugin_id] = {
            "version": "1.0.0",
            "installed_at": str(Path(__file__).stat().st_mtime)
        }
        self._save_installed_plugins()
        return True
    
    def uninstall_plugin(self, plugin_id: str) -> bool:
        """Uninstall a plugin"""
        if not self.is_installed(plugin_id):
            return False
        
        del self.installed_plugins[plugin_id]
        self._save_installed_plugins()
        return True
    
    def load_plugin(self, plugin_id: str):
        """Load a plugin dynamically"""
        plugin_path = self.plugins_dir / plugin_id
        if not plugin_path.exists():
            return None
        
        try:
            # Load plugin module
            spec = importlib.util.spec_from_file_location(
                plugin_id,
                plugin_path / "__init__.py"
            )
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                sys.modules[plugin_id] = module
                spec.loader.exec_module(module)
                return module
        except Exception as e:
            print(f"Error loading plugin {plugin_id}: {e}")
        return None


class PluginMarketplace(ttk.Frame):
    """Plugin marketplace module"""
    
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.plugin_manager = PluginManager(app)
        self.current_category = "all"
        self._setup_ui()
        self._refresh_plugin_list()
    
    def _setup_ui(self):
        """Setup the plugin marketplace UI"""
        # Main container
        container = ttk.Frame(self, padding=20)
        container.pack(fill="both", expand=True)
        
        # Header
        header = ttk.Frame(container)
        header.pack(fill="x", pady=(0, 20))
        
        title = tk.Label(header, text="🏪 Plugin Marketplace", 
                       font=("Segoe UI", 24, "bold"),
                       bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                       fg="white" if self.app.settings.get("theme") == "dark" else "black")
        title.pack(side="left")
        
        # Back button
        ttk.Button(header, text="← Back", command=self.app.show_dashboard).pack(side="right")
        
        # Categories
        categories_frame = ttk.LabelFrame(container, text="Categories", padding=15)
        categories_frame.pack(fill="x", pady=(0, 15))
        
        ttk.Button(categories_frame, text="📦 All", command=lambda: self.show_category("all")).pack(side="left", padx=5)
        ttk.Button(categories_frame, text="📦 Modules", command=lambda: self.show_category("Module")).pack(side="left", padx=5)
        ttk.Button(categories_frame, text="🎨 Themes", command=lambda: self.show_category("Theme")).pack(side="left", padx=5)
        ttk.Button(categories_frame, text="⚡ Automation Packs", command=lambda: self.show_category("Automation")).pack(side="left", padx=5)
        ttk.Button(categories_frame, text="👁️ OCR Models", command=lambda: self.show_category("OCR")).pack(side="left", padx=5)
        ttk.Button(categories_frame, text="🤖 AI Prompts", command=lambda: self.show_category("AI")).pack(side="left", padx=5)
        
        # Plugin list
        self.plugins_frame = ttk.LabelFrame(container, text="Available Plugins", padding=15)
        self.plugins_frame.pack(fill="both", expand=True)
        
        # Scrollable frame for plugins
        self.canvas = tk.Canvas(self.plugins_frame)
        self.scrollbar = ttk.Scrollbar(self.plugins_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
    
    def _refresh_plugin_list(self):
        """Refresh the plugin list based on current category"""
        # Clear existing plugins
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        # Get plugins for current category
        plugins = self.plugin_manager.get_available_plugins(self.current_category)
        
        # Create plugin cards
        for i, plugin in enumerate(plugins):
            self._create_plugin_card(plugin, i)
    
    def _create_plugin_card(self, plugin, row):
        """Create a plugin card"""
        card = tk.Frame(self.scrollable_frame, 
                       bg="#2b2b2b" if self.app.settings.get("theme") == "dark" else "white",
                       highlightthickness=1,
                       highlightbackground="#3d3d3d" if self.app.settings.get("theme") == "dark" else "#dcdcdc")
        card.pack(fill="x", pady=5, padx=5)
        
        # Icon and info
        info_frame = tk.Frame(card, bg=card.cget("bg"))
        info_frame.pack(side="left", padx=10, pady=10)
        
        tk.Label(info_frame, text=plugin["icon"], font=("Segoe UI", 24), bg=card.cget("bg")).pack(side="left", padx=5)
        
        text_frame = tk.Frame(info_frame, bg=card.cget("bg"))
        text_frame.pack(side="left", padx=10)
        
        tk.Label(text_frame, text=plugin["name"], font=("Segoe UI", 11, "bold"),
                bg=card.cget("bg"), fg="white" if self.app.settings.get("theme") == "dark" else "black").pack(anchor="w")
        tk.Label(text_frame, text=plugin["description"], font=("Segoe UI", 9),
                bg=card.cget("bg"), fg="#888888" if self.app.settings.get("theme") == "dark" else "#666666").pack(anchor="w")
        tk.Label(text_frame, text=f"Category: {plugin['category']} | Version: {plugin['version']} | Author: {plugin['author']}", font=("Segoe UI", 8),
                bg=card.cget("bg"), fg=self.app.settings.get_accent_color()).pack(anchor="w")
        
        # Install/Uninstall button
        if plugin["installed"]:
            ttk.Button(card, text="Uninstall", command=lambda: self.uninstall_plugin(plugin["id"])).pack(side="right", padx=10, pady=10)
        else:
            ttk.Button(card, text="Install", command=lambda: self.install_plugin(plugin["id"])).pack(side="right", padx=10, pady=10)
    
    def show_category(self, category):
        """Show plugins for a specific category"""
        self.current_category = category
        self._refresh_plugin_list()
    
    def install_plugin(self, plugin_id):
        """Install a plugin"""
        if self.plugin_manager.install_plugin(plugin_id):
            messagebox.showinfo("Success", f"Plugin {plugin_id} installed successfully!")
            self._refresh_plugin_list()
        else:
            messagebox.showwarning("Warning", f"Plugin {plugin_id} is already installed!")
    
    def uninstall_plugin(self, plugin_id):
        """Uninstall a plugin"""
        if messagebox.askyesno("Confirm", f"Are you sure you want to uninstall {plugin_id}?"):
            if self.plugin_manager.uninstall_plugin(plugin_id):
                messagebox.showinfo("Success", f"Plugin {plugin_id} uninstalled successfully!")
                self._refresh_plugin_list()
            else:
                messagebox.showwarning("Warning", f"Plugin {plugin_id} is not installed!")


# Made with Bob
