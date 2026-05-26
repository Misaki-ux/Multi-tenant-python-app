"""
Translation System
Supports EN/FR language switching for the application
"""

TRANSLATIONS = {
    "EN": {
        # Dashboard
        "welcome_back": "Welcome back",
        "settings": "Settings",
        "accent": "Accent",
        "theme": "Theme",
        "logout": "Logout",
        
        # Common
        "back": "Back",
        "save": "Save",
        "cancel": "Cancel",
        "delete": "Delete",
        "edit": "Edit",
        "confirm": "Confirm",
        "success": "Success",
        "error": "Error",
        "warning": "Warning",
        
        # Settings
        "appearance": "Appearance",
        "language": "Language",
        "display": "Display",
        "quick_profiles": "Quick Profiles",
        "save_settings": "Save Settings",
        "reset_defaults": "Reset to Defaults",
        "settings_saved": "Settings have been saved successfully!",
        "settings_reset": "Settings have been reset to defaults. Click Save to apply.",
        
        # Module names
        "password_manager": "Password Manager",
        "converter": "Universal Converter",
        "cleaner": "System Cleaner",
        "notes": "Notes & Snippets",
        "file_hash": "Hash Checker",
        "network_tools": "Network Tools",
        "task_manager": "Task Manager",
        "shortcut_launcher": "Quick Launch",
        "file_encryption": "File Encryption",
        "ocr_extractor": "OCR Extractor",
        "clipboard_manager": "Clipboard",
        "system_monitor": "System Monitor",
        "backup_manager": "Backup & Restore",
        "social_downloader": "Social Downloader",
        "image_resizer": "Image Resizer",
        "file_explorer": "Space Analyzer",
        "script_runner": "Script Runner",
        "file_compressor": "File Compressor",
        "file_shredder": "File Shredder",
        "audit_viewer": "Audit Logs",
        "startup_optimizer": "Startup Optimizer",
        "universal_search": "Universal Search",
        "driver_updater": "Driver Updater",
        "gaming_toolbox": "Gaming Toolbox",
        "security_center": "Security Center",
        "dev_toolbox": "Dev Toolbox",
        "automation_builder": "Automation Builder",
        "floating_widgets": "Floating Widgets",
        "plugin_marketplace": "Plugin Marketplace",
        "macro_system": "Macro System",
        "scenes": "Scenes",
        "secure_vbox": "Secure VBox",
    },
    "FR": {
        # Dashboard
        "welcome_back": "Bon retour",
        "settings": "Paramètres",
        "accent": "Accent",
        "theme": "Thème",
        "logout": "Déconnexion",
        
        # Common
        "back": "Retour",
        "save": "Enregistrer",
        "cancel": "Annuler",
        "delete": "Supprimer",
        "edit": "Modifier",
        "confirm": "Confirmer",
        "success": "Succès",
        "error": "Erreur",
        "warning": "Avertissement",
        
        # Settings
        "appearance": "Apparence",
        "language": "Langue",
        "display": "Affichage",
        "quick_profiles": "Profils Rapides",
        "save_settings": "Enregistrer les Paramètres",
        "reset_defaults": "Réinitialiser par Défaut",
        "settings_saved": "Les paramètres ont été enregistrés avec succès!",
        "settings_reset": "Les paramètres ont été réinitialisés par défaut. Cliquez sur Enregistrer pour appliquer.",
        
        # Module names
        "password_manager": "Gestionnaire de Mots de Passe",
        "converter": "Convertisseur Universel",
        "cleaner": "Nettoyeur Système",
        "notes": "Notes & Extraits",
        "file_hash": "Vérificateur de Hachage",
        "network_tools": "Outils Réseau",
        "task_manager": "Gestionnaire de Tâches",
        "shortcut_launcher": "Lancement Rapide",
        "file_encryption": "Chiffrement de Fichiers",
        "ocr_extractor": "Extracteur OCR",
        "clipboard_manager": "Presse-papiers",
        "system_monitor": "Moniteur Système",
        "backup_manager": "Sauvegarde & Restauration",
        "social_downloader": "Téléchargeur Social",
        "image_resizer": "Redimensionneur d'Image",
        "file_explorer": "Analyseur d'Espace",
        "script_runner": "Exécuteur de Script",
        "file_compressor": "Compresseur de Fichiers",
        "file_shredder": "Destructeur de Fichiers",
        "audit_viewer": "Journaux d'Audit",
        "startup_optimizer": "Optimiseur de Démarrage",
        "universal_search": "Recherche Universelle",
        "driver_updater": "Mise à jour de Pilotes",
        "gaming_toolbox": "Boîte à Outils Gaming",
        "security_center": "Centre de Sécurité",
        "dev_toolbox": "Boîte à Outils Dev",
        "automation_builder": "Constructeur d'Automatisation",
        "floating_widgets": "Widgets Flottants",
        "plugin_marketplace": "Marketplace de Plugins",
        "macro_system": "Système de Macros",
        "scenes": "Scènes",
        "secure_vbox": "Boîte Virtuelle Sécurisée",
    }
}


class TranslationManager:
    """Manages application translations"""
    
    def __init__(self):
        self.current_language = "EN"
    
    def set_language(self, language: str):
        """Set current language"""
        if language in TRANSLATIONS:
            self.current_language = language
    
    def get(self, key: str, default: str = None) -> str:
        """
        Get translation for a key
        
        Args:
            key: Translation key
            default: Default value if key not found
            
        Returns:
            Translated text
        """
        lang_dict = TRANSLATIONS.get(self.current_language, {})
        return lang_dict.get(key, default or key)
    
    def t(self, key: str, default: str = None) -> str:
        """Shorthand for get"""
        return self.get(key, default)


# Global translation manager instance
translation_manager = TranslationManager()


# Made with Bob
