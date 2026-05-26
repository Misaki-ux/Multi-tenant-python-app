"""
User authentication and profile management system
Handles user registration, login, and profile operations
"""

import os
import json
import bcrypt
from pathlib import Path
from typing import Optional, List, Dict, Set


# Role definitions with hierarchy (higher number = more permissions)
ROLES = {
    "guest": 0,
    "analyst": 1,
    "moderator": 2,
    "admin": 3
}

# Tool permissions by role
ROLE_PERMISSIONS = {
    "guest": [
        "converter",
        "notes",
        "clipboard_manager",
        "universal_search"
    ],
    "analyst": [
        "converter",
        "notes",
        "clipboard_manager",
        "file_hash",
        "network_tools",
        "system_monitor",
        "file_explorer",
        "image_resizer",
        "universal_search",
        "homeflix"
    ],
    "moderator": [
        "converter",
        "notes",
        "clipboard_manager",
        "file_hash",
        "network_tools",
        "system_monitor",
        "file_explorer",
        "task_manager",
        "shortcut_launcher",
        "image_resizer",
        "script_runner",
        "file_compressor",
        "ocr_extractor",
        "audit_viewer",
        "universal_search",
        "homeflix"
    ],
    "admin": [
        # Admin has access to all tools
        "password_manager",
        "converter",
        "cleaner",
        "notes",
        "file_hash",
        "network_tools",
        "task_manager",
        "shortcut_launcher",
        "file_encryption",
        "ocr_extractor",
        "clipboard_manager",
        "system_monitor",
        "backup_manager",
        "social_downloader",
        "image_resizer",
        "file_explorer",
        "script_runner",
        "file_compressor",
        "file_shredder",
        "audit_viewer",
        "startup_optimizer",
        "universal_search",
        "driver_updater",
        "gaming_toolbox",
        "security_center",
        "dev_toolbox",
        "automation_builder",
        "floating_widgets",
        "plugin_marketplace",
        "macro_system",
        "scenes",
        "secure_vbox",
        "homeflix"
    ]
}

# Special permissions beyond tool access
SPECIAL_PERMISSIONS = {
    "admin": [
        "manage_users",
        "manage_roles",
        "view_audit_logs",
        "system_settings",
        "delete_any_data"
    ],
    "moderator": [
        "view_audit_logs",
        "manage_tasks"
    ],
    "analyst": [
        "export_data"
    ],
    "guest": []
}


class AuthManager:
    """Manages user authentication and profiles"""
    
    def __init__(self):
        """Initialize authentication manager"""
        self.users_file = Path("data") / "users.json"
        self.users_file.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_users_file()
    
    def _ensure_users_file(self):
        """Create users file if it doesn't exist"""
        if not self.users_file.exists():
            self.users_file.write_text(json.dumps({"users": []}, indent=2))
    
    def _load_users(self) -> Dict:
        """Load users data from file"""
        try:
            return json.loads(self.users_file.read_text())
        except Exception:
            return {"users": []}
    
    def _save_users(self, data: Dict) -> bool:
        """Save users data to file"""
        try:
            self.users_file.write_text(json.dumps(data, indent=2))
            return True
        except Exception as e:
            print(f"Error saving users: {e}")
            return False
    
    def hash_password(self, password: str) -> str:
        """
        Hash password using bcrypt
        
        Args:
            password: Plain text password
            
        Returns:
            Hashed password string
        """
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode(), salt)
        return hashed.decode()
    
    def verify_password(self, password: str, hashed: str) -> bool:
        """
        Verify password against hash
        
        Args:
            password: Plain text password
            hashed: Hashed password
            
        Returns:
            True if password matches
        """
        try:
            return bcrypt.checkpw(password.encode(), hashed.encode())
        except Exception:
            return False
    
    def register_user(self, username: str, password: str, 
                     full_name: str = "", email: str = "", role: str = "guest") -> tuple:
        """
        Register a new user
        
        Args:
            username: Unique username
            password: Master password
            full_name: User's full name (optional)
            email: User's email (optional)
            role: User role (default: guest)
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        # Validate username
        if not username or len(username) < 3:
            return False, "Username must be at least 3 characters"
        
        if not username.isalnum():
            return False, "Username must contain only letters and numbers"
        
        # Validate password
        if not password or len(password) < 6:
            return False, "Password must be at least 6 characters"
        
        # Validate role
        if role not in ROLES:
            return False, f"Invalid role. Must be one of: {list(ROLES.keys())}"
        
        # Check if user exists
        data = self._load_users()
        if any(u["username"].lower() == username.lower() for u in data["users"]):
            return False, "Username already exists"
        
        # Create user
        user = {
            "username": username,
            "password_hash": self.hash_password(password),
            "full_name": full_name,
            "email": email,
            "role": role,
            "created_at": self._get_timestamp(),
            "last_login": None,
            "preferences": {
                "theme": "dark",
                "accent_color": "blue",
                "auto_lock_minutes": 15
            }
        }
        
        data["users"].append(user)
        
        if self._save_users(data):
            # Create user data directory
            user_dir = Path("data") / username
            user_dir.mkdir(parents=True, exist_ok=True)
            return True, "User registered successfully"
        else:
            return False, "Failed to save user data"
    
    def authenticate(self, username: str, password: str) -> tuple:
        """
        Authenticate user credentials
        
        Args:
            username: Username
            password: Password
            
        Returns:
            Tuple of (success: bool, message: str, user_data: dict or None)
        """
        data = self._load_users()
        
        # Find user
        user = None
        for u in data["users"]:
            if u["username"].lower() == username.lower():
                user = u
                break
        
        if not user:
            return False, "Invalid username or password", None
        
        # Verify password
        if not self.verify_password(password, user["password_hash"]):
            return False, "Invalid username or password", None
        
        # Update last login
        user["last_login"] = self._get_timestamp()
        self._save_users(data)
        
        # Return user data without password hash
        user_data = {k: v for k, v in user.items() if k != "password_hash"}
        return True, "Login successful", user_data
    
    def get_user(self, username: str) -> Optional[Dict]:
        """
        Get user data by username
        
        Args:
            username: Username to lookup
            
        Returns:
            User data dict or None
        """
        data = self._load_users()
        for user in data["users"]:
            if user["username"].lower() == username.lower():
                return {k: v for k, v in user.items() if k != "password_hash"}
        return None
    
    def update_password(self, username: str, new_password: str) -> bool:
        """
        Update user password
        
        Args:
            username: Username
            new_password: New password
            
        Returns:
            True if successful
        """
        data = self._load_users()
        
        for user in data["users"]:
            if user["username"].lower() == username.lower():
                user["password_hash"] = self.hash_password(new_password)
                return self._save_users(data)
        
        return False
    
    def update_user_preferences(self, username: str, preferences: Dict) -> bool:
        """
        Update user preferences
        
        Args:
            username: Username
            preferences: Preferences dictionary
            
        Returns:
            True if successful
        """
        data = self._load_users()
        
        for user in data["users"]:
            if user["username"].lower() == username.lower():
                user["preferences"].update(preferences)
                return self._save_users(data)
        
        return False
    
    def change_password(self, username: str, old_password: str, 
                       new_password: str) -> tuple:
        """
        Change user password
        
        Args:
            username: Username
            old_password: Current password
            new_password: New password
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        if len(new_password) < 6:
            return False, "New password must be at least 6 characters"
        
        data = self._load_users()
        
        for user in data["users"]:
            if user["username"].lower() == username.lower():
                # Verify old password
                if not self.verify_password(old_password, user["password_hash"]):
                    return False, "Current password is incorrect"
                
                # Update password
                user["password_hash"] = self.hash_password(new_password)
                if self._save_users(data):
                    return True, "Password changed successfully"
                else:
                    return False, "Failed to save new password"
        
        return False, "User not found"
    
    def delete_user(self, username: str, password: str) -> tuple:
        """
        Delete user account
        
        Args:
            username: Username to delete
            password: Password for confirmation
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        data = self._load_users()
        
        for i, user in enumerate(data["users"]):
            if user["username"].lower() == username.lower():
                # Verify password
                if not self.verify_password(password, user["password_hash"]):
                    return False, "Password is incorrect"
                
                # Remove user
                data["users"].pop(i)
                
                if self._save_users(data):
                    # Delete user data directory
                    import shutil
                    user_dir = Path("data") / username
                    if user_dir.exists():
                        try:
                            shutil.rmtree(user_dir)
                        except Exception as e:
                            print(f"Warning: Could not delete user directory: {e}")
                    
                    return True, "User deleted successfully"
                else:
                    return False, "Failed to delete user"
        
        return False, "User not found"
    
    def list_users(self) -> List[str]:
        """
        Get list of all usernames
        
        Returns:
            List of usernames
        """
        data = self._load_users()
        return [u["username"] for u in data["users"]]
    
    def user_exists(self, username: str) -> bool:
        """Check if username exists"""
        return username.lower() in [u.lower() for u in self.list_users()]
    
    def _get_timestamp(self) -> str:
        """Get current timestamp as ISO string"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def get_user_initials(self, username: str) -> str:
        """
        Get user initials for avatar
        
        Args:
            username: Username
            
        Returns:
            2-character initials
        """
        user = self.get_user(username)
        if user and user.get("full_name"):
            parts = user["full_name"].split()
            if len(parts) >= 2:
                return (parts[0][0] + parts[-1][0]).upper()
            elif len(parts) == 1:
                return parts[0][:2].upper()
        
        return username[:2].upper()
    
    def get_user_role(self, username: str) -> str:
        """
        Get user's role
        
        Args:
            username: Username
            
        Returns:
            Role name (default: guest)
        """
        user = self.get_user(username)
        role = user.get("role", "guest") if user else "guest"
        
        # If user has no role, set default role and save
        if user and "role" not in user:
            self._ensure_user_has_role(username)
            return "guest"
        
        return role
    
    def _ensure_user_has_role(self, username: str):
        """Ensure user has a role assigned (for backward compatibility)"""
        data = self._load_users()
        
        for user in data["users"]:
            if user["username"].lower() == username.lower():
                if "role" not in user:
                    # Assign admin role to existing users so they can see all modules
                    user["role"] = "admin"
                    self._save_users(data)
                break
    
    def set_user_role(self, admin_username: str, target_username: str, 
                     new_role: str, admin_password: str) -> tuple:
        """
        Set user's role (requires admin privileges)
        
        Args:
            admin_username: Username of admin performing action
            target_username: Username to change role for
            new_role: New role to assign
            admin_password: Admin password for verification
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        # Verify admin has permission
        admin_role = self.get_user_role(admin_username)
        if admin_role != "admin":
            return False, "Only admins can change roles"
        
        # Verify admin password
        admin_user = self.get_user(admin_username)
        if not admin_user:
            return False, "Admin user not found"
        
        data = self._load_users()
        admin_data = None
        for u in data["users"]:
            if u["username"].lower() == admin_username.lower():
                admin_data = u
                break
        
        if not admin_data or not self.verify_password(admin_password, admin_data["password_hash"]):
            return False, "Invalid admin password"
        
        # Validate new role
        if new_role not in ROLES:
            return False, f"Invalid role. Must be one of: {list(ROLES.keys())}"
        
        # Update target user role
        for user in data["users"]:
            if user["username"].lower() == target_username.lower():
                user["role"] = new_role
                if self._save_users(data):
                    return True, f"Role updated to {new_role}"
                else:
                    return False, "Failed to save role change"
        
        return False, "Target user not found"
    
    def has_tool_permission(self, username: str, tool_name: str) -> bool:
        """
        Check if user has permission to access a tool
        
        Args:
            username: Username
            tool_name: Name of the tool/module
            
        Returns:
            True if user has permission
        """
        role = self.get_user_role(username)
        allowed_tools = ROLE_PERMISSIONS.get(role, [])
        return tool_name in allowed_tools
    
    def has_special_permission(self, username: str, permission: str) -> bool:
        """
        Check if user has a special permission
        
        Args:
            username: Username
            permission: Special permission name
            
        Returns:
            True if user has permission
        """
        role = self.get_user_role(username)
        special_perms = SPECIAL_PERMISSIONS.get(role, [])
        return permission in special_perms
    
    def get_allowed_tools(self, username: str) -> List[str]:
        """
        Get list of tools user can access
        
        Args:
            username: Username
            
        Returns:
            List of tool names
        """
        role = self.get_user_role(username)
        return ROLE_PERMISSIONS.get(role, []).copy()
    
    def get_all_users_with_roles(self) -> List[Dict]:
        """
        Get all users with their roles
        
        Returns:
            List of user dictionaries with role info
        """
        data = self._load_users()
        users = []
        for user in data["users"]:
            user_info = {
                "username": user["username"],
                "full_name": user.get("full_name", ""),
                "email": user.get("email", ""),
                "role": user.get("role", "guest"),
                "created_at": user.get("created_at", ""),
                "last_login": user.get("last_login", None)
            }
            users.append(user_info)
        return users

# Made with Bob
