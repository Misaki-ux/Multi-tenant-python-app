"""
Dashboard Style Configuration
Centralized styling for the dashboard UI components
"""

import tkinter as tk
from tkinter import ttk


class DashboardStyle:
    """Dashboard style manager"""
    
    def __init__(self, app):
        self.app = app
        self.is_dark = app.settings.get("theme", "dark") == "dark"
        self._setup_colors()
        self._setup_styles()
    
    def _setup_colors(self):
        """Setup theme colors"""
        self.bg_color = "#1a1a1a" if self.is_dark else "#fafafa"
        self.header_bg = "#212121" if self.is_dark else "#f0f0f0"
        self.card_bg = "#2b2b2b" if self.is_dark else "#ffffff"
        self.card_hover = "#353535" if self.is_dark else "#f5f5f5"
        self.text_color = "#ffffff" if self.is_dark else "#000000"
        self.subtext_color = "#888888" if self.is_dark else "#666666"
        self.border_color = "#3d3d3d" if self.is_dark else "#dcdcdc"
        self.accent_color = self.app.settings.get_accent_color()
    
    def _setup_styles(self):
        """Configure ttk styles for dashboard"""
        style = ttk.Style()
        style.configure("Dashboard.TFrame", background=self.bg_color)
        style.configure("Header.TFrame", background=self.header_bg)
        style.configure("Card.TFrame", background=self.card_bg)
        style.configure("Card.TLabel", background=self.card_bg, foreground=self.text_color)
    
    def get_card_style(self):
        """Get card styling configuration"""
        return {
            "bg": self.card_bg,
            "highlightthickness": 1,
            "highlightbackground": self.border_color
        }
    
    def get_icon_style(self):
        """Get icon label styling configuration"""
        return {
            "font": ("Segoe UI", 36),
            "bg": self.card_bg,
            "fg": self.accent_color,
            "anchor": "center"
        }
    
    def get_title_style(self):
        """Get title label styling configuration"""
        return {
            "font": ("Segoe UI", 9, "bold"),
            "bg": self.card_bg,
            "fg": self.text_color,
            "anchor": "center"
        }
    
    def get_desc_style(self):
        """Get description label styling configuration"""
        return {
            "font": ("Segoe UI", 7),
            "bg": self.card_bg,
            "fg": self.subtext_color,
            "anchor": "center",
            "wraplength": 160
        }
