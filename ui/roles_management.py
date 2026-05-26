"""
Roles Management Screen
Admin page to manage roles and permissions for users
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from main import ToolkitApp

from core.auth import AuthManager, ROLE_PERMISSIONS, SPECIAL_PERMISSIONS


class RolesManagement(ttk.Frame):
    """Roles and permissions management screen for admins"""
    
    def __init__(self, parent, app: 'ToolkitApp', hide_header: bool = False):
        super().__init__(parent)
        self.app = app
        self.auth_manager = app.auth_manager
        self.hide_header = hide_header
        
        # Determine theme colors
        self.is_dark = self.app.settings.get("theme", "dark") == "dark"
        self.bg_color = "#1a1a1a" if self.is_dark else "#fafafa"
        self.header_bg = "#212121" if self.is_dark else "#f0f0f0"
        self.card_bg = "#2b2b2b" if self.is_dark else "#ffffff"
        self.text_color = "#ffffff" if self.is_dark else "#000000"
        self.accent_color = self.app.settings.get_accent_color()
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the roles management UI"""
        # Main container
        container = tk.Frame(self, bg=self.bg_color)
        container.pack(fill="both", expand=True)
        
        if not self.hide_header:
            # Header
            header = tk.Frame(container, bg=self.header_bg, height=80)
            header.pack(fill="x")
            header.pack_propagate(False)
            
            title = tk.Label(header, text="👥 Roles & Permissions", 
                           font=("Segoe UI", 28, "bold"),
                           bg=self.header_bg, fg=self.text_color)
            title.pack(side="left", padx=20)
            
            # Back button
            back_btn = ttk.Button(header, text="← Back", command=self.app.show_dashboard)
            back_btn.pack(side="right", padx=20)
        
        # Main content area with two columns
        content_frame = tk.Frame(container, bg=self.bg_color)
        content_frame.pack(fill="both", expand=True, padx=40, pady=20)
        
        # Left column - Users list
        users_frame = ttk.LabelFrame(content_frame, text="Users", padding=15)
        users_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # Users listbox
        self.users_listbox = tk.Listbox(users_frame, 
                                      font=("Segoe UI", 10),
                                      bg=self.card_bg,
                                      fg=self.text_color,
                                      selectmode=tk.SINGLE)
        self.users_listbox.pack(fill="both", expand=True, pady=(0, 10))
        
        # User controls
        user_controls = tk.Frame(users_frame, bg=self.card_bg)
        user_controls.pack(fill="x")
        
        ttk.Button(user_controls, text="Refresh", command=self.load_users).pack(side="left", padx=5)
        ttk.Button(user_controls, text="Change Role", command=self.change_user_role).pack(side="left", padx=5)
        
        # Right column - Role permissions
        permissions_frame = ttk.LabelFrame(content_frame, text="Role Permissions", padding=15)
        permissions_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        # Role selector
        role_row = tk.Frame(permissions_frame, bg=self.card_bg)
        role_row.pack(fill="x", pady=(0, 10))
        
        tk.Label(role_row, text="Select Role:", bg=self.card_bg, fg=self.text_color).pack(side="left", padx=5)
        
        self.role_var = tk.StringVar(value="admin")
        role_options = ttk.OptionMenu(role_row, self.role_var, "admin", 
                                     "admin", "moderator", "analyst", "guest",
                                     command=self.load_role_permissions)
        role_options.pack(side="left", padx=5)
        
        # Tool permissions
        tools_frame = ttk.LabelFrame(permissions_frame, text="Tool Permissions", padding=10)
        tools_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        self.tool_vars = {}
        tools = [
            "password_manager", "converter", "cleaner", "notes", "file_hash",
            "network_tools", "task_manager", "shortcut_launcher", "file_encryption",
            "ocr_extractor", "clipboard_manager", "system_monitor", "backup_manager",
            "social_downloader", "image_resizer", "file_explorer", "script_runner",
            "file_compressor", "file_shredder", "audit_viewer", "startup_optimizer",
            "universal_search", "driver_updater", "gaming_toolbox", "security_center",
            "dev_toolbox", "automation_builder", "floating_widgets", "plugin_marketplace",
            "macro_system", "scenes", "secure_vbox", "homeflix"
        ]
        
        tools_container = tk.Frame(tools_frame, bg=self.card_bg)
        tools_container.pack(fill="both", expand=True)
        
        for i, tool in enumerate(tools):
            var = tk.BooleanVar(value=False)
            self.tool_vars[tool] = var
            check = ttk.Checkbutton(tools_container, text=tool, variable=var)
            check.grid(row=i // 5, column=i % 5, padx=5, pady=2, sticky="w")
        
        # Special permissions
        special_frame = ttk.LabelFrame(permissions_frame, text="Special Permissions", padding=10)
        special_frame.pack(fill="x", pady=(0, 10))
        
        self.special_vars = {}
        special_perms = ["manage_users", "manage_roles", "view_audit_logs", "system_settings", "delete_any_data", "export_data", "manage_tasks"]
        
        special_container = tk.Frame(special_frame, bg=self.card_bg)
        special_container.pack(fill="x")
        
        for i, perm in enumerate(special_perms):
            var = tk.BooleanVar(value=False)
            self.special_vars[perm] = var
            check = ttk.Checkbutton(special_container, text=perm, variable=var)
            check.grid(row=i // 4, column=i % 4, padx=5, pady=2, sticky="w")
        
        # Save button
        ttk.Button(permissions_frame, text="💾 Save Role Permissions", 
                 command=self.save_role_permissions).pack(fill="x", pady=10)
        
        # Load initial data
        self.load_users()
        self.load_role_permissions("admin")
    
    def load_users(self):
        """Load all users into the listbox"""
        self.users_listbox.delete(0, tk.END)
        users = self.auth_manager.get_all_users_with_roles()
        for user in users:
            self.users_listbox.insert(tk.END, f"{user['username']} ({user['role']})")
    
    def load_role_permissions(self, role):
        """Load permissions for selected role"""
        # Load tool permissions from AuthManager
        tool_perms = self.auth_manager.get_role_permissions(role)
        for tool, var in self.tool_vars.items():
            var.set(tool in tool_perms)
        
        # Load special permissions from AuthManager
        special_perms = self.auth_manager.get_special_permissions(role)
        for perm, var in self.special_vars.items():
            var.set(perm in special_perms)
    
    def change_user_role(self):
        """Change role of selected user"""
        selection = self.users_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a user first")
            return
        
        user_info = self.users_listbox.get(selection[0])
        username = user_info.split(" (")[0]
        
        # Create dialog to select new role
        dialog = tk.Toplevel(self.app.root)
        dialog.title(f"Change Role for {username}")
        dialog.geometry("300x150")
        
        # Center the window
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f"{width}x{height}+{x}+{y}")
        
        bg = self.card_bg
        fg = self.text_color
        
        tk.Label(dialog, text="Select new role:", bg=bg, fg=fg).pack(pady=10)
        
        role_var = tk.StringVar(value="guest")
        role_options = ttk.OptionMenu(dialog, role_var, "guest", "guest", "analyst", "moderator", "admin")
        role_options.pack(pady=5)
        
        def save():
            new_role = role_var.get()
            success, message = self.auth_manager.set_user_role(
                self.app.current_user, username, new_role, "admin"  # Using admin password placeholder
            )
            if success:
                messagebox.showinfo("Success", message)
                self.load_users()
                dialog.destroy()
            else:
                messagebox.showerror("Error", message)
        
        ttk.Button(dialog, text="Save", command=save).pack(pady=10)
    
    def save_role_permissions(self):
        """Save role permissions"""
        role = self.role_var.get()
        
        # Collect tool permissions
        tool_perms = [tool for tool, var in self.tool_vars.items() if var.get()]
        
        # Collect special permissions
        special_perms = [perm for perm, var in self.special_vars.items() if var.get()]
        
        # Save permissions via AuthManager
        self.auth_manager.set_role_permissions(role, tool_perms, special_perms)
        
        messagebox.showinfo("Success", 
                           f"Permissions for role '{role}' saved successfully!\n\n"
                           f"Tools: {len(tool_perms)} enabled\n"
                           f"Special: {len(special_perms)} enabled\n\n"
                           f"Changes will take effect immediately for new sessions or after re-login.")


# Made with Bob
