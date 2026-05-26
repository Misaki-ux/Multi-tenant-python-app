"""
Multi-Tenant Desktop Toolkit - Main Application Entry Point
A comprehensive offline desktop application with multiple utility tools
"""

import tkinter as tk
from tkinter import ttk, messagebox, font
import sv_ttk
from pathlib import Path
import sys

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from core.auth import AuthManager
from core.settings import Settings
from core.audit_logs import AuditLogManager
from core.translations import translation_manager
from ui.login import LoginScreen
from ui.profile_selection import ProfileSelection
from ui.settings_screen import SettingsScreen


class ToolkitApp:
    """Main application controller with modern typography and theming"""
    
    def __init__(self):
        """Initialize the application"""
        self.root = tk.Tk()
        self.root.title("Multi-Tenant Toolkit")
        
        # Initialize managers
        self.auth_manager = AuthManager()
        self.settings = Settings()
        self.audit_logger = AuditLogManager()
        
        # Configure window
        self._configure_window()
        
        # Configure global typography
        self._configure_typography()
        
        # Current user and session
        self.current_user = None
        self.current_page = None
        self.vault = None
        self.last_activity = None
        self.lock_timer = None
        
        # Container for pages
        self.container = ttk.Frame(self.root)
        self.container.pack(fill="both", expand=True)
        
        # Apply theme and colors
        self._apply_theme()
        self._apply_accent_colors()
        
        # Show login screen
        self.show_login()
        
        # Bind close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def _configure_window(self):
        """Configure main window properties"""
        # Use smaller default size for 1366x768 compatibility
        width = 1366
        height = 768
        min_width = 900
        min_height = 600
        
        # Center window on screen with offset for taskbar (Windows 11)
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        # Add larger offset to prevent being cut off by taskbar (Windows 11)
        y = max(10, y - 100)
        
        # Allow window resizing
        self.root.resizable(True, True)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.root.minsize(min_width, min_height)
        
        # Set favicon from logo
        try:
            from PIL import Image, ImageTk
            from pathlib import Path
            logo_path = Path(__file__).parent / "assets" / "logo.png"
            if logo_path.exists():
                icon = Image.open(logo_path)
                icon = icon.resize((32, 32), Image.Resampling.LANCZOS)
                self.icon_photo = ImageTk.PhotoImage(icon)
                self.root.iconphoto(True, self.icon_photo)
        except Exception as e:
            print(f"Failed to load favicon: {e}")
        
        # Remove standard title bar for modern look
        self.root.overrideredirect(True)
        
        # Create custom titlebar
        self._create_titlebar()
        
        # Make window draggable
        self._make_draggable()
        
        # Make window resizable
        self._make_resizable()
        
        # Minimize to tray functionality
        self.root.protocol("WM_ICONIFY", self._minimize_to_tray)

    def _create_titlebar(self):
        """Create a custom draggable titlebar"""
        self.title_bar = tk.Frame(self.root, bg="#212121", height=35)
        self.title_bar.pack(fill="x", side="top")
        self.title_bar.pack_propagate(False)
        
        title_label = tk.Label(self.title_bar, text="🚀 SLEEKAI DESKTOP TOOLKIT", 
                              font=("Segoe UI", 9, "bold"), bg="#212121", fg="#ffffff")
        title_label.pack(side="left", padx=15)
        
        # Window controls
        minimize_btn = tk.Button(self.title_bar, text="─", font=("Segoe UI", 10), 
                                 bg="#212121", fg="white", bd=0, width=4, 
                                 activebackground="#3d3d3d", activeforeground="white",
                                 command=self._minimize_window)
        minimize_btn.pack(side="right", fill="y")
        
        close_btn = tk.Button(self.title_bar, text="✕", font=("Segoe UI", 10), 
                             bg="#212121", fg="white", bd=0, width=4, 
                             activebackground="#e81123", activeforeground="white",
                             command=self.on_closing)
        close_btn.pack(side="right", fill="y")
        
        # Bind dragging events
        self.title_bar.bind("<ButtonPress-1>", self._start_move)
        self.title_bar.bind("<B1-Motion>", self._do_move)
        title_label.bind("<ButtonPress-1>", self._start_move)
        title_label.bind("<B1-Motion>", self._do_move)
        
        # Bind resize events
        self.root.bind("<Configure>", self._on_window_resize)
        
    def _start_move(self, event):
        self._x = event.x
        self._y = event.y

    def _do_move(self, event):
        x = self.root.winfo_x() + event.x - self._x
        y = self.root.winfo_y() + event.y - self._y
        self.root.geometry(f"+{x}+{y}")
    
    def _make_draggable(self):
        """Make the window draggable by binding events to the title bar"""
        self.title_bar.bind("<ButtonPress-1>", self._start_move)
        self.title_bar.bind("<B1-Motion>", self._do_move)
    
    def _make_resizable(self):
        """Make the window resizable by binding events to window edges"""
        self.resize_edge = None
        self.resize_start_x = 0
        self.resize_start_y = 0
        self.resize_start_width = 0
        self.resize_start_height = 0
        
        # Create resize grip at bottom-right corner
        self.resize_grip = tk.Frame(self.root, bg="#212121", cursor="sizing", width=15, height=15)
        self.resize_grip.place(relx=1.0, rely=1.0, anchor="se")
        
        # Bind resize events
        self.resize_grip.bind("<ButtonPress-1>", self._start_resize)
        self.resize_grip.bind("<B1-Motion>", self._do_resize)
        
        # Also bind to root for edge detection
        self.root.bind("<ButtonPress-1>", self._check_edge_press)
        self.root.bind("<B1-Motion>", self._do_resize)
        self.root.bind("<ButtonRelease-1>", self._stop_resize)
    
    def _check_edge_press(self, event):
        """Check if mouse is near window edge for resizing"""
        x = event.x
        y = event.y
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        
        # Check if near right edge
        if x > width - 10:
            self.resize_edge = "right"
            self.resize_start_x = x
            self.resize_start_width = width
        # Check if near bottom edge
        elif y > height - 10:
            self.resize_edge = "bottom"
            self.resize_start_y = y
            self.resize_start_height = height
        # Check if near bottom-right corner
        elif x > width - 10 and y > height - 10:
            self.resize_edge = "corner"
            self.resize_start_x = x
            self.resize_start_y = y
            self.resize_start_width = width
            self.resize_start_height = height
        else:
            self.resize_edge = None
    
    def _start_resize(self, event):
        """Start resizing the window"""
        self.resize_edge = "corner"
        self.resize_start_x = event.x
        self.resize_start_y = event.y
        self.resize_start_width = self.root.winfo_width()
        self.resize_start_height = self.root.winfo_height()
    
    def _do_resize(self, event):
        """Resize the window based on drag"""
        if not self.resize_edge:
            return
        
        if self.resize_edge == "right":
            new_width = self.resize_start_width + (event.x - self.resize_start_x)
            if new_width >= 900:  # Minimum width
                self.root.geometry(f"{new_width}x{self.root.winfo_height()}")
        elif self.resize_edge == "bottom":
            new_height = self.resize_start_height + (event.y - self.resize_start_y)
            if new_height >= 600:  # Minimum height
                self.root.geometry(f"{self.root.winfo_width()}x{new_height}")
        elif self.resize_edge == "corner":
            new_width = self.resize_start_width + (event.x - self.resize_start_x)
            new_height = self.resize_start_height + (event.y - self.resize_start_y)
            if new_width >= 900 and new_height >= 600:
                self.root.geometry(f"{new_width}x{new_height}")
    
    def _stop_resize(self, event):
        """Stop resizing the window"""
        self.resize_edge = None
    
    def _minimize_window(self):
        """Minimize the window"""
        self.root.overrideredirect(False)
        self.root.iconify()
        self.root.overrideredirect(True)
    
    def _on_window_resize(self, event):
        """Handle window resize event to refresh dashboard grid if needed"""
        # Only handle events from the root window, not from child widgets
        if event.widget != self.root:
            return
            
        # Only refresh the dashboard if it's the current page and its widgets are still valid
        # Using a safer check to ensure widgets haven't been garbage collected
        from ui.dashboard import Dashboard
        if isinstance(self.current_page, Dashboard):
            try:
                if self.current_page and self.current_page.winfo_exists() and hasattr(self.current_page, 'scrollable_frame'):
                    if self.current_page.scrollable_frame.winfo_exists():
                        self.current_page._populate_tools()
            except (tk.TclError, AttributeError):
                pass
    
    def _configure_typography(self):
        """Configure global typography settings"""
        # Get default fonts
        default_font = font.nametofont("TkDefaultFont")
        text_font = font.nametofont("TkTextFont")
        fixed_font = font.nametofont("TkFixedFont")
        
        # Configure with modern fonts and sizes
        default_font.configure(family="Segoe UI", size=10)
        text_font.configure(family="Segoe UI", size=10)
        fixed_font.configure(family="Consolas", size=10)
        
        # Set custom fonts for different elements
        self.root.option_add("*Font", "{Segoe UI} 10")
        self.root.option_add("*TButton*Font", "{Segoe UI} 10")
        self.root.option_add("*TLabel*Font", "{Segoe UI} 10")
        self.root.option_add("*TEntry*Font", "{Segoe UI} 10")
    
    def _apply_theme(self):
        """Apply visual theme to application"""
        theme = self.settings.get("theme", "dark")
        try:
            sv_ttk.set_theme(theme)
        except Exception as e:
            print(f"Error applying theme: {e}")
    
    def _apply_accent_colors(self):
        """Apply accent colors to themed widgets"""
        try:
            # Get theme colors
            colors = self.settings.get_theme_colors()
            accent = colors.get("accent", "#2196F3")
            
            # Configure ttk styles with accent color
            style = ttk.Style()
            
            # Button accent
            style.configure("Accent.TButton", foreground=accent)
            style.map("Accent.TButton",
                     background=[("active", accent), ("pressed", accent)])
            
            # Progressbar accent
            style.configure("TProgressbar", troughcolor="gray", background=accent)
            
            # Notebook (tabs) accent
            style.configure("TNotebook.Tab", foreground=accent)
            style.map("TNotebook.Tab",
                     background=[("selected", accent)])
            
        except Exception as e:
            print(f"Error applying accent colors: {e}")
    
    def show_login(self):
        """Display login screen"""
        self._clear_container()
        login_screen = LoginScreen(self.container, self)
        login_screen.pack(fill="both", expand=True)
        self.current_page = login_screen
    
    def on_login_success(self, username: str, password: str):
        """
        Handle successful login
        
        Args:
            username: Logged in username
            password: User password (for vault encryption)
        """
        from core.vault import Vault
        from ui.dashboard import Dashboard
        
        self.current_user = username
        self.vault = Vault(username, password)
        
        # Log successful login
        self.audit_logger.log_event("login", username, success=True)
        
        # Reset activity timer
        self._reset_activity_timer()
        
        # Show profile selection screen
        self._clear_container()
        profile_selection = ProfileSelection(self.container, self)
        profile_selection.pack(fill="both", expand=True)
        self.current_page = profile_selection
        
        # Update window title
        self.root.title(f"Multi-Tenant Toolkit - {username}")
    
    def show_module(self, module_name: str):
        """
        Load and display a module
        
        Args:
            module_name: Name of module to load
        """
        self._reset_activity_timer()
        
        # Clear container first
        self._clear_container()
        
        # Import and instantiate module
        try:
            if module_name == "password_manager":
                from modules.password_manager import PasswordManager
                module = PasswordManager(self.container, self)
            elif module_name == "converter":
                from modules.converter import UniversalConverter
                module = UniversalConverter(self.container, self)
            elif module_name == "cleaner":
                from modules.cleaner import SystemCleaner
                module = SystemCleaner(self.container, self)
            elif module_name == "notes":
                from modules.notes import NotesManager
                module = NotesManager(self.container, self)
            elif module_name == "file_hash":
                from modules.file_hash import FileHashChecker
                module = FileHashChecker(self.container, self)
            elif module_name == "network_tools":
                from modules.network_tools import NetworkTools
                module = NetworkTools(self.container, self)
            elif module_name == "task_manager":
                from modules.task_manager import TaskManager
                module = TaskManager(self.container, self)
            elif module_name == "shortcut_launcher":
                from modules.shortcut_launcher import ShortcutLauncher
                module = ShortcutLauncher(self.container, self)
            elif module_name == "file_encryption":
                from modules.file_encryption import FileEncryption
                module = FileEncryption(self.container, self)
            elif module_name == "ocr_extractor":
                from modules.ocr_extractor import OCRExtractor
                module = OCRExtractor(self.container, self)
            elif module_name == "clipboard_manager":
                from modules.clipboard_manager import ClipboardManager
                module = ClipboardManager(self.container, self)
            elif module_name == "system_monitor":
                from modules.system_monitor import SystemMonitor
                module = SystemMonitor(self.container, self)
            elif module_name == "backup_manager":
                from modules.backup_manager import BackupManager
                module = BackupManager(self.container, self)
            elif module_name == "social_downloader":
                from modules.social_downloader import SocialDownloader
                module = SocialDownloader(self.container, self)
            elif module_name == "image_resizer":
                from modules.image_resizer import ImageResizer
                module = ImageResizer(self.container, self)
            elif module_name == "file_explorer":
                from modules.file_explorer import FileSpaceAnalyzer
                module = FileSpaceAnalyzer(self.container, self)
            elif module_name == "script_runner":
                from modules.script_runner import CustomScriptRunner
                module = CustomScriptRunner(self.container, self)
            elif module_name == "file_compressor":
                from modules.file_compressor import FileCompressor
                module = FileCompressor(self.container, self)
            elif module_name == "file_shredder":
                from modules.file_shredder import FileShredder
                module = FileShredder(self.container, self)
            elif module_name == "workspace_profiles":
                from modules.workspace_profiles import WorkspaceProfiles
                module = WorkspaceProfiles(self.container, self)
            elif module_name == "audit_viewer":
                from modules.audit_viewer import AuditViewer
                module = AuditViewer(self.container, self)
            elif module_name == "startup_optimizer":
                from modules.startup_optimizer import StartupOptimizer
                module = StartupOptimizer(self.container, self)
            elif module_name == "universal_search":
                from modules.universal_search import UniversalSearch
                module = UniversalSearch(self.container, self)
            elif module_name == "driver_updater":
                from modules.driver_updater import DriverUpdater
                module = DriverUpdater(self.container, self)
            elif module_name == "gaming_toolbox":
                from modules.gaming_toolbox import GamingToolbox
                module = GamingToolbox(self.container, self)
            elif module_name == "security_center":
                from modules.security_center import SecurityCenter
                module = SecurityCenter(self.container, self)
            elif module_name == "dev_toolbox":
                from modules.dev_toolbox import DevToolbox
                module = DevToolbox(self.container, self)
            elif module_name == "automation_builder":
                from modules.automation_builder import AutomationBuilder
                module = AutomationBuilder(self.container, self)
            elif module_name == "floating_widgets":
                from modules.floating_widgets import FloatingWidgets
                module = FloatingWidgets(self.container, self)
            elif module_name == "plugin_marketplace":
                from modules.plugin_marketplace import PluginMarketplace
                module = PluginMarketplace(self.container, self)
            elif module_name == "macro_system":
                from modules.macro_system import MacroSystem
                module = MacroSystem(self.container, self)
            elif module_name == "scenes":
                from modules.scenes import Scenes
                module = Scenes(self.container, self)
            elif module_name == "roles_management":
                from ui.roles_management import RolesManagement
                module = RolesManagement(self.container, self)
            elif module_name == "admin_dashboard":
                from ui.admin_dashboard import AdminDashboard
                module = AdminDashboard(self.container, self)
            elif module_name == "secure_vbox":
                from modules.secure_vbox import SecureVBox
                module = SecureVBox(self.container, self)
            elif module_name == "homeflix":
                from modules.homeflix import Homeflix
                module = Homeflix(self.container, self)
            else:
                messagebox.showerror("Error", f"Unknown module: {module_name}")
                return
            
            module.pack(fill="both", expand=True)
            self.current_page = module
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load module: {str(e)}")
            print(f"Module load error: {e}")
            import traceback
            traceback.print_exc()
    
    def show_dashboard(self):
        """Show the dashboard"""
        from ui.dashboard import Dashboard
        
        self._reset_activity_timer()
        self._clear_container()
        
        dashboard = Dashboard(self.container, self)
        dashboard.pack(fill="both", expand=True)
        self.current_page = dashboard
    
    def show_settings(self):
        """Show the settings screen"""
        self._reset_activity_timer()
        self._clear_container()
        
        settings_screen = SettingsScreen(self.container, self)
        settings_screen.pack(fill="both", expand=True)
        self.current_page = settings_screen
    
    def lock_session(self):
        """Lock the current session"""
        if self.current_user:
            self.current_user = None
            self.vault = None
            if self.lock_timer:
                self.root.after_cancel(self.lock_timer)
                self.lock_timer = None
            self.show_login()
            messagebox.showinfo("Session Locked", "Your session has been locked for security.")
    
    def logout(self):
        """Logout current user"""
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            # Log logout event
            if self.current_user:
                self.audit_logger.log_event("logout", self.current_user, success=True)
            
            self.current_user = None
            self.vault = None
            if self.lock_timer:
                self.root.after_cancel(self.lock_timer)
                self.lock_timer = None
            self.show_login()
    
    def _reset_activity_timer(self):
        """Reset the auto-lock activity timer"""
        import time
        self.last_activity = time.time()
        
        # Cancel existing timer
        if self.lock_timer:
            self.root.after_cancel(self.lock_timer)
        
        # Set new timer if auto-lock is enabled
        if self.settings.get("auto_lock_enabled", True) and self.current_user:
            lock_minutes = self.settings.get("auto_lock_minutes", 15)
            lock_ms = lock_minutes * 60 * 1000
            self.lock_timer = self.root.after(lock_ms, self._check_auto_lock)
    
    def _check_auto_lock(self):
        """Check if session should be auto-locked"""
        import time
        
        if not self.current_user:
            return
        
        lock_minutes = self.settings.get("auto_lock_minutes", 15)
        elapsed = time.time() - (self.last_activity or 0)
        
        if elapsed >= lock_minutes * 60:
            self.lock_session()
        else:
            # Reschedule check
            remaining = (lock_minutes * 60 - elapsed) * 1000
            self.lock_timer = self.root.after(int(remaining), self._check_auto_lock)
    
    def _clear_container(self):
        """Clear all widgets from container"""
        for widget in self.container.winfo_children():
            widget.pack_forget()
            widget.destroy()
        self.container.update()
    
    def cycle_accent(self):
        """Cycle through available accent colors"""
        accent_colors = self.settings.get("accent_colors", {})
        accent_names = list(accent_colors.keys())
        
        if not accent_names:
            return
        
        current_accent = self.settings.get("default_accent", "blue")
        
        try:
            current_index = accent_names.index(current_accent)
            next_index = (current_index + 1) % len(accent_names)
            new_accent = accent_names[next_index]
        except ValueError:
            new_accent = accent_names[0]
        
        self.settings.set("default_accent", new_accent)
        self._apply_accent_colors()
        
        # Refresh current page
        if self.current_user:
            self.show_dashboard()
    
    def toggle_theme(self):
        """Toggle between dark and light theme"""
        current = self.settings.get("theme", "dark")
        new_theme = "light" if current == "dark" else "dark"
        self.settings.set("theme", new_theme)
        self._apply_theme()
        
        # Refresh current page
        if self.current_user:
            self.show_dashboard()
        else:
            self.show_login()
    
    def on_closing(self):
        """Handle application close event"""
        if self.current_user:
            if messagebox.askyesno("Quit", "Are you sure you want to quit?"):
                self.root.destroy()
        else:
            self.root.destroy()
    
    def _minimize_to_tray(self):
        """Minimize window to system tray"""
        self.root.withdraw()
        # Create system tray icon (using simple approach)
        try:
            import pystray
            from PIL import Image, ImageDraw
            
            # Create a simple icon
            image = Image.new('RGB', (64, 64), color=(33, 33, 33))
            d = ImageDraw.Draw(image)
            d.text((10, 20), "🚀", fill=(255, 255, 255))
            
            def on_click(icon, item):
                self.root.deiconify()
                icon.stop()
            
            icon = pystray.Icon("SleekAI", image, "SleekAI Toolkit", menu=pystray.MenuItem("Restore", on_click))
            icon.run()
        except ImportError:
            # If pystray is not available, just hide the window
            # User can restore by clicking on the taskbar icon
            pass
    
    def run(self, host="127.0.0.1", port=5000):
        """
        Start the application main loop. 
        Network parameters are stored so modules can bind to the correct interface.
        """
        # Save network config for modules like Homeflix
        self.settings.set("network_interface", host)
        self.settings.set("network_port", port)
        
        self.root.mainloop()


def main():
    """Application entry point"""
    try:
        app = ToolkitApp()
        app.run(host="0.0.0.0", port=5000)
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        messagebox.showerror("Fatal Error", f"Application failed to start:\n{str(e)}")


if __name__ == "__main__":
    main()

# Made with Bob
