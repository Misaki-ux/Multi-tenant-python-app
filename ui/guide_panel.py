"""
Guide Panel Component
Reusable guide/help panel that can be added to any module
"""

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING, List, Dict

if TYPE_CHECKING:
    from main import ToolkitApp

from core.translations import translation_manager


class GuidePanel(ttk.Frame):
    """Collapsible guide panel with step-by-step instructions"""
    
    def __init__(self, parent, app: 'ToolkitApp', guide_data: Dict):
        super().__init__(parent)
        self.app = app
        self.guide_data = guide_data
        self.is_expanded = False
        
        # Determine theme colors
        self.is_dark = self.app.settings.get("theme", "dark") == "dark"
        self.bg_color = "#1a1a1a" if self.is_dark else "#fafafa"
        self.header_bg = "#212121" if self.is_dark else "#f0f0f0"
        self.card_bg = "#2b2b2b" if self.is_dark else "#ffffff"
        self.text_color = "#ffffff" if self.is_dark else "#000000"
        self.accent_color = self.app.settings.get_accent_color()
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the guide panel UI"""
        # Main container
        container = tk.Frame(self, bg=self.bg_color)
        container.pack(fill="x", padx=10, pady=5)
        
        # Header with toggle button
        header = tk.Frame(container, bg=self.header_bg)
        header.pack(fill="x")
        
        # Toggle button
        self.toggle_btn = tk.Button(header, text="📖 Guide", 
                                  font=("Segoe UI", 10, "bold"),
                                  bg=self.accent_color, fg="white",
                                  bd=0, padx=10, pady=5,
                                  command=self.toggle_expand)
        self.toggle_btn.pack(side="left", padx=5, pady=5)
        
        # Content frame (hidden by default)
        self.content_frame = tk.Frame(container, bg=self.card_bg)
        
        # Guide title
        title = tk.Label(self.content_frame, text=self.guide_data.get("title", "Guide"),
                        font=("Segoe UI", 12, "bold"),
                        bg=self.card_bg, fg=self.text_color)
        title.pack(pady=(10, 5), padx=10, anchor="w")
        
        # Guide description
        desc = tk.Label(self.content_frame, text=self.guide_data.get("description", ""),
                       font=("Segoe UI", 9),
                       bg=self.card_bg, fg="#888888" if self.is_dark else "#666666",
                       wraplength=400, justify="left")
        desc.pack(pady=(0, 10), padx=10, anchor="w")
        
        # Steps
        steps = self.guide_data.get("steps", [])
        if steps:
            for i, step in enumerate(steps, 1):
                step_frame = tk.Frame(self.content_frame, bg=self.card_bg)
                step_frame.pack(fill="x", padx=10, pady=2)
                
                # Step number
                step_num = tk.Label(step_frame, text=f"{i}.",
                                  font=("Segoe UI", 10, "bold"),
                                  bg=self.card_bg, fg=self.accent_color)
                step_num.pack(side="left", padx=(0, 5))
                
                # Step text
                step_text = tk.Label(step_frame, text=step,
                                   font=("Segoe UI", 9),
                                   bg=self.card_bg, fg=self.text_color,
                                   wraplength=400, justify="left")
                step_text.pack(side="left")
        
        # Tips section
        tips = self.guide_data.get("tips", [])
        if tips:
            tips_frame = tk.LabelFrame(self.content_frame, text="Tips",
                                      bg=self.card_bg, fg=self.text_color,
                                      font=("Segoe UI", 10, "bold"))
            tips_frame.pack(fill="x", padx=10, pady=(10, 5))
            
            for tip in tips:
                tip_label = tk.Label(tips_frame, text=f"• {tip}",
                                   font=("Segoe UI", 8),
                                   bg=self.card_bg, fg="#888888" if self.is_dark else "#666666",
                                   wraplength=400, justify="left")
                tip_label.pack(anchor="w", padx=5, pady=2)
    
    def toggle_expand(self):
        """Toggle the guide panel expanded/collapsed"""
        self.is_expanded = not self.is_expanded
        
        if self.is_expanded:
            self.content_frame.pack(fill="x", pady=5)
            self.toggle_btn.config(text="📖 Guide ▲")
        else:
            self.content_frame.pack_forget()
            self.toggle_btn.config(text="📖 Guide ▼")


# Guide data for different modules
GUIDE_DATA = {
    "image_resizer": {
        "title": "Image Resizer Guide",
        "description": "Resize and scale images with precision",
        "steps": [
            "Click 'Add Images' to select images to resize",
            "Choose your desired dimensions or percentage",
            "Select output format (PNG, JPG, WEBP)",
            "Click 'Resize' to process images",
            "Choose output location and save"
        ],
        "tips": [
            "Use percentage scaling for proportional resizing",
            "WEBP format provides best compression",
            "Batch processing supported"
        ]
    },
    "file_compressor": {
        "title": "File Compressor Guide",
        "description": "Compress files into various archive formats",
        "steps": [
            "Click 'Add Files' to select files to compress",
            "Choose compression format (ZIP, 7Z, TAR)",
            "Set compression level (Higher = smaller but slower)",
            "Set password if needed",
            "Click 'Compress' to create archive"
        ],
        "tips": [
            "7Z provides best compression ratio",
            "ZIP is most compatible",
            "Use solid compression for similar files"
        ]
    },
    "social_downloader": {
        "title": "Social Downloader Guide",
        "description": "Download videos from social media platforms",
        "steps": [
            "Copy video URL from social media platform",
            "Paste URL into the input field",
            "Select quality/format preference",
            "Click 'Download' to start",
            "Wait for download to complete"
        ],
        "tips": [
            "Supports YouTube, TikTok, LinkedIn",
            "Higher quality = larger file size",
            "Check copyright before downloading"
        ]
    },
    "file_shredder": {
        "title": "File Shredder Guide",
        "description": "Securely delete files with multi-pass overwrite",
        "steps": [
            "Select shred method (Quick, DoD, Custom, Gutmann)",
            "Add files or folders to shred",
            "Review files in the list",
            "Click 'SHRED FILES' to permanently delete",
            "Confirm the action"
        ],
        "tips": [
            "DoD 5220.22-M is US military standard",
            "Gutmann is maximum security but very slow",
            "Shredded files cannot be recovered"
        ]
    },
    "universal_search": {
        "title": "Universal Search Guide",
        "description": "Search across all your data instantly",
        "steps": [
            "Enter search query in the search box",
            "Select data sources to search (notes, files, etc.)",
            "Click 'Search' or press Enter",
            "Browse results in the list",
            "Click on result to view details"
        ],
        "tips": [
            "Use specific terms for better results",
            "Search is case-insensitive",
            "Filters can narrow down results"
        ]
    },
    "password_manager": {
        "title": "Password Manager Guide",
        "description": "Securely store and manage your passwords",
        "steps": [
            "Enter master password to unlock vault",
            "Add new credentials with title, username, password",
            "Use generator for strong passwords",
            "Copy credentials with one click",
            "Auto-lock after inactivity"
        ],
        "tips": [
            "Use unique passwords for each account",
            "Enable two-factor authentication when possible",
            "Regularly update important passwords"
        ]
    }
}


# Made with Bob
