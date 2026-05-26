"""
Profile Selection Screen
Allows users to select their workspace profile before accessing the dashboard
"""

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from main import ToolkitApp


class ProfileSelection(ttk.Frame):
    """Profile selection screen for workspace profiles"""
    
    def __init__(self, parent, app: 'ToolkitApp'):
        super().__init__(parent)
        self.app = app
        self.selected_profile = None
        
        # Determine theme colors
        self.is_dark = self.app.settings.get("theme", "dark") == "dark"
        self.bg_color = "#1a1a1a" if self.is_dark else "#fafafa"
        self.header_bg = "#212121" if self.is_dark else "#f0f0f0"
        self.card_bg = "#2b2b2b" if self.is_dark else "#ffffff"
        self.text_color = "#ffffff" if self.is_dark else "#000000"
        self.accent_color = self.app.settings.get_accent_color()
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the profile selection UI"""
        # Main container with scrollable area
        container = tk.Frame(self, bg=self.bg_color)
        container.pack(fill="both", expand=True)
        
        # Header
        header = tk.Frame(container, bg=self.header_bg, height=80)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        title = tk.Label(header, text="📁 Select Workspace Profile", 
                       font=("Segoe UI", 28, "bold"),
                       bg=self.header_bg, fg=self.text_color)
        title.pack(pady=20)
        
        subtitle = tk.Label(header, text="Choose a profile to load your saved environment",
                          font=("Segoe UI", 12),
                          bg=self.header_bg, fg="#888888" if self.is_dark else "#666666")
        subtitle.pack()
        
        # Scrollable area for profiles
        scroll_container = tk.Frame(container, bg=self.bg_color)
        scroll_container.pack(fill="both", expand=True)
        
        # Canvas and scrollbar
        canvas = tk.Canvas(scroll_container, bg=self.bg_color, highlightthickness=0)
        scrollbar = ttk.Scrollbar(scroll_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.bg_color)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=canvas.winfo_width())
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Profile cards container
        profiles_container = tk.Frame(scrollable_frame, bg=self.bg_color)
        profiles_container.pack(fill="both", expand=True, padx=40, pady=20)
        
        # Load available profiles
        from core.workspace_profiles import WorkspaceProfileManager
        self.profile_manager = WorkspaceProfileManager(self.app.current_user)
        self.profiles = self.profile_manager.list_profiles()
        
        # Create profile cards
        if self.profiles:
            for i, profile in enumerate(self.profiles):
                self._create_profile_card(profiles_container, profile, i)
        else:
            # No profiles message
            no_profiles = tk.Label(profiles_container, 
                                  text="No workspace profiles found.\nCreate one from the dashboard.",
                                  font=("Segoe UI", 14),
                                  bg=self.bg_color, fg=self.text_color)
            no_profiles.pack(expand=True)
        
        # Skip button - fixed at bottom
        skip_frame = tk.Frame(container, bg=self.bg_color)
        skip_frame.pack(fill="x", padx=40, pady=10)
        
        ttk.Button(skip_frame, text="Skip → Use Default Settings", 
                 command=self.skip_selection).pack(side="right")
        
        # Logout button
        ttk.Button(skip_frame, text="Logout", 
                 command=self.app.logout).pack(side="left")
    
    def _create_profile_card(self, parent, profile, index):
        """Create a profile selection card"""
        card = tk.Frame(parent, bg=self.card_bg, width=300, height=200,
                      highlightthickness=2, highlightbackground=self.border_color if hasattr(self, 'border_color') else "#3d3d3d")
        card.grid(row=index // 4, column=index % 4, padx=10, pady=10)
        card.pack_propagate(False)
        
        # Profile icon
        icon = tk.Label(card, text="📁", font=("Segoe UI", 48),
                       bg=self.card_bg, fg=self.accent_color)
        icon.pack(pady=(20, 10))
        
        # Profile name
        name = tk.Label(card, text=profile["name"], font=("Segoe UI", 14, "bold"),
                      bg=self.card_bg, fg=self.text_color)
        name.pack()
        
        # Profile info
        theme = profile.get("theme", "dark")
        accent = profile.get("accent_color", "blue")
        updated = profile.get("updated_at", "")[:10] if profile.get("updated_at") else "N/A"
        
        info = tk.Label(card, text=f"Theme: {theme}\nAccent: {accent}\nUpdated: {updated}",
                       font=("Segoe UI", 9),
                       bg=self.card_bg, fg="#888888" if self.is_dark else "#666666")
        info.pack(pady=5)
        
        # Load button
        load_btn = ttk.Button(card, text="Load Profile",
                           command=lambda p=profile["name"]: self.load_profile(p))
        load_btn.pack(pady=10)
    
    def load_profile(self, profile_name):
        """Load selected profile and go to dashboard"""
        success, message = self.profile_manager.apply_profile(profile_name, self.app.settings)
        
        if success:
            self.app._apply_theme()
            self.app._apply_accent_colors()
            self.app.show_dashboard()
        else:
            tk.messagebox.showerror("Error", message)
    
    def skip_selection(self):
        """Skip profile selection and use default settings"""
        self.app.show_dashboard()


# Made with Bob
