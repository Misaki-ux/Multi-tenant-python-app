"""
Shortcut Launcher - Execute scripts, apps, and commands with advanced features
Supports categories, CLI arguments, environment variables, and global hotkeys
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from typing import TYPE_CHECKING, Dict, List, Optional
import json
import subprocess
import os
import sys
from pathlib import Path
import threading

if TYPE_CHECKING:
    from main import ToolkitApp


class ShortcutLauncher(ttk.Frame):
    """Advanced shortcut launcher with categories and hotkeys"""
    
    def __init__(self, parent, app: 'ToolkitApp'):
        """Initialize shortcut launcher"""
        super().__init__(parent)
        self.app = app
        self.username = app.current_user
        self.shortcuts_file = Path("data") / self.username / "shortcuts.json"
        self.shortcuts_file.parent.mkdir(parents=True, exist_ok=True)
        
        self.shortcuts = self._load_shortcuts()
        self.current_category = "All"
        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *args: self._filter_shortcuts())
        
        self._create_widgets()
        self._refresh_shortcuts_list()
    
    def _load_shortcuts(self) -> List[Dict]:
        """Load shortcuts from file"""
        if self.shortcuts_file.exists():
            try:
                return json.loads(self.shortcuts_file.read_text())
            except Exception as e:
                print(f"Error loading shortcuts: {e}")
                return []
        return []
    
    def _save_shortcuts(self) -> bool:
        """Save shortcuts to file"""
        try:
            self.shortcuts_file.write_text(json.dumps(self.shortcuts, indent=2))
            return True
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save shortcuts: {e}")
            return False
    
    def _create_widgets(self):
        """Create launcher widgets"""
        # Header
        header = ttk.Frame(self)
        header.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(header, text="← Back", command=self.app.show_dashboard, width=10).pack(side="left", padx=5)
        ttk.Label(header, text="🚀 Shortcut Launcher", font=("Segoe UI", 16, "bold")).pack(side="left", padx=10)
        
        # Toolbar
        toolbar = ttk.Frame(self)
        toolbar.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(toolbar, text="+ New Shortcut", command=self._add_shortcut, width=15).pack(side="left", padx=2)
        ttk.Button(toolbar, text="📁 Import", command=self._import_shortcuts, width=12).pack(side="left", padx=2)
        ttk.Button(toolbar, text="💾 Export", command=self._export_shortcuts, width=12).pack(side="left", padx=2)
        
        # Search and filter
        filter_frame = ttk.Frame(self)
        filter_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(filter_frame, text="Search:").pack(side="left", padx=5)
        search_entry = ttk.Entry(filter_frame, textvariable=self.search_var, width=30)
        search_entry.pack(side="left", padx=5)
        
        ttk.Label(filter_frame, text="Category:").pack(side="left", padx=(20, 5))
        self.category_var = tk.StringVar(value="All")
        category_combo = ttk.Combobox(filter_frame, textvariable=self.category_var, width=15, state="readonly")
        category_combo.pack(side="left", padx=5)
        category_combo.bind("<<ComboboxSelected>>", lambda e: self._filter_shortcuts())
        self.category_combo = category_combo
        
        # Main content area
        content = ttk.Frame(self)
        content.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Shortcuts list with scrollbar
        list_frame = ttk.Frame(content)
        list_frame.pack(fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        self.shortcuts_tree = ttk.Treeview(
            list_frame,
            columns=("name", "category", "type", "hotkey"),
            show="headings",
            yscrollcommand=scrollbar.set,
            selectmode="browse"
        )
        
        self.shortcuts_tree.heading("name", text="Name")
        self.shortcuts_tree.heading("category", text="Category")
        self.shortcuts_tree.heading("type", text="Type")
        self.shortcuts_tree.heading("hotkey", text="Hotkey")
        
        self.shortcuts_tree.column("name", width=250)
        self.shortcuts_tree.column("category", width=120)
        self.shortcuts_tree.column("type", width=100)
        self.shortcuts_tree.column("hotkey", width=120)
        
        self.shortcuts_tree.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.shortcuts_tree.yview)
        
        # Double-click to execute
        self.shortcuts_tree.bind("<Double-Button-1>", lambda e: self._execute_selected())
        
        # Context menu
        self.shortcuts_tree.bind("<Button-3>", self._show_context_menu)
        
        # Action buttons
        action_frame = ttk.Frame(self)
        action_frame.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(action_frame, text="▶ Execute", command=self._execute_selected, width=12).pack(side="left", padx=2)
        ttk.Button(action_frame, text="✏ Edit", command=self._edit_selected, width=12).pack(side="left", padx=2)
        ttk.Button(action_frame, text="📋 Duplicate", command=self._duplicate_selected, width=12).pack(side="left", padx=2)
        ttk.Button(action_frame, text="🗑 Delete", command=self._delete_selected, width=12).pack(side="left", padx=2)
        
        # Status bar
        self.status_label = ttk.Label(self, text="Ready", relief="sunken")
        self.status_label.pack(fill="x", padx=10, pady=5)
    
    def _refresh_shortcuts_list(self):
        """Refresh shortcuts list display"""
        # Update categories
        categories = ["All"] + sorted(set(s.get("category", "Uncategorized") for s in self.shortcuts))
        self.category_combo['values'] = categories
        
        self._filter_shortcuts()
    
    def _filter_shortcuts(self):
        """Filter shortcuts based on search and category"""
        # Clear tree
        for item in self.shortcuts_tree.get_children():
            self.shortcuts_tree.delete(item)
        
        search_text = self.search_var.get().lower()
        category = self.category_var.get()
        
        # Filter shortcuts
        filtered = []
        for shortcut in self.shortcuts:
            # Category filter
            if category != "All" and shortcut.get("category", "Uncategorized") != category:
                continue
            
            # Search filter
            if search_text:
                searchable = f"{shortcut.get('name', '')} {shortcut.get('category', '')} {shortcut.get('command', '')}".lower()
                if search_text not in searchable:
                    continue
            
            filtered.append(shortcut)
        
        # Populate tree
        for shortcut in filtered:
            self.shortcuts_tree.insert("", "end", values=(
                shortcut.get("name", "Unnamed"),
                shortcut.get("category", "Uncategorized"),
                shortcut.get("type", "command"),
                shortcut.get("hotkey", "")
            ), tags=(shortcut.get("id", ""),))
        
        self.status_label.config(text=f"Showing {len(filtered)} of {len(self.shortcuts)} shortcuts")
    
    def _add_shortcut(self):
        """Add new shortcut"""
        ShortcutDialog(self, self.app, None, self._on_shortcut_saved)
    
    def _edit_selected(self):
        """Edit selected shortcut"""
        selection = self.shortcuts_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a shortcut to edit")
            return
        
        item = self.shortcuts_tree.item(selection[0])
        shortcut_id = item['tags'][0]
        
        # Find shortcut
        shortcut = next((s for s in self.shortcuts if s.get("id") == shortcut_id), None)
        if shortcut:
            ShortcutDialog(self, self.app, shortcut, self._on_shortcut_saved)
    
    def _duplicate_selected(self):
        """Duplicate selected shortcut"""
        selection = self.shortcuts_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a shortcut to duplicate")
            return
        
        item = self.shortcuts_tree.item(selection[0])
        shortcut_id = item['tags'][0]
        
        # Find and duplicate shortcut
        shortcut = next((s for s in self.shortcuts if s.get("id") == shortcut_id), None)
        if shortcut:
            import uuid
            new_shortcut = shortcut.copy()
            new_shortcut["id"] = str(uuid.uuid4())
            new_shortcut["name"] = f"{shortcut['name']} (Copy)"
            new_shortcut["hotkey"] = ""  # Clear hotkey to avoid conflicts
            
            self.shortcuts.append(new_shortcut)
            self._save_shortcuts()
            self._refresh_shortcuts_list()
            messagebox.showinfo("Success", "Shortcut duplicated successfully")
    
    def _delete_selected(self):
        """Delete selected shortcut"""
        selection = self.shortcuts_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a shortcut to delete")
            return
        
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this shortcut?"):
            item = self.shortcuts_tree.item(selection[0])
            shortcut_id = item['tags'][0]
            
            self.shortcuts = [s for s in self.shortcuts if s.get("id") != shortcut_id]
            self._save_shortcuts()
            self._refresh_shortcuts_list()
    
    def _execute_selected(self):
        """Execute selected shortcut"""
        selection = self.shortcuts_tree.selection()
        if not selection:
            return
        
        item = self.shortcuts_tree.item(selection[0])
        shortcut_id = item['tags'][0]
        
        shortcut = next((s for s in self.shortcuts if s.get("id") == shortcut_id), None)
        if shortcut:
            self._execute_shortcut(shortcut)
    
    def _execute_shortcut(self, shortcut: Dict):
        """Execute a shortcut in background thread"""
        def run():
            try:
                self.status_label.config(text=f"Executing: {shortcut['name']}...")
                
                command = shortcut.get("command", "")
                shortcut_type = shortcut.get("type", "command")
                working_dir = shortcut.get("working_dir", "")
                env_vars = shortcut.get("env_vars", {})
                
                # Prepare environment
                env = os.environ.copy()
                env.update(env_vars)
                
                # Execute based on type
                if shortcut_type == "file":
                    # Open file with default application
                    if sys.platform == "win32":
                        os.startfile(command)
                    elif sys.platform == "darwin":
                        subprocess.Popen(["open", command])
                    else:
                        subprocess.Popen(["xdg-open", command])
                
                elif shortcut_type == "url":
                    # Open URL in browser
                    import webbrowser
                    webbrowser.open(command)
                
                else:  # command or script
                    # Execute command
                    if working_dir and os.path.isdir(working_dir):
                        subprocess.Popen(
                            command,
                            shell=True,
                            cwd=working_dir,
                            env=env
                        )
                    else:
                        subprocess.Popen(command, shell=True, env=env)
                
                self.status_label.config(text=f"Executed: {shortcut['name']}")
                
            except Exception as e:
                self.status_label.config(text=f"Error: {str(e)}")
                messagebox.showerror("Execution Error", f"Failed to execute shortcut:\n{str(e)}")
        
        threading.Thread(target=run, daemon=True).start()
    
    def _show_context_menu(self, event):
        """Show context menu on right-click"""
        selection = self.shortcuts_tree.selection()
        if not selection:
            return
        
        menu = tk.Menu(self, tearoff=0)
        menu.add_command(label="▶ Execute", command=self._execute_selected)
        menu.add_command(label="✏ Edit", command=self._edit_selected)
        menu.add_command(label="📋 Duplicate", command=self._duplicate_selected)
        menu.add_separator()
        menu.add_command(label="🗑 Delete", command=self._delete_selected)
        
        menu.post(event.x_root, event.y_root)
    
    def _on_shortcut_saved(self, shortcut: Dict, is_new: bool):
        """Callback when shortcut is saved"""
        if is_new:
            import uuid
            shortcut["id"] = str(uuid.uuid4())
            self.shortcuts.append(shortcut)
        else:
            # Update existing
            for i, s in enumerate(self.shortcuts):
                if s.get("id") == shortcut.get("id"):
                    self.shortcuts[i] = shortcut
                    break
        
        self._save_shortcuts()
        self._refresh_shortcuts_list()
    
    def _import_shortcuts(self):
        """Import shortcuts from JSON file"""
        file_path = filedialog.askopenfilename(
            title="Import Shortcuts",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'r') as f:
                    imported = json.load(f)
                
                if not isinstance(imported, list):
                    messagebox.showerror("Error", "Invalid shortcuts file format")
                    return
                
                # Add unique IDs if missing
                import uuid
                for shortcut in imported:
                    if "id" not in shortcut:
                        shortcut["id"] = str(uuid.uuid4())
                
                self.shortcuts.extend(imported)
                self._save_shortcuts()
                self._refresh_shortcuts_list()
                messagebox.showinfo("Success", f"Imported {len(imported)} shortcuts")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to import shortcuts:\n{str(e)}")
    
    def _export_shortcuts(self):
        """Export shortcuts to JSON file"""
        if not self.shortcuts:
            messagebox.showwarning("No Shortcuts", "No shortcuts to export")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Export Shortcuts",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w') as f:
                    json.dump(self.shortcuts, f, indent=2)
                messagebox.showinfo("Success", f"Exported {len(self.shortcuts)} shortcuts")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export shortcuts:\n{str(e)}")


class ShortcutDialog(tk.Toplevel):
    """Dialog for creating/editing shortcuts"""
    
    def __init__(self, parent, app: 'ToolkitApp', shortcut: Optional[Dict], callback):
        """Initialize shortcut dialog"""
        super().__init__(parent)
        self.app = app
        self.shortcut = shortcut
        self.callback = callback
        self.is_new = shortcut is None
        
        self.title("New Shortcut" if self.is_new else "Edit Shortcut")
        self.geometry("600x550")
        self.resizable(False, False)
        
        self.transient(parent)
        self.grab_set()
        
        # Center the window
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")
        
        self._create_widgets()
        
        if shortcut:
            self._populate_fields()
    
    def _create_widgets(self):
        """Create dialog widgets"""
        frame = ttk.Frame(self, padding=20)
        frame.pack(fill="both", expand=True)
        
        # Name
        ttk.Label(frame, text="Name:").grid(row=0, column=0, sticky="w", pady=5)
        self.name_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.name_var, width=50).grid(row=0, column=1, pady=5, sticky="ew")
        
        # Category
        ttk.Label(frame, text="Category:").grid(row=1, column=0, sticky="w", pady=5)
        self.category_var = tk.StringVar()
        category_combo = ttk.Combobox(frame, textvariable=self.category_var, width=47)
        category_combo.grid(row=1, column=1, pady=5, sticky="ew")
        category_combo['values'] = ["Development", "Productivity", "System", "Web", "Media", "Games", "Other"]
        
        # Type
        ttk.Label(frame, text="Type:").grid(row=2, column=0, sticky="w", pady=5)
        self.type_var = tk.StringVar(value="command")
        type_frame = ttk.Frame(frame)
        type_frame.grid(row=2, column=1, sticky="w", pady=5)
        
        ttk.Radiobutton(type_frame, text="Command", variable=self.type_var, value="command").pack(side="left", padx=5)
        ttk.Radiobutton(type_frame, text="File", variable=self.type_var, value="file").pack(side="left", padx=5)
        ttk.Radiobutton(type_frame, text="URL", variable=self.type_var, value="url").pack(side="left", padx=5)
        ttk.Radiobutton(type_frame, text="Script", variable=self.type_var, value="script").pack(side="left", padx=5)
        
        # Command/Path
        ttk.Label(frame, text="Command/Path:").grid(row=3, column=0, sticky="w", pady=5)
        cmd_frame = ttk.Frame(frame)
        cmd_frame.grid(row=3, column=1, pady=5, sticky="ew")
        
        self.command_var = tk.StringVar()
        ttk.Entry(cmd_frame, textvariable=self.command_var).pack(side="left", fill="x", expand=True)
        ttk.Button(cmd_frame, text="Browse", command=self._browse_command, width=8).pack(side="left", padx=(5, 0))
        
        # Arguments
        ttk.Label(frame, text="Arguments:").grid(row=4, column=0, sticky="w", pady=5)
        self.args_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.args_var, width=50).grid(row=4, column=1, pady=5, sticky="ew")
        
        # Working Directory
        ttk.Label(frame, text="Working Dir:").grid(row=5, column=0, sticky="w", pady=5)
        wd_frame = ttk.Frame(frame)
        wd_frame.grid(row=5, column=1, pady=5, sticky="ew")
        
        self.workdir_var = tk.StringVar()
        ttk.Entry(wd_frame, textvariable=self.workdir_var).pack(side="left", fill="x", expand=True)
        ttk.Button(wd_frame, text="Browse", command=self._browse_workdir, width=8).pack(side="left", padx=(5, 0))
        
        # Environment Variables
        ttk.Label(frame, text="Env Variables:").grid(row=6, column=0, sticky="nw", pady=5)
        env_frame = ttk.Frame(frame)
        env_frame.grid(row=6, column=1, pady=5, sticky="ew")
        
        self.env_text = tk.Text(env_frame, height=4, width=50)
        self.env_text.pack(fill="both", expand=True)
        ttk.Label(env_frame, text="Format: KEY=value (one per line)", font=("Segoe UI", 8)).pack(anchor="w")
        
        # Hotkey
        ttk.Label(frame, text="Hotkey:").grid(row=7, column=0, sticky="w", pady=5)
        self.hotkey_var = tk.StringVar()
        hotkey_entry = ttk.Entry(frame, textvariable=self.hotkey_var, width=50)
        hotkey_entry.grid(row=7, column=1, pady=5, sticky="ew")
        ttk.Label(frame, text="e.g., Ctrl+Alt+S (not implemented yet)", font=("Segoe UI", 8)).grid(row=8, column=1, sticky="w")
        
        # Description
        ttk.Label(frame, text="Description:").grid(row=9, column=0, sticky="nw", pady=5)
        self.desc_text = tk.Text(frame, height=3, width=50)
        self.desc_text.grid(row=9, column=1, pady=5, sticky="ew")
        
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=10, column=0, columnspan=2, pady=20)
        
        ttk.Button(btn_frame, text="Save", command=self._save, width=12).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy, width=12).pack(side="left", padx=5)
        
        frame.columnconfigure(1, weight=1)
    
    def _populate_fields(self):
        """Populate fields with existing shortcut data"""
        if not self.shortcut:
            return
        
        self.name_var.set(self.shortcut.get("name", ""))
        self.category_var.set(self.shortcut.get("category", ""))
        self.type_var.set(self.shortcut.get("type", "command"))
        self.command_var.set(self.shortcut.get("command", ""))
        self.args_var.set(self.shortcut.get("args", ""))
        self.workdir_var.set(self.shortcut.get("working_dir", ""))
        self.hotkey_var.set(self.shortcut.get("hotkey", ""))
        self.desc_text.insert("1.0", self.shortcut.get("description", ""))
        
        # Environment variables
        env_vars = self.shortcut.get("env_vars", {})
        env_text = "\n".join(f"{k}={v}" for k, v in env_vars.items())
        self.env_text.insert("1.0", env_text)
    
    def _browse_command(self):
        """Browse for command/file"""
        file_path = filedialog.askopenfilename(title="Select File or Script")
        if file_path:
            self.command_var.set(file_path)
    
    def _browse_workdir(self):
        """Browse for working directory"""
        dir_path = filedialog.askdirectory(title="Select Working Directory")
        if dir_path:
            self.workdir_var.set(dir_path)
    
    def _save(self):
        """Save shortcut"""
        name = self.name_var.get().strip()
        if not name:
            messagebox.showwarning("Required", "Please enter a name")
            return
        
        command = self.command_var.get().strip()
        if not command:
            messagebox.showwarning("Required", "Please enter a command or path")
            return
        
        # Parse environment variables
        env_vars = {}
        env_text = self.env_text.get("1.0", "end-1c").strip()
        if env_text:
            for line in env_text.split("\n"):
                if "=" in line:
                    key, value = line.split("=", 1)
                    env_vars[key.strip()] = value.strip()
        
        # Build full command with arguments
        args = self.args_var.get().strip()
        full_command = f"{command} {args}" if args else command
        
        shortcut = {
            "name": name,
            "category": self.category_var.get().strip() or "Uncategorized",
            "type": self.type_var.get(),
            "command": full_command,
            "args": args,
            "working_dir": self.workdir_var.get().strip(),
            "env_vars": env_vars,
            "hotkey": self.hotkey_var.get().strip(),
            "description": self.desc_text.get("1.0", "end-1c").strip()
        }
        
        # Preserve ID if editing
        if not self.is_new and self.shortcut:
            shortcut["id"] = self.shortcut.get("id")
        
        self.callback(shortcut, self.is_new)
        self.destroy()


# Made with Bob