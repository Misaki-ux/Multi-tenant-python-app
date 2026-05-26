"""
Settings Screen
Allows users to configure theme, accent color, language, resolution, and select profiles
"""

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from main import ToolkitApp

from core.translations import translation_manager


class SettingsScreen(ttk.Frame):
    """Settings screen for application configuration"""
    
    # Predefined profiles
    PROFILES = {
        "Gaming": {
            "theme": "dark",
            "accent_color": "green",
            "description": "Optimized for gaming with green accent"
        },
        "Work": {
            "theme": "light",
            "accent_color": "blue",
            "description": "Professional work environment"
        },
        "Productivity": {
            "theme": "dark",
            "accent_color": "purple",
            "description": "Focus-oriented productivity setup"
        },
        "Socials": {
            "theme": "light",
            "accent_color": "orange",
            "description": "Social media friendly"
        },
        "Dev": {
            "theme": "dark",
            "accent_color": "blue",
            "description": "Developer-focused environment"
        },
        "PenTest": {
            "theme": "dark",
            "accent_color": "red",
            "description": "Penetration testing setup"
        },
        "Other": {
            "theme": "dark",
            "accent_color": "blue",
            "description": "Custom configuration"
        }
    }
    
    def __init__(self, parent, app: 'ToolkitApp'):
        super().__init__(parent)
        self.app = app
        
        # Determine theme colors
        self.is_dark = self.app.settings.get("theme", "dark") == "dark"
        self.bg_color = "#1a1a1a" if self.is_dark else "#fafafa"
        self.header_bg = "#212121" if self.is_dark else "#f0f0f0"
        self.card_bg = "#2b2b2b" if self.is_dark else "#ffffff"
        self.text_color = "#ffffff" if self.is_dark else "#000000"
        self.accent_color = self.app.settings.get_accent_color()
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the settings UI"""
        # Main container
        container = tk.Frame(self, bg=self.bg_color)
        container.pack(fill="both", expand=True)
        
        # Header
        header = tk.Frame(container, bg=self.header_bg, height=80)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        title = tk.Label(header, text=f"⚙️ {translation_manager.get('settings', 'Settings')}", 
                       font=("Segoe UI", 28, "bold"),
                       bg=self.header_bg, fg=self.text_color)
        title.pack(side="left", padx=20)
        
        # Back button
        back_btn = ttk.Button(header, text=f"← {translation_manager.get('back', 'Back')}", command=self.app.show_dashboard)
        back_btn.pack(side="right", padx=20)
        
        # Settings container
        settings_container = tk.Frame(container, bg=self.bg_color)
        settings_container.pack(fill="both", expand=True, padx=40, pady=20)
        
        # Theme settings
        theme_frame = ttk.LabelFrame(settings_container, text=translation_manager.get("appearance", "Appearance"), padding=15)
        theme_frame.pack(fill="x", pady=(0, 15))
        
        # Theme selection
        theme_row = tk.Frame(theme_frame, bg=self.card_bg)
        theme_row.pack(fill="x", pady=5)
        
        tk.Label(theme_row, text=f"{translation_manager.get('theme', 'Theme')}:", bg=self.card_bg, fg=self.text_color).pack(side="left", padx=5)
        
        self.theme_var = tk.StringVar(value=self.app.settings.get("theme", "dark"))
        theme_options = ttk.OptionMenu(theme_row, self.theme_var, 
                                       self.app.settings.get("theme", "dark"),
                                       "dark", "light")
        theme_options.pack(side="left", padx=5)
        
        # Accent color
        accent_row = tk.Frame(theme_frame, bg=self.card_bg)
        accent_row.pack(fill="x", pady=5)
        
        tk.Label(accent_row, text=f"{translation_manager.get('accent', 'Accent')} {translation_manager.get('color', 'Color')}:", bg=self.card_bg, fg=self.text_color).pack(side="left", padx=5)
        
        self.accent_var = tk.StringVar(value=self.app.settings.get("default_accent", "blue"))
        accent_colors = ["blue", "purple", "green", "orange", "red"]
        accent_options = ttk.OptionMenu(accent_row, self.accent_var,
                                       self.app.settings.get("default_accent", "blue"),
                                       *accent_colors)
        accent_options.pack(side="left", padx=5)
        
        # Language settings
        language_frame = ttk.LabelFrame(settings_container, text=translation_manager.get("language", "Language"), padding=15)
        language_frame.pack(fill="x", pady=(0, 15))
        
        lang_row = tk.Frame(language_frame, bg=self.card_bg)
        lang_row.pack(fill="x", pady=5)
        
        tk.Label(lang_row, text=f"{translation_manager.get('language', 'Language')}:", bg=self.card_bg, fg=self.text_color).pack(side="left", padx=5)
        
        self.language_var = tk.StringVar(value=self.app.settings.get("language", "EN"))
        lang_options = ttk.OptionMenu(lang_row, self.language_var,
                                      self.app.settings.get("language", "EN"),
                                      "EN", "FR")
        lang_options.pack(side="left", padx=5)
        
        # Session timeout settings
        session_frame = ttk.LabelFrame(settings_container, text="Session Settings", padding=15)
        session_frame.pack(fill="x", pady=(0, 15))
        
        # User Profile settings
        profile_frame = ttk.LabelFrame(settings_container, text="User Profile", padding=15)
        profile_frame.pack(fill="x", pady=(0, 15))
        
        # Current user info
        user = self.app.auth_manager.get_user(self.app.current_user)
        
        # Name field
        name_row = tk.Frame(profile_frame, bg=self.card_bg)
        name_row.pack(fill="x", pady=5)
        
        tk.Label(name_row, text="Full Name:", bg=self.card_bg, fg=self.text_color).pack(side="left", padx=5)
        
        self.name_var = tk.StringVar(value=user.get("full_name", ""))
        name_entry = ttk.Entry(name_row, textvariable=self.name_var, width=30)
        name_entry.pack(side="left", padx=5)
        
        # Email field
        email_row = tk.Frame(profile_frame, bg=self.card_bg)
        email_row.pack(fill="x", pady=5)
        
        tk.Label(email_row, text="Email:", bg=self.card_bg, fg=self.text_color).pack(side="left", padx=5)
        
        self.email_var = tk.StringVar(value=user.get("email", ""))
        email_entry = ttk.Entry(email_row, textvariable=self.email_var, width=30)
        email_entry.pack(side="left", padx=5)
        
        # Password change
        password_row = tk.Frame(profile_frame, bg=self.card_bg)
        password_row.pack(fill="x", pady=5)
        
        tk.Label(password_row, text="New Password:", bg=self.card_bg, fg=self.text_color).pack(side="left", padx=5)
        
        self.password_var = tk.StringVar(value="")
        password_entry = ttk.Entry(password_row, textvariable=self.password_var, show="*", width=20)
        password_entry.pack(side="left", padx=5)
        
        tk.Label(password_row, text="(leave empty to keep current)", bg=self.card_bg, fg="#888888" if self.is_dark else "#666666").pack(side="left", padx=5)
        
        # Avatar selection
        avatar_row = tk.Frame(profile_frame, bg=self.card_bg)
        avatar_row.pack(fill="x", pady=5)
        
        tk.Label(avatar_row, text="Avatar:", bg=self.card_bg, fg=self.text_color).pack(side="left", padx=5)
        
        self.avatar_var = tk.StringVar(value=user.get("avatar", "👤"))
        avatar_options = ["👤", "👨", "👩", "🧑", "👴", "👵", "🧔", "👱", "👱‍♀️", "🦸", "🦸‍♀️", "🦹", "🦹‍♀️"]
        avatar_combo = ttk.OptionMenu(avatar_row, self.avatar_var, self.avatar_var.get(), *avatar_options)
        avatar_combo.pack(side="left", padx=5)
        
        timeout_row = tk.Frame(session_frame, bg=self.card_bg)
        timeout_row.pack(fill="x", pady=5)
        
        tk.Label(timeout_row, text="Session Timeout (minutes):", bg=self.card_bg, fg=self.text_color).pack(side="left", padx=5)
        
        self.timeout_var = tk.StringVar(value=str(self.app.settings.get("session_timeout", "30")))
        timeout_options = ttk.OptionMenu(timeout_row, self.timeout_var,
                                       self.app.settings.get("session_timeout", "30"),
                                       "15", "30", "60", "120", "0")
        timeout_options.pack(side="left", padx=5)
        
        tk.Label(timeout_row, text="(0 = never)", bg=self.card_bg, fg="#888888" if self.is_dark else "#666666").pack(side="left", padx=5)
        
        # Module preferences selection
        modules_frame = ttk.LabelFrame(settings_container, text="Dashboard Modules", padding=15)
        modules_frame.pack(fill="x", pady=(0, 15))
        
        tk.Label(modules_frame, text="Select which modules you want to see on your dashboard:",
                 font=("Segoe UI", 9), bg=self.card_bg, fg=self.text_color).pack(anchor="w", pady=(0, 10))
        
        # Get modules allowed for the current user's role
        allowed_modules = self.app.auth_manager.get_allowed_tools(self.app.current_user)
        hidden_modules = self.app.settings.get("hidden_modules", [])
        
        self.module_vars = {}
        modules_grid = tk.Frame(modules_frame, bg=self.card_bg)
        modules_grid.pack(fill="x")
        
        for i, module_id in enumerate(allowed_modules):
            var = tk.BooleanVar(value=module_id not in hidden_modules)
            self.module_vars[module_id] = var
            # Format name: replace underscores with spaces and title case
            display_name = module_id.replace("_", " ").title()
            cb = ttk.Checkbutton(modules_grid, text=display_name, variable=var)
            cb.grid(row=i // 4, column=i % 4, sticky="w", padx=10, pady=2)
            
        # Resolution settings
        resolution_frame = ttk.LabelFrame(settings_container, text=translation_manager.get("display", "Display"), padding=15)
        resolution_frame.pack(fill="x", pady=(0, 15))
        resolution_frame.columnconfigure(1, weight=1)

        res_row = tk.Frame(resolution_frame, bg=self.card_bg)
        res_row.pack(fill="x", pady=5)
        
        tk.Label(res_row, text="Window Size:", bg=self.card_bg, fg=self.text_color).pack(side="left", padx=5)
        
        self.resolution_var = tk.StringVar(value=self.app.settings.get("resolution", "1280x720"))
        resolutions = ["1280x720", "1366x768", "1920x1080", "2560x1440", "3840x2160"]
        res_options = ttk.OptionMenu(res_row, self.resolution_var,
                                    self.app.settings.get("resolution", "1280x720"),
                                    *resolutions)
        res_options.pack(side="left", padx=5)

        # Profile selection (accessible to all users)
        profile_frame = ttk.LabelFrame(settings_container, text=translation_manager.get("quick_profiles", "Quick Profiles"), padding=15)
        profile_frame.pack(fill="both", expand=True, pady=(0, 15))
        
        profile_info = tk.Label(profile_frame, 
                              text="Select a pre-configured profile for quick setup:",
                              font=("Segoe UI", 10),
                              bg=self.card_bg, fg=self.text_color)
        profile_info.pack(pady=(0, 10))
        
        # Profile buttons grid
        profile_buttons = tk.Frame(profile_frame, bg=self.card_bg)
        profile_buttons.pack(fill="both", expand=True)
        
        for i, (profile_name, profile_config) in enumerate(self.PROFILES.items()):
            btn = ttk.Button(profile_buttons, 
                           text=f"{profile_name}\n({profile_config['description']})",
                           command=lambda p=profile_name: self.apply_profile(p))
            btn.grid(row=i // 4, column=i % 4, padx=5, pady=5, sticky="nsew")
        
        # Configure grid weights
        for i in range(4):
            profile_buttons.grid_columnconfigure(i, weight=1)
        
        # Save button
        save_frame = tk.Frame(settings_container, bg=self.bg_color)
        save_frame.pack(fill="x", pady=10)
        
        # Roles management button (admin only)
        if self.app.auth_manager.get_user_role(self.app.current_user) == "admin":
            # Module permissions configuration (admin only, redirect to RolesManagement)
            modules_frame = ttk.LabelFrame(settings_container, text="Module Permissions", padding=15)
            modules_frame.pack(fill="both", expand=True, pady=(0, 15))
            
            modules_info = tk.Label(modules_frame, 
                                  text="Configure which modules are accessible for each role. "
                                       "This is an admin function.",
                                  font=("Segoe UI", 10),
                                  bg=self.card_bg, fg=self.text_color)
            modules_info.pack(pady=(0, 10))
            
            ttk.Button(save_frame, text="👥 Manage Roles", 
                     command=lambda: self.app.show_module("roles_management")).pack(side="right", padx=5)
        
        ttk.Button(save_frame, text=f"💾 {translation_manager.get('save_settings', 'Save Settings')}", 
                 command=self.save_settings).pack(side="right")
        
        ttk.Button(save_frame, text=f"🔄 {translation_manager.get('reset_defaults', 'Reset to Defaults')}", 
                 command=self.reset_settings).pack(side="right", padx=5)
    
    def apply_profile(self, profile_name):
        """Apply a predefined profile"""
        profile = self.PROFILES.get(profile_name)
        if profile:
            self.theme_var.set(profile["theme"])
            self.accent_var.set(profile["accent_color"])
            tk.messagebox.showinfo("Profile Applied", f"Applied {profile_name} profile")
    
    def save_settings(self):
        """Save all settings"""
        # Save user profile
        self._save_user_profile()
        
        # Save theme
        self.app.settings.set("theme", self.theme_var.get())
        
        # Save accent color
        self.app.settings.set("default_accent", self.accent_var.get())
        
        # Save language
        self.app.settings.set("language", self.language_var.get())
        translation_manager.set_language(self.language_var.get())
        
        # Save session timeout
        self.app.settings.set("session_timeout", self.timeout_var.get())
        
        # Save resolution
        self.app.settings.set("resolution", self.resolution_var.get())

        # Save Module Visibility
        hidden = [m_id for m_id, var in self.module_vars.items() if not var.get()]
        self.app.settings.set("hidden_modules", hidden)
        
        # Apply changes
        self.app._apply_theme()
        self.app._apply_accent_colors()
        
        # Apply resolution
        width, height = map(int, self.resolution_var.get().split("x"))
        self.app.root.geometry(f"{width}x{height}")
        
        tk.messagebox.showinfo("Settings Saved", translation_manager.get("settings_saved", "Settings have been saved successfully!"))
    
    def _save_user_profile(self):
        """Save user profile information"""
        data = self.app.auth_manager._load_users()
        
        for user in data["users"]:
            if user["username"].lower() == self.app.current_user.lower():
                # Update user info
                user["full_name"] = self.name_var.get()
                user["email"] = self.email_var.get()
                user["avatar"] = self.avatar_var.get()
                
                # Save user data
                self.app.auth_manager._save_users(data)
                
                # Update password if provided
                if self.password_var.get():
                    self.app.auth_manager.update_password(self.app.current_user, self.password_var.get())
                break
    
    def reset_settings(self):
        """Reset settings to defaults"""
        self.theme_var.set("dark")
        self.accent_var.set("blue")
        self.language_var.set("EN")
        self.timeout_var.set("30")
        self.resolution_var.set("1280x720")
        
        tk.messagebox.showinfo("Reset", translation_manager.get("settings_reset", "Settings have been reset to defaults. Click Save to apply."))


import tkinter.messagebox

# Made with Bob
