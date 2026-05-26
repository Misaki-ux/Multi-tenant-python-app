"""
Login screen for user authentication with modern design
"""

import tkinter as tk
from tkinter import ttk, messagebox, font
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from main import ToolkitApp


class LoginScreen(ttk.Frame):
    """Modern login and registration interface"""
    
    def __init__(self, parent, app: 'ToolkitApp'):
        """
        Initialize login screen
        
        Args:
            parent: Parent widget
            app: Main application instance
        """
        super().__init__(parent)
        self.app = app
        self.auth_manager = app.auth_manager
        
        # Configure grid weights for responsive design
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create modern login screen widgets"""
        # Main container with centered content
        # Use a frame that fills the space to handle layout better
        center_container = ttk.Frame(self)
        center_container.pack(expand=True)
        
        main_frame = ttk.Frame(center_container)
        main_frame.pack(padx=20, pady=20)
        
        # Hero section with branding
        hero_frame = ttk.Frame(main_frame)
        hero_frame.pack(pady=(0, 20))
        
        # App icon/logo
        try:
            from PIL import Image, ImageTk
            from pathlib import Path
            logo_path = Path(__file__).parent.parent / "assets" / "logo.png"
            if logo_path.exists():
                img = Image.open(logo_path)
                logo_size = 80 # Consistent size
                img.thumbnail((logo_size, logo_size), Image.Resampling.LANCZOS)
                self.logo_photo = ImageTk.PhotoImage(img)
                icon_label = ttk.Label(hero_frame, image=self.logo_photo)
            else:
                icon_label = tk.Label(hero_frame, text="🔐", font=("Arial", 64))
        except Exception:
            icon_label = tk.Label(hero_frame, text="🔐", font=("Arial", 64))
            
        icon_label.pack()
        
        # App title with modern typography
        title_label = ttk.Label(
            hero_frame,
            text="SleekAI Desktop Toolkit",
            font=("Arial", 32, "bold")
        )
        title_label.pack(pady=(10, 5))
        
        # Subtitle with better spacing
        subtitle_label = ttk.Label(
            hero_frame,
            text="Your Complete Desktop Utility Suite",
            font=("Arial", 13),
            foreground="gray"
        )
        subtitle_label.pack()
        
        # Login card with modern styling
        login_card = ttk.Frame(main_frame, style="Card.TFrame", padding=20)
        login_card.pack(padx=20, pady=10)
        
        # Login header
        login_header = ttk.Frame(login_card)
        login_header.pack(fill="x", pady=(0, 30))
        
        ttk.Label(
            login_header,
            text="Welcome Back",
            font=("Arial", 22, "bold")
        ).pack()
        
        ttk.Label(
            login_header,
            text="Sign in to continue",
            font=("Arial", 11),
            foreground="gray"
        ).pack(pady=(5, 0))
        
        # Username field with modern styling
        username_container = ttk.Frame(login_card)
        username_container.pack(fill="x", pady=(0, 20))
        
        ttk.Label(
            username_container,
            text="Username",
            font=("Arial", 10, "bold")
        ).pack(anchor="w", pady=(0, 8))
        
        username_input_frame = ttk.Frame(username_container)
        username_input_frame.pack(fill="x")
        
        ttk.Label(username_input_frame, text="👤", font=("Arial", 14)).pack(side="left", padx=(5, 10))
        
        self.username_entry = ttk.Entry(
            username_input_frame,
            width=35,
            font=("Arial", 11)
        )
        self.username_entry.pack(side="left", fill="x", expand=True, ipady=6)
        self.username_entry.focus()
        
        # Password field with modern styling
        password_container = ttk.Frame(login_card)
        password_container.pack(fill="x", pady=(0, 15))
        
        ttk.Label(
            password_container,
            text="Password",
            font=("Arial", 10, "bold")
        ).pack(anchor="w", pady=(0, 8))
        
        password_input_frame = ttk.Frame(password_container)
        password_input_frame.pack(fill="x")
        
        ttk.Label(password_input_frame, text="🔑", font=("Arial", 14)).pack(side="left", padx=(5, 10))
        
        self.password_entry = ttk.Entry(
            password_input_frame,
            width=35,
            show="●",
            font=("Arial", 11)
        )
        self.password_entry.pack(side="left", fill="x", expand=True, ipady=6)
        
        # Bind Enter key
        self.username_entry.bind("<Return>", lambda e: self.password_entry.focus())
        self.password_entry.bind("<Return>", lambda e: self.login())
        
        # Show password checkbox with better styling
        options_frame = ttk.Frame(login_card)
        options_frame.pack(fill="x", pady=(0, 25))
        
        self.show_password_var = tk.BooleanVar()
        show_password_check = ttk.Checkbutton(
            options_frame,
            text="Show password",
            variable=self.show_password_var,
            command=self._toggle_password_visibility
        )
        show_password_check.pack(side="left")
        
        # Remember me checkbox
        self.remember_me_var = tk.BooleanVar()
        remember_check = ttk.Checkbutton(
            options_frame,
            text="Remember me",
            variable=self.remember_me_var
        )
        remember_check.pack(side="right")
        
        # Primary action button
        login_btn = ttk.Button(
            login_card,
            text="Sign In",
            command=self.login,
            width=40
        )
        login_btn.pack(pady=(0, 15), ipady=8)
        
        # Divider
        divider_frame = ttk.Frame(login_card)
        divider_frame.pack(fill="x", pady=15)
        
        ttk.Separator(divider_frame, orient="horizontal").pack(side="left", fill="x", expand=True, padx=(0, 10))
        ttk.Label(divider_frame, text="or", font=("Arial", 9), foreground="gray").pack(side="left")
        ttk.Separator(divider_frame, orient="horizontal").pack(side="left", fill="x", expand=True, padx=(10, 0))
        
        # Secondary action button
        register_btn = ttk.Button(
            login_card,
            text="Create New Account",
            command=self.show_register,
            width=40
        )
        register_btn.pack(ipady=8)
        
        # Footer with theme toggle and version
        footer_frame = ttk.Frame(main_frame)
        footer_frame.pack(pady=30)
        
        # Theme toggle button
        theme_btn = ttk.Button(
            footer_frame,
            text="🌓 Toggle Theme",
            command=self.app.toggle_theme,
            width=20
        )
        theme_btn.pack(pady=(0, 10))
        
        # Version info
        version_label = ttk.Label(
            footer_frame,
            text=f"Version {self.app.settings.get('version', '1.0.0')} • Made with ❤️",
            font=("Arial", 9),
            foreground="gray"
        )
        version_label.pack()
    
    def _toggle_password_visibility(self):
        """Toggle password field visibility"""
        if self.show_password_var.get():
            self.password_entry.config(show="")
        else:
            self.password_entry.config(show="●")
    
    def login(self):
        """Handle login attempt"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showwarning(
                "Input Required",
                "Please enter both username and password"
            )
            return
        
        # Authenticate
        success, message, user_data = self.auth_manager.authenticate(username, password)
        
        if success:
            self.app.on_login_success(username, password)
        else:
            messagebox.showerror("Login Failed", message)
            self.password_entry.delete(0, tk.END)
            self.password_entry.focus()
    
    def show_register(self):
        """Show registration dialog"""
        RegisterDialog(self, self.app)


from core.borderless_popup import BorderlessPopup

class RegisterDialog(BorderlessPopup):
    """Modern user registration dialog"""
    
    def __init__(self, parent, app: 'ToolkitApp'):
        """
        Initialize registration dialog
        
        Args:
            parent: Parent widget
            app: Main application instance
        """
        self.app = app
        self.auth_manager = app.auth_manager
        
        # Initialize entry widgets
        self.username_entry: ttk.Entry = None
        self.fullname_entry: ttk.Entry = None
        self.email_entry: ttk.Entry = None
        self.password_entry: ttk.Entry = None
        self.confirm_entry: ttk.Entry = None
        
        super().__init__(parent, title="Create Account", width=520, height=600, resizable=False)
        self.grab_set()
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create modern registration form widgets"""
        main_frame = ttk.Frame(self, padding=30)
        main_frame.pack(fill="both", expand=True)
        
        # Header
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill="x", pady=(0, 30))
        
        ttk.Label(
            header_frame,
            text="Create Your Account",
            font=("Arial", 24, "bold")
        ).pack()
        
        ttk.Label(
            header_frame,
            text="Join us and start securing your data",
            font=("Arial", 11),
            foreground="gray"
        ).pack(pady=(8, 0))
        
        # Form fields
        # Username
        self._create_field(
            main_frame,
            "Username*",
            "👤",
            "username_entry",
            "Minimum 3 characters, alphanumeric only"
        )
        
        # Full name
        self._create_field(
            main_frame,
            "Full Name",
            "👨",
            "fullname_entry",
            "Your display name (optional)"
        )
        
        # Email
        self._create_field(
            main_frame,
            "Email",
            "📧",
            "email_entry",
            "For account recovery (optional)"
        )
        
        # Password
        self._create_field(
            main_frame,
            "Password*",
            "🔑",
            "password_entry",
            "Minimum 6 characters",
            show="●"
        )
        
        # Confirm password
        self._create_field(
            main_frame,
            "Confirm Password*",
            "🔒",
            "confirm_entry",
            "Re-enter your password",
            show="●"
        )
        
        # Show password checkbox
        self.show_password_var = tk.BooleanVar()
        show_check = ttk.Checkbutton(
            main_frame,
            text="Show passwords",
            variable=self.show_password_var,
            command=self._toggle_password_visibility
        )
        show_check.pack(anchor="w", pady=(5, 20))
        
        # Buttons
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill="x", pady=(10, 0))
        
        register_btn = ttk.Button(
            buttons_frame,
            text="Create Account",
            command=self.register_user,
            width=25
        )
        register_btn.pack(side="left", padx=(0, 10), ipady=8)
        
        cancel_btn = ttk.Button(
            buttons_frame,
            text="Cancel",
            command=self.destroy,
            width=15
        )
        cancel_btn.pack(side="left", ipady=8)
        
        # Bind Enter key
        self.confirm_entry.bind("<Return>", lambda e: self.register_user())
        
        # Focus first field
        self.username_entry.focus()
    
    def _create_field(self, parent, label, icon, entry_name, hint, show=None):
        """Create a form field with consistent styling"""
        container = ttk.Frame(parent)
        container.pack(fill="x", pady=(0, 18))
        
        # Label
        label_frame = ttk.Frame(container)
        label_frame.pack(fill="x", pady=(0, 8))
        
        ttk.Label(
            label_frame,
            text=label,
            font=("Arial", 10, "bold")
        ).pack(side="left")
        
        ttk.Label(
            label_frame,
            text=hint,
            font=("Arial", 8),
            foreground="gray"
        ).pack(side="right")
        
        # Input field
        input_frame = ttk.Frame(container)
        input_frame.pack(fill="x")
        
        ttk.Label(input_frame, text=icon, font=("Arial", 14)).pack(side="left", padx=(5, 10))
        
        if show:
            entry = ttk.Entry(
                input_frame,
                width=40,
                font=("Arial", 10),
                show=show
            )
        else:
            entry = ttk.Entry(
                input_frame,
                width=40,
                font=("Arial", 10)
            )
        entry.pack(side="left", fill="x", expand=True, ipady=6)
        
        # Store reference
        setattr(self, entry_name, entry)
        return entry
    
    def _toggle_password_visibility(self):
        """Toggle password fields visibility"""
        show = "" if self.show_password_var.get() else "●"
        self.password_entry.config(show=show)
        self.confirm_entry.config(show=show)
    
    def register_user(self):
        """Handle registration"""
        username = self.username_entry.get().strip()
        full_name = self.fullname_entry.get().strip()
        email = self.email_entry.get().strip()
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()
        
        # Validate
        if not username or not password:
            messagebox.showwarning(
                "Input Required",
                "Username and password are required"
            )
            return
        
        if password != confirm:
            messagebox.showerror(
                "Password Mismatch",
                "Passwords do not match"
            )
            self.confirm_entry.delete(0, tk.END)
            self.confirm_entry.focus()
            return
        
        # Register user
        success, message = self.auth_manager.register_user(
            username, password, full_name, email
        )
        
        if success:
            messagebox.showinfo(
                "Success",
                f"✅ Account created successfully!\n\nYou can now sign in as '{username}'"
            )
            self.destroy()
        else:
            messagebox.showerror("Registration Failed", message)


# Made with Bob
