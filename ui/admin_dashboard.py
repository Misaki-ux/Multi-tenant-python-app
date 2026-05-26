"""
Admin Dashboard - Centralized admin management interface
Allows admins to manage users, profiles, roles, permissions, and modules
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING
import json
from pathlib import Path

if TYPE_CHECKING:
    from main import ToolkitApp


class AdminDashboard(ttk.Frame):
    """Admin dashboard for managing users, profiles, roles, permissions, and modules"""
    
    def __init__(self, parent, app: 'ToolkitApp'):
        super().__init__(parent)
        self.app = app
        self.current_user = app.current_user
        
        # Check if user is admin
        if not self._is_admin():
            messagebox.showerror("Access Denied", "You don't have permission to access this page.")
            self.app.show_dashboard()
            return
        
        self._setup_ui()
    
    def _is_admin(self):
        """Check if current user is admin"""
        from core.auth import AuthManager
        auth_manager = AuthManager()
        return auth_manager.get_user_role(self.current_user) == "admin"
    
    def _setup_ui(self):
        """Setup the admin dashboard UI"""
        # Main container
        container = ttk.Frame(self, padding=20)
        container.pack(fill="both", expand=True)
        
        # Header
        header = ttk.Frame(container)
        header.pack(fill="x", pady=(0, 20))
        
        title = tk.Label(header, text="🔐 Admin Dashboard", 
                       font=("Segoe UI", 24, "bold"),
                       bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                       fg="white" if self.app.settings.get("theme") == "dark" else "black")
        title.pack(side="left")
        
        # Back button
        back_btn = ttk.Button(header, text="← Back", command=self.app.show_dashboard)
        back_btn.pack(side="right")
        
        # Main content with tabs
        notebook = ttk.Notebook(container)
        notebook.pack(fill="both", expand=True)
        
        # Users tab
        users_tab = ttk.Frame(notebook)
        notebook.add(users_tab, text="👥 Users")
        self._setup_users_tab(users_tab)
        
        # Roles tab
        roles_tab = ttk.Frame(notebook)
        notebook.add(roles_tab, text="🎭 Roles")
        self._setup_roles_tab(roles_tab)
        
        # Profiles tab
        profiles_tab = ttk.Frame(notebook)
        notebook.add(profiles_tab, text="📁 Profiles")
        self._setup_profiles_tab(profiles_tab)
        
        # Modules tab - redirect to settings
        modules_tab = ttk.Frame(notebook)
        notebook.add(modules_tab, text="🧩 Modules")
        self._setup_modules_redirect_tab(modules_tab)
    
    def _setup_users_tab(self, parent):
        """Setup users management tab"""
        # Header
        header = ttk.Frame(parent)
        header.pack(fill="x", pady=10)
        
        ttk.Label(header, text="User Management", font=("Segoe UI", 14, "bold")).pack(side="left")
        ttk.Button(header, text="➕ Add User", command=self._add_user).pack(side="right")
        
        # Users list
        list_frame = ttk.Frame(parent)
        list_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Treeview for users
        columns = ("username", "role", "full_name", "email", "created_at")
        self.users_tree = ttk.Treeview(list_frame, columns=columns, show="headings")
        
        self.users_tree.heading("username", text="Username")
        self.users_tree.heading("role", text="Role")
        self.users_tree.heading("full_name", text="Full Name")
        self.users_tree.heading("email", text="Email")
        self.users_tree.heading("created_at", text="Created")
        
        self.users_tree.column("username", width=150)
        self.users_tree.column("role", width=100)
        self.users_tree.column("full_name", width=150)
        self.users_tree.column("email", width=200)
        self.users_tree.column("created_at", width=150)
        
        self.users_tree.pack(side="left", fill="both", expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.users_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.users_tree.configure(yscrollcommand=scrollbar.set)
        
        # Action buttons
        btn_frame = ttk.Frame(parent)
        btn_frame.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(btn_frame, text="📝 Edit User", command=self._edit_user).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="🗑️ Delete User", command=self._delete_user).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="🔄 Refresh", command=self._load_users).pack(side="right", padx=5)
        
        # Load users
        self._load_users()
    
    def _load_users(self):
        """Load users from database"""
        # Clear existing items
        for item in self.users_tree.get_children():
            self.users_tree.delete(item)
        
        # Load users from users.json
        users_file = Path("data/users.json")
        if users_file.exists():
            with open(users_file, "r") as f:
                data = json.load(f)
                for user in data.get("users", []):
                    self.users_tree.insert("", "end", values=(
                        user.get("username", ""),
                        user.get("role", ""),
                        user.get("full_name", ""),
                        user.get("email", ""),
                        user.get("created_at", "")[:10] if user.get("created_at") else "N/A"
                    ))
    
    def _add_user(self):
        """Add a new user"""
        messagebox.showinfo("Add User", "User creation feature - to be implemented")
    
    def _edit_user(self):
        """Edit selected user"""
        selected = self.users_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a user to edit")
            return
        
        username = self.users_tree.item(selected[0])["values"][0]
        
        # Load user data
        users_file = Path("data/users.json")
        if not users_file.exists():
            messagebox.showerror("Error", "Users file not found")
            return
        
        with open(users_file, "r") as f:
            data = json.load(f)
        
        user_data = None
        for user in data["users"]:
            if user["username"] == username:
                user_data = user
                break
        
        if not user_data:
            messagebox.showerror("Error", "User not found")
            return
        
        # Create edit dialog
        edit_window = tk.Toplevel(self)
        edit_window.title(f"Edit User: {username}")
        edit_window.geometry("500x550")
        edit_window.transient(self)
        edit_window.grab_set()
        
        # Center the window
        edit_window.update_idletasks()
        width = edit_window.winfo_width()
        height = edit_window.winfo_height()
        x = (edit_window.winfo_screenwidth() // 2) - (width // 2)
        y = (edit_window.winfo_screenheight() // 2) - (height // 2)
        edit_window.geometry(f"{width}x{height}+{x}+{y}")
        
        # Apply theme
        is_dark = self.app.settings.get("theme") == "dark"
        bg_color = "#212121" if is_dark else "#f0f0f0"
        fg_color = "white" if is_dark else "black"
        
        edit_window.configure(bg=bg_color)
        
        # Username (read-only)
        tk.Label(edit_window, text="Username:", bg=bg_color, fg=fg_color).pack(pady=(10, 5))
        username_entry = tk.Entry(edit_window, width=30)
        username_entry.insert(0, username)
        username_entry.config(state="disabled")
        username_entry.pack(pady=5)
        
        # Full name
        tk.Label(edit_window, text="Full Name:", bg=bg_color, fg=fg_color).pack(pady=(10, 5))
        fullname_var = tk.StringVar(value=user_data.get("full_name", ""))
        fullname_entry = tk.Entry(edit_window, textvariable=fullname_var, width=30)
        fullname_entry.pack(pady=5)
        
        # Email
        tk.Label(edit_window, text="Email:", bg=bg_color, fg=fg_color).pack(pady=(10, 5))
        email_var = tk.StringVar(value=user_data.get("email", ""))
        email_entry = tk.Entry(edit_window, textvariable=email_var, width=30)
        email_entry.pack(pady=5)
        
        # Role
        tk.Label(edit_window, text="Role:", bg=bg_color, fg=fg_color).pack(pady=(10, 5))
        role_var = tk.StringVar(value=user_data.get("role", "guest"))
        role_combo = ttk.Combobox(edit_window, textvariable=role_var, values=["guest", "analyst", "moderator", "admin"], state="readonly", width=27)
        role_combo.pack(pady=5)
        
        # Password (optional)
        tk.Label(edit_window, text="New Password (leave blank to keep current):", bg=bg_color, fg=fg_color).pack(pady=(10, 5))
        password_var = tk.StringVar()
        password_entry = tk.Entry(edit_window, textvariable=password_var, width=30, show="*")
        password_entry.pack(pady=5)
        
        # Confirm Password
        tk.Label(edit_window, text="Confirm New Password:", bg=bg_color, fg=fg_color).pack(pady=(10, 5))
        confirm_password_var = tk.StringVar()
        confirm_password_entry = tk.Entry(edit_window, textvariable=confirm_password_var, width=30, show="*")
        confirm_password_entry.pack(pady=5)
        
        # Buttons
        btn_frame = tk.Frame(edit_window, bg=bg_color)
        btn_frame.pack(pady=20)
        
        def save_changes():
            # Validate password if provided
            new_password = password_var.get()
            if new_password:
                if len(new_password) < 6:
                    messagebox.showerror("Error", "Password must be at least 6 characters")
                    return
                if new_password != confirm_password_var.get():
                    messagebox.showerror("Error", "Passwords do not match")
                    return
            
            # Update user data
            for user in data["users"]:
                if user["username"] == username:
                    user["full_name"] = fullname_var.get()
                    user["email"] = email_var.get()
                    user["role"] = role_var.get()
                    
                    # Update password if provided
                    if new_password:
                        from core.auth import AuthManager
                        auth_manager = AuthManager()
                        user["password_hash"] = auth_manager.hash_password(new_password)
                    
                    break
            
            # Save to file
            with open(users_file, "w") as f:
                json.dump(data, f, indent=2)
            
            self._load_users()
            messagebox.showinfo("Success", f"User '{username}' updated successfully")
            edit_window.destroy()
        
        ttk.Button(btn_frame, text="Save", command=save_changes).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Cancel", command=edit_window.destroy).pack(side="left", padx=5)
    
    def _delete_user(self):
        """Delete selected user"""
        selected = self.users_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a user to delete")
            return
        
        username = self.users_tree.item(selected[0])["values"][0]
        
        if username == self.current_user:
            messagebox.showerror("Error", "You cannot delete your own account")
            return
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete user '{username}'?"):
            # Delete user from users.json
            users_file = Path("data/users.json")
            if users_file.exists():
                with open(users_file, "r") as f:
                    data = json.load(f)
                
                data["users"] = [u for u in data["users"] if u["username"] != username]
                
                with open(users_file, "w") as f:
                    json.dump(data, f, indent=2)
                
                self._load_users()
                messagebox.showinfo("Success", f"User '{username}' deleted successfully")
    
    def _setup_roles_tab(self, parent):
        """Setup roles management tab"""
        # Header
        header = ttk.Frame(parent)
        header.pack(fill="x", pady=10)
        
        ttk.Label(header, text="Roles & Permissions", font=("Segoe UI", 14, "bold")).pack(side="left")
        ttk.Button(header, text="➕ Add Role", command=self._add_role).pack(side="right")
        
        # Info
        info = tk.Label(parent, text="Manage roles and their permissions. Use the Roles Management module for detailed configuration.",
                      font=("Segoe UI", 9),
                      fg="#888888" if self.app.settings.get("theme") == "dark" else "#666666")
        info.pack(pady=5)
        
        # Navigate to roles management
        ttk.Button(parent, text="🎭 Open Roles Management", 
                  command=lambda: self.app.show_module("roles_management")).pack(pady=10)
    
    def _add_role(self):
        """Add a new role"""
        messagebox.showinfo("Add Role", "Use the Roles Management module to add roles")
    
    def _setup_profiles_tab(self, parent):
        """Setup profiles management tab"""
        # Header
        header = ttk.Frame(parent)
        header.pack(fill="x", pady=10)
        
        ttk.Label(header, text="Workspace Profiles", font=("Segoe UI", 14, "bold")).pack(side="left")
        ttk.Button(header, text="🔄 Refresh", command=self._load_profiles).pack(side="right")
        
        # Profiles list
        list_frame = ttk.Frame(parent)
        list_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Treeview for profiles
        columns = ("name", "theme", "accent", "updated")
        self.profiles_tree = ttk.Treeview(list_frame, columns=columns, show="headings")
        
        self.profiles_tree.heading("name", text="Profile Name")
        self.profiles_tree.heading("theme", text="Theme")
        self.profiles_tree.heading("accent", text="Accent")
        self.profiles_tree.heading("updated", text="Updated")
        
        self.profiles_tree.column("name", width=200)
        self.profiles_tree.column("theme", width=100)
        self.profiles_tree.column("accent", width=100)
        self.profiles_tree.column("updated", width=150)
        
        self.profiles_tree.pack(side="left", fill="both", expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.profiles_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.profiles_tree.configure(yscrollcommand=scrollbar.set)
        
        # Action buttons
        btn_frame = ttk.Frame(parent)
        btn_frame.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(btn_frame, text="📝 Edit Profile", command=self._edit_profile).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="🗑️ Delete Profile", command=self._delete_profile).pack(side="left", padx=5)
        
        # Load profiles
        self._load_profiles()
    
    def _load_profiles(self):
        """Load profiles from database"""
        # Clear existing items
        for item in self.profiles_tree.get_children():
            self.profiles_tree.delete(item)
        
        # Load profiles for all users
        users_file = Path("data/users.json")
        if users_file.exists():
            with open(users_file, "r") as f:
                data = json.load(f)
            
            # Load profiles from workspace_profiles directory
            profiles_dir = Path("data/workspace_profiles")
            if profiles_dir.exists():
                for profile_file in profiles_dir.glob("*.json"):
                    try:
                        with open(profile_file, "r") as f:
                            profile_data = json.load(f)
                        self.profiles_tree.insert("", "end", values=(
                            profile_data.get("name", ""),
                            profile_data.get("theme", ""),
                            profile_data.get("accent_color", ""),
                            profile_data.get("updated_at", "")[:10] if profile_data.get("updated_at") else "N/A"
                        ))
                    except:
                        pass
    
    def _edit_profile(self):
        """Edit selected profile"""
        selected = self.profiles_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a profile to edit")
            return
        
        profile_name = self.profiles_tree.item(selected[0])["values"][0]
        messagebox.showinfo("Edit Profile", f"Edit profile: {profile_name} - to be implemented")
    
    def _delete_profile(self):
        """Delete selected profile"""
        selected = self.profiles_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a profile to delete")
            return
        
        profile_name = self.profiles_tree.item(selected[0])["values"][0]
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete profile '{profile_name}'?"):
            # Delete profile file
            profile_file = Path(f"data/workspace_profiles/{profile_name}.json")
            if profile_file.exists():
                profile_file.unlink()
                self._load_profiles()
                messagebox.showinfo("Success", f"Profile '{profile_name}' deleted successfully")
            else:
                messagebox.showerror("Error", "Profile file not found")
    
    def _setup_modules_redirect_tab(self, parent):
        """Setup modules management tab"""
        from ui.roles_management import RolesManagement
        # Embed RolesManagement UI without its header
        roles_ui = RolesManagement(parent, self.app, hide_header=True)
        roles_ui.pack(fill="both", expand=True)


# Made with Bob
