"""
Borderless Popup Utility
Provides a base class for creating modern, borderless popup windows with custom title bars
"""

import tkinter as tk
from tkinter import ttk


class BorderlessPopup(tk.Toplevel):
    """Base class for borderless popup windows with custom title bar"""
    
    def __init__(self, parent, title="", width=400, height=300, resizable=True):
        super().__init__(parent)
        self.parent = parent
        self.title_text = title
        self.resizable_flag = resizable
        
        # Configure window
        self._configure_window(width, height)
        
        # Create custom title bar
        self._create_titlebar()
        
        # Make window draggable
        self._make_draggable()
        
        # Center window
        self._center_window()
    
    def _configure_window(self, width, height):
        """Configure window properties"""
        self.resizable(self.resizable_flag, self.resizable_flag)
        self.geometry(f"{width}x{height}")
        
        # Remove standard title bar for modern look
        self.overrideredirect(True)
    
    def _create_titlebar(self):
        """Create a custom draggable titlebar"""
        self.title_bar = tk.Frame(self, bg="#212121", height=35)
        self.title_bar.pack(fill="x", side="top")
        self.title_bar.pack_propagate(False)
        
        title_label = tk.Label(self.title_bar, text=self.title_text, 
                              font=("Segoe UI", 9, "bold"), bg="#212121", fg="#ffffff")
        title_label.pack(side="left", padx=15)
        
        # Window controls
        close_btn = tk.Button(self.title_bar, text="✕", font=("Segoe UI", 10), 
                             bg="#212121", fg="white", bd=0, width=4, 
                             command=self.destroy, cursor="hand2")
        close_btn.pack(side="right")
        
        # Hover effect for close button
        close_btn.bind("<Enter>", lambda e: close_btn.config(bg="#E50914"))
        close_btn.bind("<Leave>", lambda e: close_btn.config(bg="#212121"))
    
    def _make_draggable(self):
        """Make the window draggable by the title bar"""
        self.title_bar.bind("<Button-1>", self._start_move)
        self.title_bar.bind("<B1-Motion>", self._do_move)
    
    def _start_move(self, event):
        """Start dragging the window"""
        self._x = event.x
        self._y = event.y
    
    def _do_move(self, event):
        """Drag the window"""
        deltax = event.x - self._x
        deltay = event.y - self._y
        x = self.winfo_x() + deltax
        y = self.winfo_y() + deltay
        self.geometry(f"+{x}+{y}")
    
    def _center_window(self):
        """Center the window on screen"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")
