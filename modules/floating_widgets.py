"""
Floating Widgets Module
Desktop widgets: CPU/RAM, quick clipboard, AI prompt box, quick launcher, todo
"""

import tkinter as tk
from tkinter import ttk
import psutil


class FloatingWidgets(ttk.Frame):
    """Floating widgets manager module"""
    
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.widgets = []
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the floating widgets UI"""
        # Main container
        main_container = ttk.Frame(self)
        main_container.pack(fill="both", expand=True)
        
        # Centered content frame
        container = ttk.Frame(main_container)
        container.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Header
        header = ttk.Frame(container)
        header.pack(fill="x", pady=(0, 20))
        
        title = tk.Label(header, text="🖥️ Floating Widgets", 
                       font=("Segoe UI", 24, "bold"),
                       bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                       fg="white" if self.app.settings.get("theme") == "dark" else "black")
        title.pack(side="left")
        
        # Back button
        ttk.Button(header, text="← Back", command=self.app.show_dashboard).pack(side="right")
        
        # Widget selection
        widgets_frame = ttk.LabelFrame(container, text="Available Widgets", padding=15)
        widgets_frame.pack(fill="both", expand=True, pady=(0, 15), padx=10)
        
        ttk.Button(widgets_frame, text="📊 CPU/RAM Monitor", command=self.launch_cpu_widget).pack(fill="x", pady=5, expand=True)
        ttk.Button(widgets_frame, text="📋 Quick Clipboard", command=self.launch_clipboard_widget).pack(fill="x", pady=5, expand=True)
        ttk.Button(widgets_frame, text="🤖 AI Prompt Box", command=self.launch_prompt_widget).pack(fill="x", pady=5, expand=True)
        ttk.Button(widgets_frame, text="🚀 Quick Launcher", command=self.launch_launcher_widget).pack(fill="x", pady=5, expand=True)
        ttk.Button(widgets_frame, text="✅ Todo List", command=self.launch_todo_widget).pack(fill="x", pady=5, expand=True)
        
        # Active widgets
        active_frame = ttk.LabelFrame(container, text="Active Widgets", padding=15)
        active_frame.pack(fill="both", expand=True)
        
        self.active_label = tk.Label(active_frame, text=f"Active widgets: {len(self.widgets)}",
                                   font=("Segoe UI", 12),
                                   bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                                   fg="white" if self.app.settings.get("theme") == "dark" else "black")
        self.active_label.pack(expand=True)
        
        ttk.Button(active_frame, text="Close All Widgets", command=self.close_all_widgets).pack(fill="x", pady=5)
    
    def launch_cpu_widget(self):
        """Launch CPU/RAM monitor widget"""
        widget = tk.Toplevel(self.app.root)
        widget.title("CPU/RAM Monitor")
        widget.geometry("300x150")
        widget.attributes("-topmost", True)
        
        bg = "#2b2b2b" if self.app.settings.get("theme") == "dark" else "white"
        fg = "white" if self.app.settings.get("theme") == "dark" else "black"
        
        # Center container
        center_frame = tk.Frame(widget, bg=bg)
        center_frame.pack(fill="both", expand=True)
        
        cpu_label = tk.Label(center_frame, text="CPU: 0%", font=("Segoe UI", 12, "bold"), bg=bg, fg=fg)
        cpu_label.pack(pady=10)
        
        ram_label = tk.Label(center_frame, text="RAM: 0%", font=("Segoe UI", 12, "bold"), bg=bg, fg=fg)
        ram_label.pack(pady=10)
        
        def update_stats():
            try:
                cpu = psutil.cpu_percent()
                ram = psutil.virtual_memory().percent
                cpu_label.config(text=f"CPU: {cpu}%")
                ram_label.config(text=f"RAM: {ram}%")
                widget.after(1000, update_stats)
            except:
                pass
        
        update_stats()
        self.widgets.append(widget)
        self._update_active_count()
    
    def launch_clipboard_widget(self):
        """Launch quick clipboard widget"""
        widget = tk.Toplevel(self.app.root)
        widget.title("Quick Clipboard")
        widget.geometry("400x300")
        widget.attributes("-topmost", True)
        
        bg = "#2b2b2b" if self.app.settings.get("theme") == "dark" else "white"
        fg = "white" if self.app.settings.get("theme") == "dark" else "black"
        
        # Center container
        center_frame = tk.Frame(widget, bg=bg)
        center_frame.pack(fill="both", expand=True)
        
        tk.Label(center_frame, text="Quick Clipboard", font=("Segoe UI", 12, "bold"), bg=bg, fg=fg).pack(pady=10)
        
        text = tk.Text(center_frame, height=10, font=("Consolas", 9), bg=bg, fg=fg)
        text.pack(fill="both", expand=True, padx=10, pady=10)
        
        ttk.Button(center_frame, text="Copy to Clipboard", command=lambda: self._copy_to_clipboard(text.get(1.0, tk.END))).pack(pady=10)
        
        self.widgets.append(widget)
        self._update_active_count()
    
    def launch_prompt_widget(self):
        """Launch AI prompt box widget"""
        widget = tk.Toplevel(self.app.root)
        widget.title("AI Prompt Box")
        widget.geometry("400x300")
        widget.attributes("-topmost", True)
        
        bg = "#2b2b2b" if self.app.settings.get("theme") == "dark" else "white"
        fg = "white" if self.app.settings.get("theme") == "dark" else "black"
        
        # Center container
        center_frame = tk.Frame(widget, bg=bg)
        center_frame.pack(fill="both", expand=True)
        
        tk.Label(center_frame, text="AI Prompt Box", font=("Segoe UI", 12, "bold"), bg=bg, fg=fg).pack(pady=10)
        
        text = tk.Text(center_frame, height=10, font=("Consolas", 9), bg=bg, fg=fg)
        text.pack(fill="both", expand=True, padx=10, pady=10)
        
        ttk.Button(center_frame, text="Copy Prompt", command=lambda: self._copy_to_clipboard(text.get(1.0, tk.END))).pack(pady=10)
        
        self.widgets.append(widget)
        self._update_active_count()
    
    def launch_launcher_widget(self):
        """Launch quick launcher widget"""
        widget = tk.Toplevel(self.app.root)
        widget.title("Quick Launcher")
        widget.geometry("300x200")
        widget.attributes("-topmost", True)
        
        bg = "#2b2b2b" if self.app.settings.get("theme") == "dark" else "white"
        fg = "white" if self.app.settings.get("theme") == "dark" else "black"
        
        # Center container
        center_frame = tk.Frame(widget, bg=bg)
        center_frame.pack(fill="both", expand=True)
        
        tk.Label(center_frame, text="Quick Launcher", font=("Segoe UI", 12, "bold"), bg=bg, fg=fg).pack(pady=10)
        
        entry = ttk.Entry(center_frame)
        entry.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(center_frame, text="Launch", command=lambda: self._launch_entry(entry.get())).pack(pady=5)
        
        self.widgets.append(widget)
        self._update_active_count()
    
    def launch_todo_widget(self):
        """Launch todo list widget"""
        widget = tk.Toplevel(self.app.root)
        widget.title("Todo List")
        widget.geometry("400x300")
        widget.attributes("-topmost", True)
        
        bg = "#2b2b2b" if self.app.settings.get("theme") == "dark" else "white"
        fg = "white" if self.app.settings.get("theme") == "dark" else "black"
        
        # Center container
        center_frame = tk.Frame(widget, bg=bg)
        center_frame.pack(fill="both", expand=True)
        
        tk.Label(center_frame, text="Todo List", font=("Segoe UI", 12, "bold"), bg=bg, fg=fg).pack(pady=10)
        
        entry = ttk.Entry(center_frame)
        entry.pack(fill="x", padx=10, pady=5)
        
        listbox = tk.Listbox(center_frame, bg=bg, fg=fg)
        listbox.pack(fill="both", expand=True, padx=10, pady=5)
        
        ttk.Button(center_frame, text="Add", command=lambda: listbox.insert(tk.END, entry.get())).pack(pady=5)
        
        self.widgets.append(widget)
        self._update_active_count()
    
    def _copy_to_clipboard(self, text):
        """Copy text to clipboard"""
        self.app.root.clipboard_clear()
        self.app.root.clipboard_append(text)
    
    def _launch_entry(self, entry):
        """Launch entry as command"""
        messagebox.showinfo("Launch", f"Would launch: {entry}")
    
    def _update_active_count(self):
        """Update active widget count"""
        self.active_label.config(text=f"Active widgets: {len(self.widgets)}")
    
    def close_all_widgets(self):
        """Close all active widgets"""
        for widget in self.widgets:
            try:
                widget.destroy()
            except:
                pass
        self.widgets.clear()
        self._update_active_count()


# Made with Bob
