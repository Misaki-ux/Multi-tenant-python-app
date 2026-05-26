"""
Application settings and configuration management
"""

import json
from pathlib import Path
from typing import Dict, Any


class Settings:
    """Manages application-wide and user-specific settings"""
    
    # Default application settings
    DEFAULT_SETTINGS = {
        "app_name": "Multi-Tenant Toolkit",
        "version": "1.0.0",
        "window_width": 1200,
        "window_height": 800,
        "min_width": 900,
        "min_height": 600,
        "auto_lock_enabled": True,
        "auto_lock_minutes": 15,
        "clipboard_clear_seconds": 30,
        "theme": "dark",
        "accent_colors": {
            "blue": "#2196F3",
            "purple": "#9C27B0",
            "green": "#4CAF50",
            "orange": "#FF9800",
            "red": "#F44336"
        },
        "default_accent": "blue"
    }
    
    # Theme configurations
    THEMES = {
        "dark": {
            "bg": "#1e1e1e",
            "fg": "#ffffff",
            "card_bg": "#2d2d2d",
            "card_hover": "#3d3d3d",
            "border": "#404040",
            "accent": "#2196F3",
            "success": "#4CAF50",
            "warning": "#FF9800",
            "error": "#F44336",
            "text_secondary": "#b0b0b0"
        },
        "light": {
            "bg": "#f5f5f5",
            "fg": "#000000",
            "card_bg": "#ffffff",
            "card_hover": "#e8e8e8",
            "border": "#d0d0d0",
            "accent": "#2196F3",
            "success": "#4CAF50",
            "warning": "#FF9800",
            "error": "#F44336",
            "text_secondary": "#666666"
        }
    }
    
    def __init__(self):
        """Initialize settings manager"""
        self.settings_file = Path("data") / "app_settings.json"
        self.settings_file.parent.mkdir(parents=True, exist_ok=True)
        self.settings = self._load_settings()
    
    def _load_settings(self) -> Dict:
        """Load settings from file or create with defaults"""
        if self.settings_file.exists():
            try:
                data = json.loads(self.settings_file.read_text())
                # Merge with defaults to ensure all keys exist
                merged = self.DEFAULT_SETTINGS.copy()
                merged.update(data)
                return merged
            except Exception as e:
                print(f"Error loading settings: {e}")
                return self.DEFAULT_SETTINGS.copy()
        else:
            self._save_settings(self.DEFAULT_SETTINGS)
            return self.DEFAULT_SETTINGS.copy()
    
    def _save_settings(self, data: Dict) -> bool:
        """Save settings to file"""
        try:
            self.settings_file.write_text(json.dumps(data, indent=2))
            return True
        except Exception as e:
            print(f"Error saving settings: {e}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get setting value
        
        Args:
            key: Setting key
            default: Default value if key not found
            
        Returns:
            Setting value
        """
        return self.settings.get(key, default)
    
    def set(self, key: str, value: Any) -> bool:
        """
        Set setting value
        
        Args:
            key: Setting key
            value: Setting value
            
        Returns:
            True if successful
        """
        self.settings[key] = value
        return self._save_settings(self.settings)
    
    def update(self, updates: Dict) -> bool:
        """
        Update multiple settings
        
        Args:
            updates: Dictionary of settings to update
            
        Returns:
            True if successful
        """
        self.settings.update(updates)
        return self._save_settings(self.settings)
    
    def get_theme_colors(self, theme_name: str | None = None) -> Dict:
        """
        Get color scheme for theme
        
        Args:
            theme_name: Theme name (dark/light), uses current if None
            
        Returns:
            Dictionary of color values
        """
        if theme_name is None:
            theme_name = str(self.settings.get("theme", "dark"))
        
        theme_data = self.THEMES.get(str(theme_name), self.THEMES["dark"])
        colors = theme_data.copy() if theme_data else self.THEMES["dark"].copy()
        
        # Apply accent color
        accent_name = self.settings.get("default_accent", "blue")
        accent_colors = self.settings.get("accent_colors", {})
        if accent_name in accent_colors:
            colors["accent"] = accent_colors[accent_name]
        
        return colors
    
    def get_accent_color(self, accent_name: str | None = None) -> str:
        """
        Get accent color hex value
        
        Args:
            accent_name: Accent color name, uses current if None
            
        Returns:
            Hex color string
        """
        if accent_name is None:
            accent_name = str(self.settings.get("default_accent", "blue"))
        
        accent_colors = self.settings.get("accent_colors", {})
        return accent_colors.get(accent_name, "#2196F3")
    
    def reset_to_defaults(self) -> bool:
        """Reset all settings to defaults"""
        self.settings = self.DEFAULT_SETTINGS.copy()
        return self._save_settings(self.settings)


class UserSettings:
    """Manages user-specific settings"""
    
    def __init__(self, username: str):
        """
        Initialize user settings
        
        Args:
            username: Username for settings scope
        """
        self.username = username
        self.settings_file = Path("data") / username / "user_settings.json"
        self.settings_file.parent.mkdir(parents=True, exist_ok=True)
        self.settings = self._load_settings()
    
    def _load_settings(self) -> Dict:
        """Load user settings from file"""
        if self.settings_file.exists():
            try:
                return json.loads(self.settings_file.read_text())
            except Exception:
                return {}
        return {}
    
    def _save_settings(self) -> bool:
        """Save user settings to file"""
        try:
            self.settings_file.write_text(json.dumps(self.settings, indent=2))
            return True
        except Exception as e:
            print(f"Error saving user settings: {e}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get user setting value"""
        return self.settings.get(key, default)
    
    def set(self, key: str, value: Any) -> bool:
        """Set user setting value"""
        self.settings[key] = value
        return self._save_settings()
    
    def update(self, updates: Dict) -> bool:
        """Update multiple user settings"""
        self.settings.update(updates)
        return self._save_settings()
    
    def delete(self, key: str) -> bool:
        """Delete a user setting"""
        if key in self.settings:
            del self.settings[key]
            return self._save_settings()
        return False
    
    def clear(self) -> bool:
        """Clear all user settings"""
        self.settings = {}
        return self._save_settings()


# Conversion rate tables for offline currency converter
CURRENCY_RATES = {
    "USD": 1.0,
    "EUR": 0.92,
    "GBP": 0.79,
    "JPY": 149.50,
    "CNY": 7.24,
    "INR": 83.12,
    "CAD": 1.36,
    "AUD": 1.53,
    "CHF": 0.88,
    "MXN": 17.08,
    "BRL": 4.97,
    "RUB": 92.50,
    "KRW": 1319.50,
    "TRY": 32.15,
    "ZAR": 18.65
}

# Unit conversion factors (to base unit)
UNIT_CONVERSIONS = {
    "length": {
        "meter": 1.0,
        "kilometer": 1000.0,
        "centimeter": 0.01,
        "millimeter": 0.001,
        "mile": 1609.34,
        "yard": 0.9144,
        "foot": 0.3048,
        "inch": 0.0254
    },
    "weight": {
        "kilogram": 1.0,
        "gram": 0.001,
        "milligram": 0.000001,
        "ton": 1000.0,
        "pound": 0.453592,
        "ounce": 0.0283495
    },
    "temperature": {
        # Special handling required
        "celsius": "base",
        "fahrenheit": "formula",
        "kelvin": "formula"
    },
    "area": {
        "square_meter": 1.0,
        "square_kilometer": 1000000.0,
        "square_centimeter": 0.0001,
        "square_mile": 2589988.11,
        "square_yard": 0.836127,
        "square_foot": 0.092903,
        "acre": 4046.86,
        "hectare": 10000.0
    },
    "volume": {
        "liter": 1.0,
        "milliliter": 0.001,
        "cubic_meter": 1000.0,
        "gallon": 3.78541,
        "quart": 0.946353,
        "pint": 0.473176,
        "cup": 0.236588,
        "fluid_ounce": 0.0295735
    },
    "speed": {
        "meter_per_second": 1.0,
        "kilometer_per_hour": 0.277778,
        "mile_per_hour": 0.44704,
        "knot": 0.514444,
        "foot_per_second": 0.3048
    },
    "data": {
        "byte": 1.0,
        "kilobyte": 1024.0,
        "megabyte": 1048576.0,
        "gigabyte": 1073741824.0,
        "terabyte": 1099511627776.0,
        "petabyte": 1125899906842624.0
    }
}

# Made with Bob
