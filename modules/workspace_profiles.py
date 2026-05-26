"""
Workspace Profiles Module - UI
Allows users to save/load full app environments including theme, shortcuts, API keys, vaults, layouts, etc.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from typing import Dict, List
from core.workspace_profiles import WorkspaceProfileManager


class WorkspaceProfiles(ttk.Frame):
    """Workspace profiles management UI"""
    
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.profile_manager = WorkspaceProfileManager(self.app.current_user)
        self.current_profile = None
        
        self._setup_ui()
        self._refresh_profiles_list()
    
    def _setup_ui(self):
        """Setup the workspace profiles UI"""
        # Main container
        container = ttk.Frame(self, padding=20)
        container.pack(fill="both", expand=True)
        
        # Header
        header = ttk.Frame(container)
        header.pack(fill="x", pady=(0, 20))
        
        title = tk.Label(header, text="📁 Workspace Profiles", 
                       font=("Segoe UI", 24, "bold"),
                       bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                       fg="white" if self.app.settings.get("theme") == "dark" else "black")
        title.pack(side="left")
        
        # Back button
        back_btn = ttk.Button(header, text="← Back", command=self.app.show_dashboard)
        back_btn.pack(side="right")
        
        # Current profile info
        info_frame = ttk.LabelFrame(container, text="Current Profile", padding=15)
        info_frame.pack(fill="x", pady=(0, 15))
        
        self.current_profile_label = tk.Label(info_frame, text="No profile loaded",
                                              font=("Segoe UI", 10),
                                              bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                                              fg="white" if self.app.settings.get("theme") == "dark" else "black")
        self.current_profile_label.pack(side="left")
        
        # Save current as profile
        ttk.Button(info_frame, text="💾 Save Current as Profile", 
                 command=self.save_current_profile).pack(side="right", padx=5)
        
        # Profiles list
        list_frame = ttk.LabelFrame(container, text="Available Profiles", padding=15)
        list_frame.pack(fill="both", expand=True, pady=(0, 15))
        
        # Treeview for profiles
        columns = ("name", "theme", "updated")
        self.profiles_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=10)
        
        self.profiles_tree.heading("name", text="Name")
        self.profiles_tree.heading("theme", text="Theme")
        self.profiles_tree.heading("updated", text="Last Updated")
        
        self.profiles_tree.column("name", width=200)
        self.profiles_tree.column("theme", width=100)
        self.profiles_tree.column("updated", width=150)
        
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.profiles_tree.yview)
        self.profiles_tree.configure(yscrollcommand=scrollbar.set)
        
        self.profiles_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Profile actions
        actions_frame = ttk.Frame(list_frame)
        actions_frame.pack(fill="x", pady=(10, 0))
        
        ttk.Button(actions_frame, text="📥 Apply", 
                 command=self.apply_selected_profile).pack(side="left", padx=5)
        ttk.Button(actions_frame, text="✏️ Update", 
                 command=self.update_selected_profile).pack(side="left", padx=5)
        ttk.Button(actions_frame, text="📤 Export", 
                 command=self.export_selected_profile).pack(side="left", padx=5)
        ttk.Button(actions_frame, text="🗑️ Delete", 
                 command=self.delete_selected_profile).pack(side="left", padx=5)
        
        # Import/Export section
        io_frame = ttk.LabelFrame(container, text="Import/Export", padding=15)
        io_frame.pack(fill="x", pady=(0, 15))
        
        ttk.Button(io_frame, text="📥 Import Profile", 
                 command=self.import_profile).pack(side="left", padx=5)
        
        # Profile details
        details_frame = ttk.LabelFrame(container, text="Profile Details", padding=15)
        details_frame.pack(fill="both", expand=True)
        
        self.details_text = tk.Text(details_frame, height=8, 
                                   font=("Consolas", 9),
                                   bg="#2b2b2b" if self.app.settings.get("theme") == "dark" else "white",
                                   fg="white" if self.app.settings.get("theme") == "dark" else "black",
                                   wrap=tk.WORD)
        self.details_text.pack(fill="both", expand=True)
        
        # Bind selection
        self.profiles_tree.bind("<<TreeviewSelect>>", self.on_profile_select)
    
    def _refresh_profiles_list(self):
        """Refresh the profiles list"""
        # Clear current list
        for item in self.profiles_tree.get_children():
            self.profiles_tree.delete(item)
        
        # Load profiles
        profiles = self.profile_manager.list_profiles()
        
        for profile in profiles:
            self.profiles_tree.insert("", "end", values=(
                profile["name"],
                profile["theme"],
                profile["updated_at"][:19] if profile["updated_at"] else "N/A"
            ))
    
    def save_current_profile(self):
        """Save current settings as a new profile"""
        # Ask for profile name
        name = tk.simpledialog.askstring("Save Profile", "Enter profile name:")
        
        if not name:
            return
        
        # Collect current settings
        current_settings = {
            "theme": self.app.settings.get("theme", "dark"),
            "accent_color": self.app.settings.get("default_accent", "blue"),
            "shortcuts": [],  # TODO: Collect from shortcut launcher
            "api_keys": {},  # TODO: Collect from settings
            "vault_references": [],  # TODO: Collect vault references
            "layout_config": {},  # TODO: Collect layout config
            "script_references": [],  # TODO: Collect script references
            "notes_references": [],  # TODO: Collect notes references
            "custom_settings": self.app.settings.settings
        }
        
        # Create profile
        success, message = self.profile_manager.create_profile(name, current_settings)
        
        if success:
            messagebox.showinfo("Success", message)
            self._refresh_profiles_list()
        else:
            messagebox.showerror("Error", message)
    
    def on_profile_select(self, event):
        """Handle profile selection"""
        selection = self.profiles_tree.selection()
        
        if not selection:
            return
        
        item = selection[0]
        profile_name = self.profiles_tree.item(item, "values")[0]
        
        # Load profile details
        profile = self.profile_manager.load_profile(profile_name)
        
        if profile:
            details = f"""Name: {profile.name}
Created: {profile.created_at}
Updated: {profile.updated_at}
Theme: {profile.theme}
Accent Color: {profile.accent_color}

Shortcuts: {len(profile.shortcuts)}
API Keys: {len(profile.api_keys)}
Vault References: {len(profile.vault_references)}
Script References: {len(profile.script_references)}
Notes References: {len(profile.notes_references)}
"""
            self.details_text.delete(1.0, tk.END)
            self.details_text.insert(1.0, details)
    
    def apply_selected_profile(self):
        """Apply selected profile to current session"""
        selection = self.profiles_tree.selection()
        
        if not selection:
            messagebox.showwarning("No Selection", "Please select a profile to apply.")
            return
        
        item = selection[0]
        profile_name = self.profiles_tree.item(item, "values")[0]
        
        # Confirm
        confirm = messagebox.askyesno(
            "Apply Profile",
            f"Apply profile '{profile_name}'? This will change your current settings."
        )
        
        if not confirm:
            return
        
        # Apply profile
        success, message = self.profile_manager.apply_profile(profile_name, self.app.settings)
        
        if success:
            messagebox.showinfo("Success", message)
            self.current_profile = profile_name
            self.current_profile_label.config(text=f"Current: {profile_name}")
            
            # Refresh UI
            self.app._apply_theme()
            self.app._apply_accent_colors()
            self.app.show_dashboard()
        else:
            messagebox.showerror("Error", message)
    
    def update_selected_profile(self):
        """Update selected profile with current settings"""
        selection = self.profiles_tree.selection()
        
        if not selection:
            messagebox.showwarning("No Selection", "Please select a profile to update.")
            return
        
        item = selection[0]
        profile_name = self.profiles_tree.item(item, "values")[0]
        
        # Confirm
        confirm = messagebox.askyesno(
            "Update Profile",
            f"Update profile '{profile_name}' with current settings?"
        )
        
        if not confirm:
            return
        
        # Collect current settings
        current_settings = {
            "theme": self.app.settings.get("theme", "dark"),
            "accent_color": self.app.settings.get("default_accent", "blue"),
            "custom_settings": self.app.settings.settings
        }
        
        # Update profile
        success, message = self.profile_manager.update_profile(profile_name, current_settings)
        
        if success:
            messagebox.showinfo("Success", message)
            self._refresh_profiles_list()
        else:
            messagebox.showerror("Error", message)
    
    def export_selected_profile(self):
        """Export selected profile to file"""
        selection = self.profiles_tree.selection()
        
        if not selection:
            messagebox.showwarning("No Selection", "Please select a profile to export.")
            return
        
        item = selection[0]
        profile_name = self.profiles_tree.item(item, "values")[0]
        
        # Ask for export location
        export_path = filedialog.asksaveasfilename(
            title="Export Profile",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialfile=f"{profile_name}.json"
        )
        
        if not export_path:
            return
        
        # Export profile
        success, message = self.profile_manager.export_profile(profile_name, export_path)
        
        if success:
            messagebox.showinfo("Success", message)
        else:
            messagebox.showerror("Error", message)
    
    def delete_selected_profile(self):
        """Delete selected profile"""
        selection = self.profiles_tree.selection()
        
        if not selection:
            messagebox.showwarning("No Selection", "Please select a profile to delete.")
            return
        
        item = selection[0]
        profile_name = self.profiles_tree.item(item, "values")[0]
        
        # Confirm
        confirm = messagebox.askyesno(
            "Delete Profile",
            f"Are you sure you want to delete profile '{profile_name}'? This cannot be undone."
        )
        
        if not confirm:
            return
        
        # Delete profile
        success, message = self.profile_manager.delete_profile(profile_name)
        
        if success:
            messagebox.showinfo("Success", message)
            self._refresh_profiles_list()
            self.details_text.delete(1.0, tk.END)
        else:
            messagebox.showerror("Error", message)
    
    def import_profile(self):
        """Import profile from file"""
        # Ask for import location
        import_path = filedialog.askopenfilename(
            title="Import Profile",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if not import_path:
            return
        
        # Ask for new name
        new_name = tk.simpledialog.askstring("Import Profile", "Enter name for imported profile:")
        
        if not new_name:
            new_name = None
        
        # Import profile
        success, message = self.profile_manager.import_profile(import_path, new_name)
        
        if success:
            messagebox.showinfo("Success", message)
            self._refresh_profiles_list()
        else:
            messagebox.showerror("Error", message)


import tkinter.simpledialog

# Made with Bob
