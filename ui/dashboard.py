"""
Dashboard Screen - Main Tool Selection Hub
Dashboard UI Module
Main dashboard with module cards and responsive grid layout
"""

import tkinter as tk
from tkinter import ttk
from pathlib import Path
from ui.dashboard_style import DashboardStyle
from typing import TYPE_CHECKING, List, Dict

if TYPE_CHECKING:
    from main import ToolkitApp

from core.translations import translation_manager


class Dashboard(ttk.Frame):
    """Main tool navigation dashboard with professional grid layout"""

    def __init__(self, parent, app: "ToolkitApp"):
        super().__init__(parent)
        self.app = app

        # Use style manager
        self.style_manager = DashboardStyle(app)
        self.is_dark = self.style_manager.is_dark
        self.bg_color = self.style_manager.bg_color
        self.header_bg = self.style_manager.header_bg
        self.card_bg = self.style_manager.card_bg
        self.card_hover = self.style_manager.card_hover
        self.text_color = self.style_manager.text_color
        self.subtext_color = self.style_manager.subtext_color
        self.border_color = self.style_manager.border_color
        self.accent_color = self.style_manager.accent_color

        # Store canvas window id for resize updates
        self._canvas_window_id = None

        self._setup_style()
        self._create_widgets()

    # ------------------------------------------------------------------
    # Style
    # ------------------------------------------------------------------

    def _setup_style(self):
        """Configure dashboard-specific ttk styles."""
        style = ttk.Style()
        style.configure("Dashboard.TFrame", background=self.bg_color)
        style.configure("Header.TFrame", background=self.header_bg)

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def _create_widgets(self):
        self._build_header()
        self._build_scroll_area()
        self._populate_tools()

    def _build_header(self):
        """Top bar: welcome message + control buttons."""
        header = ttk.Frame(self, style="Header.TFrame", padding=(40, 20))
        header.pack(fill="x")

        welcome_text = (
            f"{translation_manager.get('welcome_back', 'Welcome back')}, "
            f"{self.app.current_user or 'User'}"
        )
        tk.Label(
            header,
            text=welcome_text,
            font=("Segoe UI", 24, "bold"),
            background=self.header_bg,
            fg=self.text_color,
        ).pack(side="left")

        controls = tk.Frame(header, background=self.header_bg)
        controls.pack(side="right")

        btn_defs = [
            ("⚙️", "settings", "Settings", self.app.show_settings, 12),
            ("🎨", "accent",   "Accent",   self.app.cycle_accent,   10),
            ("🌓", "theme",    "Theme",    self.app.toggle_theme,    10),
            ("🔒", "logout",   "Logout",   self.app.logout,          10),
        ]
        for icon, key, fallback, cmd, w in btn_defs:
            label = f"{icon} {translation_manager.get(key, fallback)}"
            ttk.Button(controls, text=label, command=cmd, width=w).pack(
                side="left", padx=5
            )

    def _build_scroll_area(self):
        """Scrollable canvas that hosts the tool-card grid."""
        container = ttk.Frame(self)
        container.pack(fill="both", expand=True, padx=40, pady=20)

        self._canvas = tk.Canvas(
            container, highlightthickness=0, bg=self.bg_color
        )
        scrollbar = ttk.Scrollbar(
            container, orient="vertical", command=self._canvas.yview
        )
        self.scrollable_frame = tk.Frame(self._canvas, bg=self.bg_color)

        # Keep scroll region in sync with content size
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self._update_scroll_region(),
        )

        # Pin the inner frame to the top-left of the canvas
        self._canvas_window_id = self._canvas.create_window(
            (0, 0),
            window=self.scrollable_frame,
            anchor="nw",
        )
        self._canvas.configure(yscrollcommand=scrollbar.set)

        # Sync inner-frame width whenever the canvas is resized
        self._canvas.bind("<Configure>", self._on_canvas_configure)

        # Mouse-wheel scrolling — bind only while cursor is over this canvas
        self._canvas.bind("<Enter>", self._bind_mousewheel)
        self._canvas.bind("<Leave>", self._unbind_mousewheel)
        # Linux scroll buttons
        self._canvas.bind(
            "<Button-4>",
            lambda e: (self._canvas.yview_scroll(-1, "units"), self._canvas.update_idletasks()),
        )
        self._canvas.bind(
            "<Button-5>",
            lambda e: (self._canvas.yview_scroll(1, "units"), self._canvas.update_idletasks()),
        )

        self._canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    # ------------------------------------------------------------------
    # Canvas helpers
    # ------------------------------------------------------------------

    def _update_scroll_region(self):
        self._canvas.update_idletasks()
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        """Stretch the scrollable frame to always fill the canvas width."""
        self._canvas.itemconfig(self._canvas_window_id, width=event.width)

    def _bind_mousewheel(self, _event=None):
        self._canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _unbind_mousewheel(self, _event=None):
        self._canvas.unbind_all("<MouseWheel>")

    def _on_mousewheel(self, event):
        try:
            if self._canvas.winfo_exists():
                self._canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
                self._canvas.update_idletasks()
        except tk.TclError:
            pass

    # ------------------------------------------------------------------
    # Tool definitions & grid population
    # ------------------------------------------------------------------

    def _populate_tools(self):
        """Build the responsive card grid from the tool catalogue."""
        # Clear existing cards to prevent duplicates on resize
        if not self.winfo_exists() or not hasattr(self, 'scrollable_frame') or not self.scrollable_frame.winfo_exists():
            return
        try:
            children = self.scrollable_frame.winfo_children()
            for widget in children:
                widget.destroy()
        except (tk.TclError, AttributeError):
            return
            
        admin_tools: List[Dict] = [
            {
                "id": "admin_dashboard",
                "name": "Admin Dashboard",
                "icon": "🔐",
                "desc": "Manage users, roles, permissions",
            },
        ]

        all_tools: List[Dict] = [
            {"id": "password_manager",  "name": translation_manager.get("password_manager",  "Password Manager"),   "icon": "🔐", "desc": "Encrypted vault"},
            {"id": "converter",         "name": translation_manager.get("converter",          "Universal Converter"), "icon": "🔄", "desc": "Units, Currency, Images"},
            {"id": "cleaner",           "name": translation_manager.get("cleaner",            "System Cleaner"),      "icon": "🧹", "desc": "RAM & Cache cleaner"},
            {"id": "notes",             "name": translation_manager.get("notes",              "Notes & Snippets"),    "icon": "📝", "desc": "Markdown note taking"},
            {"id": "file_hash",         "name": translation_manager.get("file_hash",          "Hash Checker"),        "icon": "🔍", "desc": "Integrity verification"},
            {"id": "network_tools",     "name": translation_manager.get("network_tools",      "Network Tools"),       "icon": "🌐", "desc": "Ping, IP & Port Scan"},
            {"id": "task_manager",      "name": translation_manager.get("task_manager",       "Task Manager"),        "icon": "✅", "desc": "Kanban & Due Dates"},
            {"id": "shortcut_launcher", "name": translation_manager.get("shortcut_launcher",  "Quick Launch"),        "icon": "🚀", "desc": "Script & App shortcuts"},
            {"id": "file_encryption",   "name": translation_manager.get("file_encryption",    "File Encryption"),     "icon": "🔒", "desc": "AES-256 file locker"},
            # FIX: stripped U+FE0F variation selector from 👁️ → 👁
            {"id": "ocr_extractor",     "name": translation_manager.get("ocr_extractor",      "OCR Extractor"),       "icon": "👁",  "desc": "Text from image/PDF"},
            {"id": "clipboard_manager", "name": translation_manager.get("clipboard_manager",  "Clipboard"),           "icon": "📋", "desc": "Multi-copy history"},
            {"id": "system_monitor",    "name": translation_manager.get("system_monitor",     "System Monitor"),      "icon": "📊", "desc": "Live CPU/RAM charts"},
            {"id": "backup_manager",    "name": translation_manager.get("backup_manager",     "Backup & Restore"),    "icon": "💾", "desc": "Data recovery"},
            {"id": "social_downloader", "name": translation_manager.get("social_downloader",  "Social Downloader"),   "icon": "🎬", "desc": "YT, TikTok, LinkedIn"},
            {"id": "image_resizer",     "name": translation_manager.get("image_resizer",      "Image Resizer"),       "icon": "📐", "desc": "Precision scaling"},
            {"id": "file_explorer",     "name": "Space Analyzer",                                                     "icon": "📂", "desc": "TreeSize-style scan"},
            {"id": "script_runner",     "name": "Script Runner",                                                      "icon": "🐍", "desc": "Run custom Python"},
            {"id": "file_compressor",   "name": "File Compressor",                                                    "icon": "📦", "desc": "ZIP, 7Z, TAR tools"},
            # FIX: stripped U+FE0F variation selector from 🗑️ → 🗑
            {"id": "file_shredder",     "name": "File Shredder",                                                      "icon": "🗑",  "desc": "Secure deletion"},
            {"id": "audit_viewer",      "name": "Audit Logs",                                                         "icon": "📋", "desc": "Security tracking"},
            {"id": "startup_optimizer", "name": translation_manager.get("startup_optimizer",  "Startup Optimizer"),   "icon": "⚡", "desc": "Manage startup items"},
            {"id": "universal_search",  "name": translation_manager.get("universal_search",   "Universal Search"),    "icon": "🔍", "desc": "Search everything"},
            {"id": "driver_updater",    "name": translation_manager.get("driver_updater",     "Driver Updater"),      "icon": "🔧", "desc": "Update system drivers"},
            {"id": "gaming_toolbox",    "name": translation_manager.get("gaming_toolbox",     "Gaming Toolbox"),      "icon": "🎮", "desc": "Gaming tools & monitor"},
            {"id": "security_center",   "name": translation_manager.get("security_center",    "Security Center"),     "icon": "🔐", "desc": "Security checks & audit"},
            {"id": "dev_toolbox",       "name": translation_manager.get("dev_toolbox",        "Dev Toolbox"),         "icon": "🧰", "desc": "Developer utilities"},
            {"id": "automation_builder","name": translation_manager.get("automation_builder", "Automation Builder"),  "icon": "⚡", "desc": "Visual automation flows"},
            # FIX: stripped U+FE0F variation selector from 🖥️ → 🖥
            {"id": "floating_widgets",  "name": translation_manager.get("floating_widgets",   "Floating Widgets"),    "icon": "🖥",  "desc": "Desktop widgets"},
            {"id": "plugin_marketplace","name": translation_manager.get("plugin_marketplace", "Plugin Marketplace"),  "icon": "🏪", "desc": "Extensions & plugins"},
            {"id": "macro_system",      "name": translation_manager.get("macro_system",       "Macro System"),        "icon": "⌨️", "desc": "Keyboard shortcuts"},
            {"id": "scenes",            "name": translation_manager.get("scenes",             "Scenes"),              "icon": "🎬", "desc": "Environment modes"},
            {"id": "secure_vbox",       "name": translation_manager.get("secure_vbox",        "Secure VBox"),         "icon": "📦", "desc": "Virtual containers"},
            {"id": "homeflix",          "name": "HOMEFLIX",                                                           "icon": "🎥", "desc": "Netflix-style video player"},
        ]

        # Load installed plugins dynamically
        try:
            from modules.plugin_marketplace import PluginManager
            pm = PluginManager(self.app)
            installed_ids = pm.installed_plugins.keys()
            for plugin in pm.get_available_plugins():
                if plugin["id"] in installed_ids:
                    all_tools.append({
                        "id": plugin["id"],
                        "name": plugin["name"],
                        "icon": plugin["icon"],
                        "desc": plugin["description"]
                    })
        except Exception as e:
            print(f"Failed to load plugins for dashboard: {e}")

        # --- Permission filtering ---
        from core.auth import AuthManager
        auth_manager = AuthManager()
        user_role = auth_manager.get_user_role(self.app.current_user)
        hidden_modules = self.app.settings.get("hidden_modules", [])

        allowed_tools: List[Dict] = []
        if user_role == "admin":
            allowed_tools.extend(admin_tools)

        for tool in all_tools:
            # Check standard permissions or if it's an installed plugin
            is_plugin = any(p["id"] == tool["id"] for p in pm.get_available_plugins()) if 'pm' in locals() else False
            
            # Filter out if hidden by user or not permitted by role
            if (is_plugin or self.app.auth_manager.has_tool_permission(self.app.current_user, tool["id"])) and tool["id"] not in hidden_modules:
                allowed_tools.append(tool)

        # --- Responsive column count ---
        cols = self._calc_columns()

        # --- Place cards ---
        for i, tool in enumerate(allowed_tools):
            self._create_card(tool, row=i // cols, col=i % cols)

        # Equal-width columns
        for c in range(cols):
            self.scrollable_frame.columnconfigure(c, weight=1)
        
        # Debug: print number of tools
        print(f"Dashboard: {len(allowed_tools)} tools displayed for user {self.app.current_user} (role: {user_role})")

    def _calc_columns(self) -> int:
        """Return column count based on current window width."""
        w = self.winfo_width()
        if w < 100:   return 4   # not yet drawn — safe default
        if w < 600:   return 2
        if w < 900:   return 3
        if w < 1200:  return 4
        if w < 1500:  return 5
        if w < 1800:  return 6
        if w < 2100:  return 7
        return 8

    # ------------------------------------------------------------------
    # Card factory
    # ------------------------------------------------------------------

    def _create_card(self, tool: Dict, row: int, col: int):
        """
        Create a single tool card.

        Icon centering fix: strip the U+FE0F variation selector before
        passing the emoji to tkinter.  That codepoint makes tk measure
        the glyph wider than it actually renders, breaking pack centering
        for 👁️ (OCR), 🗑️ (Shredder) and 🖥️ (Floating Widgets).
        """
        # --- Outer padding frame (sits in the grid cell) ---
        card_outer = tk.Frame(
            self.scrollable_frame, bg=self.bg_color, padx=8, pady=8
        )
        card_outer.grid(row=row, column=col, sticky="nsew")

        # --- Card shell (fixed size, no propagation) ---
        card = tk.Frame(
            card_outer,
            bg=self.card_bg,
            width=260,
            height=150,
            highlightthickness=1,
            highlightbackground=self.border_color,
        )
        card.pack(anchor="center")
        card.pack_propagate(False)

        # --- Inner content wrapper ---
        content = tk.Frame(card, bg=self.card_bg)
        content.pack(fill="both", expand=True, padx=5, pady=5)

        # Strip variation selector so tkinter measures the glyph correctly
        clean_icon = tool["icon"].replace("\ufe0f", "")

        # Icon — fill="x" guarantees centering regardless of glyph width
        icon_lbl = tk.Label(
            content,
            text=clean_icon,
            font=("Segoe UI", 36),
            bg=self.card_bg,
            fg=self.accent_color,
            anchor="center",
        )
        icon_lbl.pack(fill="x", pady=(12, 4))

        # Title
        title_lbl = tk.Label(
            content,
            text=tool["name"],
            font=("Segoe UI", 9, "bold"),
            bg=self.card_bg,
            fg=self.text_color,
            anchor="center",
        )
        title_lbl.pack(fill="x", pady=(0, 2))

        # Description
        desc_lbl = tk.Label(
            content,
            text=tool["desc"],
            font=("Segoe UI", 7),
            bg=self.card_bg,
            fg=self.subtext_color,
            anchor="center",
            wraplength=160,
        )
        desc_lbl.pack(fill="x", pady=(0, 5))

        # --- Hover effects ---
        all_widgets = (card, content, icon_lbl, title_lbl, desc_lbl)

        def on_enter(_e):
            card.config(bg=self.card_hover, highlightbackground=self.accent_color)
            for w in (content, icon_lbl, title_lbl, desc_lbl):
                w.config(bg=self.card_hover)

        def on_leave(_e):
            card.config(bg=self.card_bg, highlightbackground=self.border_color)
            for w in (content, icon_lbl, title_lbl, desc_lbl):
                w.config(bg=self.card_bg)

        for w in all_widgets:
            w.bind("<Enter>", on_enter)
            w.bind("<Leave>", on_leave)
            w.bind("<Button-1>", lambda e, m=tool["id"]: self.app.show_module(m))