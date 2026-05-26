"""
Workspace Profiles Manager
Allows users to save/load full app environments including theme, shortcuts, API keys, vaults, layouts, etc.
"""

import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime


class WorkspaceProfile:
    """Represents a complete workspace profile"""
    
    def __init__(self, name: str, profile_data: Dict = None):
        self.name = name
        self.created_at = profile_data.get("created_at", datetime.now().isoformat()) if profile_data else datetime.now().isoformat()
        self.updated_at = profile_data.get("updated_at", datetime.now().isoformat()) if profile_data else datetime.now().isoformat()
        
        # Profile components
        self.theme = profile_data.get("theme", "dark") if profile_data else "dark"
        self.accent_color = profile_data.get("accent_color", "blue") if profile_data else "blue"
        self.shortcuts = profile_data.get("shortcuts", []) if profile_data else []
        self.api_keys = profile_data.get("api_keys", {}) if profile_data else {}
        self.vault_references = profile_data.get("vault_references", []) if profile_data else []
        self.layout_config = profile_data.get("layout_config", {}) if profile_data else {}
        self.script_references = profile_data.get("script_references", []) if profile_data else []
        self.notes_references = profile_data.get("notes_references", []) if profile_data else []
        self.custom_settings = profile_data.get("custom_settings", {}) if profile_data else {}
    
    def to_dict(self) -> Dict:
        """Convert profile to dictionary"""
        return {
            "name": self.name,
            "created_at": self.created_at,
            "updated_at": datetime.now().isoformat(),
            "theme": self.theme,
            "accent_color": self.accent_color,
            "shortcuts": self.shortcuts,
            "api_keys": self.api_keys,
            "vault_references": self.vault_references,
            "layout_config": self.layout_config,
            "script_references": self.script_references,
            "notes_references": self.notes_references,
            "custom_settings": self.custom_settings
        }


class WorkspaceProfileManager:
    """Manages workspace profiles for users"""
    
    def __init__(self, username: str):
        self.username = username
        self.profiles_dir = Path("data") / username / "workspace_profiles"
        self.profiles_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_profile_path(self, profile_name: str) -> Path:
        """Get path to profile file"""
        return self.profiles_dir / f"{profile_name}.json"
    
    def create_profile(self, name: str, current_settings: Dict) -> tuple:
        """
        Create a new workspace profile from current settings
        
        Args:
            name: Profile name
            current_settings: Dictionary of current app settings
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        if not name or len(name) < 3:
            return False, "Profile name must be at least 3 characters"
        
        # Check if profile already exists
        if self._get_profile_path(name).exists():
            return False, "Profile with this name already exists"
        
        # Create profile
        profile = WorkspaceProfile(name, current_settings)
        
        try:
            with open(self._get_profile_path(name), 'w') as f:
                json.dump(profile.to_dict(), f, indent=2)
            return True, f"Profile '{name}' created successfully"
        except Exception as e:
            return False, f"Failed to create profile: {str(e)}"
    
    def load_profile(self, name: str) -> Optional[WorkspaceProfile]:
        """
        Load a workspace profile
        
        Args:
            name: Profile name
            
        Returns:
            WorkspaceProfile object or None
        """
        profile_path = self._get_profile_path(name)
        
        if not profile_path.exists():
            return None
        
        try:
            with open(profile_path, 'r') as f:
                data = json.load(f)
            return WorkspaceProfile(name, data)
        except Exception as e:
            print(f"Error loading profile: {e}")
            return None
    
    def update_profile(self, name: str, current_settings: Dict) -> tuple:
        """
        Update an existing profile with current settings
        
        Args:
            name: Profile name
            current_settings: Dictionary of current app settings
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        profile_path = self._get_profile_path(name)
        
        if not profile_path.exists():
            return False, "Profile not found"
        
        try:
            # Load existing profile
            with open(profile_path, 'r') as f:
                existing_data = json.load(f)
            
            # Update with new settings
            existing_data.update(current_settings)
            existing_data["updated_at"] = datetime.now().isoformat()
            
            # Save
            with open(profile_path, 'w') as f:
                json.dump(existing_data, f, indent=2)
            
            return True, f"Profile '{name}' updated successfully"
        except Exception as e:
            return False, f"Failed to update profile: {str(e)}"
    
    def delete_profile(self, name: str) -> tuple:
        """
        Delete a workspace profile
        
        Args:
            name: Profile name
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        profile_path = self._get_profile_path(name)
        
        if not profile_path.exists():
            return False, "Profile not found"
        
        try:
            profile_path.unlink()
            return True, f"Profile '{name}' deleted successfully"
        except Exception as e:
            return False, f"Failed to delete profile: {str(e)}"
    
    def list_profiles(self) -> List[Dict]:
        """
        List all workspace profiles
        
        Returns:
            List of profile info dictionaries
        """
        profiles = []
        
        for profile_file in self.profiles_dir.glob("*.json"):
            try:
                with open(profile_file, 'r') as f:
                    data = json.load(f)
                
                profiles.append({
                    "name": data.get("name", profile_file.stem),
                    "created_at": data.get("created_at", ""),
                    "updated_at": data.get("updated_at", ""),
                    "theme": data.get("theme", "dark"),
                    "accent_color": data.get("accent_color", "blue")
                })
            except Exception as e:
                print(f"Error reading profile {profile_file}: {e}")
        
        return sorted(profiles, key=lambda x: x.get("updated_at", ""), reverse=True)
    
    def export_profile(self, name: str, export_path: str) -> tuple:
        """
        Export a profile to a file
        
        Args:
            name: Profile name
            export_path: Path to export file
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        profile = self.load_profile(name)
        
        if not profile:
            return False, "Profile not found"
        
        try:
            export_file = Path(export_path)
            export_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(export_file, 'w') as f:
                json.dump(profile.to_dict(), f, indent=2)
            
            return True, f"Profile exported to {export_path}"
        except Exception as e:
            return False, f"Failed to export profile: {str(e)}"
    
    def import_profile(self, import_path: str, new_name: str = None) -> tuple:
        """
        Import a profile from a file
        
        Args:
            import_path: Path to import file
            new_name: New name for imported profile (optional)
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            import_file = Path(import_path)
            
            if not import_file.exists():
                return False, "Import file not found"
            
            with open(import_file, 'r') as f:
                data = json.load(f)
            
            # Use provided name or original name
            profile_name = new_name or data.get("name", "imported_profile")
            
            # Check if profile already exists
            if self._get_profile_path(profile_name).exists():
                return False, "Profile with this name already exists"
            
            # Create profile
            with open(self._get_profile_path(profile_name), 'w') as f:
                json.dump(data, f, indent=2)
            
            return True, f"Profile imported as '{profile_name}'"
        except Exception as e:
            return False, f"Failed to import profile: {str(e)}"
    
    def apply_profile(self, name: str, app_settings_manager) -> tuple:
        """
        Apply a profile to the current application state
        
        Args:
            name: Profile name
            app_settings_manager: Application settings manager object
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        profile = self.load_profile(name)
        
        if not profile:
            return False, "Profile not found"
        
        try:
            # Apply theme
            app_settings_manager.set("theme", profile.theme)
            
            # Apply accent color
            app_settings_manager.set("default_accent", profile.accent_color)
            
            # Apply custom settings
            for key, value in profile.custom_settings.items():
                app_settings_manager.set(key, value)
            
            return True, f"Profile '{name}' applied successfully"
        except Exception as e:
            return False, f"Failed to apply profile: {str(e)}"


# Made with Bob
