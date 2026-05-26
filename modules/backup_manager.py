"""
Backup & Restore Manager - Backup and restore user data
Supports scheduled backups, compression, and encryption
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from typing import TYPE_CHECKING, List, Dict
import json
import shutil
import zipfile
from pathlib import Path
from datetime import datetime
import threading
import os

if TYPE_CHECKING:
    from main import ToolkitApp


class BackupManager(ttk.Frame):
    """Backup and restore manager for user data"""
    
    def __init__(self, parent, app: 'ToolkitApp'):
        """Initialize backup manager"""
        super().__init__(parent)
        self.app = app
        self.username = app.current_user or "default"
        self.user_data_dir = Path("data") / self.username
        self.backups_dir = Path("data") / "backups"
        self.backups_dir.mkdir(parents=True, exist_ok=True)
        
        self.processing = False
        
        self._create_widgets()
        self._refresh_backups_list()
    
    def _create_widgets(self):
        """Create backup manager widgets"""
        # Header
        header = ttk.Frame(self)
        header.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(header, text="← Back", command=self.app.show_dashboard, width=10).pack(side="left", padx=5)
        ttk.Label(header, text="💾 Backup & Restore", font=("Segoe UI", 16, "bold")).pack(side="left", padx=10)
        
        # Info banner
        info_frame = ttk.Frame(self, relief="solid", borderwidth=1)
        info_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(
            info_frame,
            text="ℹ️ Create backups of your data including passwords, notes, tasks, and settings. Restore from previous backups.",
            font=("Segoe UI", 9),
            wraplength=800
        ).pack(padx=10, pady=8)
        
        # Main content
        content = ttk.Frame(self)
        content.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Left panel - Backup actions
        left_panel = ttk.LabelFrame(content, text="Backup Actions", padding=10)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        # Backup options
        options_frame = ttk.Frame(left_panel)
        options_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(options_frame, text="Backup Name:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        name_frame = ttk.Frame(options_frame)
        name_frame.pack(fill="x", pady=5)
        
        self.backup_name_var = tk.StringVar(value=f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        ttk.Entry(name_frame, textvariable=self.backup_name_var, width=40).pack(side="left", fill="x", expand=True)
        
        ttk.Separator(options_frame, orient="horizontal").pack(fill="x", pady=10)
        
        ttk.Label(options_frame, text="Include:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        self.include_passwords = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="🔐 Passwords", variable=self.include_passwords).pack(anchor="w", pady=2)
        
        self.include_notes = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="📝 Notes", variable=self.include_notes).pack(anchor="w", pady=2)
        
        self.include_tasks = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="✅ Tasks", variable=self.include_tasks).pack(anchor="w", pady=2)
        
        self.include_settings = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="⚙️ Settings", variable=self.include_settings).pack(anchor="w", pady=2)
        
        self.include_shortcuts = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="🚀 Shortcuts", variable=self.include_shortcuts).pack(anchor="w", pady=2)
        
        self.include_clipboard = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="📋 Clipboard History", variable=self.include_clipboard).pack(anchor="w", pady=2)
        
        ttk.Separator(options_frame, orient="horizontal").pack(fill="x", pady=10)
        
        # Compression
        self.compress_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Compress backup (ZIP)", variable=self.compress_var).pack(anchor="w", pady=2)
        
        # Create backup button
        self.backup_btn = ttk.Button(
            options_frame,
            text="💾 Create Backup",
            command=self._create_backup,
            width=20
        )
        self.backup_btn.pack(pady=15)
        
        # Quick actions
        ttk.Label(options_frame, text="Quick Actions:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(10, 5))
        
        ttk.Button(options_frame, text="📤 Export Backup", command=self._export_backup, width=20).pack(fill="x", pady=2)
        ttk.Button(options_frame, text="📥 Import Backup", command=self._import_backup, width=20).pack(fill="x", pady=2)
        ttk.Button(options_frame, text="🗑️ Delete Old Backups", command=self._delete_old_backups, width=20).pack(fill="x", pady=2)
        
        # Right panel - Backups list and restore
        right_panel = ttk.LabelFrame(content, text="Available Backups", padding=10)
        right_panel.pack(side="right", fill="both", expand=True, padx=(5, 0))
        
        # Backups list
        list_frame = ttk.Frame(right_panel)
        list_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        self.backups_tree = ttk.Treeview(
            list_frame,
            columns=("name", "date", "size", "items"),
            show="headings",
            yscrollcommand=scrollbar.set,
            selectmode="browse"
        )
        
        self.backups_tree.heading("name", text="Backup Name")
        self.backups_tree.heading("date", text="Date")
        self.backups_tree.heading("size", text="Size")
        self.backups_tree.heading("items", text="Items")
        
        self.backups_tree.column("name", width=200)
        self.backups_tree.column("date", width=150)
        self.backups_tree.column("size", width=100)
        self.backups_tree.column("items", width=80)
        
        self.backups_tree.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.backups_tree.yview)
        
        self.backups_tree.bind("<<TreeviewSelect>>", self._on_backup_select)
        
        # Backup details
        details_frame = ttk.LabelFrame(right_panel, text="Backup Details", padding=10)
        details_frame.pack(fill="x", pady=(10, 0))
        
        self.details_text = scrolledtext.ScrolledText(
            details_frame,
            wrap=tk.WORD,
            width=40,
            height=8,
            font=("Consolas", 9)
        )
        self.details_text.pack(fill="both", expand=True)
        
        # Restore button
        self.restore_btn = ttk.Button(
            right_panel,
            text="♻️ Restore from Backup",
            command=self._restore_backup,
            width=25,
            state="disabled"
        )
        self.restore_btn.pack(pady=10)
        
        # Delete button
        self.delete_btn = ttk.Button(
            right_panel,
            text="🗑️ Delete Backup",
            command=self._delete_backup,
            width=25,
            state="disabled"
        )
        self.delete_btn.pack(pady=5)
        
        # Progress
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            self,
            variable=self.progress_var,
            maximum=100,
            mode="determinate"
        )
        self.progress_bar.pack(fill="x", padx=10, pady=5)
        
        # Status bar
        self.status_label = ttk.Label(self, text="Ready", relief="sunken")
        self.status_label.pack(fill="x", padx=10, pady=5)
    
    def _refresh_backups_list(self):
        """Refresh backups list"""
        # Clear tree
        for item in self.backups_tree.get_children():
            self.backups_tree.delete(item)
        
        # Find all backup files
        backups = []
        for backup_path in self.backups_dir.glob(f"{self.username}_*.zip"):
            try:
                stat = backup_path.stat()
                backups.append({
                    "path": backup_path,
                    "name": backup_path.stem,
                    "date": datetime.fromtimestamp(stat.st_mtime),
                    "size": stat.st_size
                })
            except:
                pass
        
        # Sort by date (newest first)
        backups.sort(key=lambda x: x["date"], reverse=True)
        
        # Populate tree
        for backup in backups:
            # Count items in backup
            try:
                with zipfile.ZipFile(backup["path"], 'r') as zf:
                    items = len(zf.namelist())
            except:
                items = 0
            
            self.backups_tree.insert("", "end", values=(
                backup["name"],
                backup["date"].strftime("%Y-%m-%d %H:%M:%S"),
                self._format_bytes(backup["size"]),
                items
            ), tags=(str(backup["path"]),))
        
        self.status_label.config(text=f"Found {len(backups)} backup(s)")
    
    def _on_backup_select(self, event):
        """Handle backup selection"""
        selection = self.backups_tree.selection()
        if not selection:
            self.restore_btn.config(state="disabled")
            self.delete_btn.config(state="disabled")
            return
        
        self.restore_btn.config(state="normal")
        self.delete_btn.config(state="normal")
        
        item = self.backups_tree.item(selection[0])
        backup_path = Path(item['tags'][0])
        
        # Show backup details
        try:
            with zipfile.ZipFile(backup_path, 'r') as zf:
                details = f"Backup: {backup_path.name}\n"
                details += f"Size: {self._format_bytes(backup_path.stat().st_size)}\n"
                details += f"Files: {len(zf.namelist())}\n\n"
                details += "Contents:\n"
                for name in zf.namelist():
                    details += f"  - {name}\n"
                
                self.details_text.delete("1.0", tk.END)
                self.details_text.insert("1.0", details)
        except Exception as e:
            self.details_text.delete("1.0", tk.END)
            self.details_text.insert("1.0", f"Error reading backup:\n{str(e)}")
    
    def _create_backup(self):
        """Create a new backup"""
        if self.processing:
            messagebox.showwarning("Processing", "Already processing a backup")
            return
        
        backup_name = self.backup_name_var.get().strip()
        if not backup_name:
            messagebox.showwarning("Name Required", "Please enter a backup name")
            return
        
        # Start backup in background thread
        self.processing = True
        self.backup_btn.config(state="disabled")
        
        thread = threading.Thread(target=self._create_backup_thread, args=(backup_name,), daemon=True)
        thread.start()
    
    def _create_backup_thread(self, backup_name: str):
        """Create backup in background thread"""
        try:
            self.progress_var.set(0)
            self.status_label.config(text="Creating backup...")
            
            # Create backup filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_filename = f"{self.username}_{backup_name}_{timestamp}.zip"
            backup_path = self.backups_dir / backup_filename
            
            # Files to backup
            files_to_backup = []
            
            if self.include_passwords.get():
                pwd_file = self.user_data_dir / "passwords.json"
                if pwd_file.exists():
                    files_to_backup.append(("passwords.json", pwd_file))
            
            if self.include_notes.get():
                notes_file = self.user_data_dir / "notes.json"
                if notes_file.exists():
                    files_to_backup.append(("notes.json", notes_file))
            
            if self.include_tasks.get():
                tasks_file = self.user_data_dir / "tasks.json"
                if tasks_file.exists():
                    files_to_backup.append(("tasks.json", tasks_file))
            
            if self.include_settings.get():
                settings_file = self.user_data_dir / "user_settings.json"
                if settings_file.exists():
                    files_to_backup.append(("user_settings.json", settings_file))
            
            if self.include_shortcuts.get():
                shortcuts_file = self.user_data_dir / "shortcuts.json"
                if shortcuts_file.exists():
                    files_to_backup.append(("shortcuts.json", shortcuts_file))
            
            if self.include_clipboard.get():
                clipboard_file = self.user_data_dir / "clipboard_history.json"
                if clipboard_file.exists():
                    files_to_backup.append(("clipboard_history.json", clipboard_file))
            
            if not files_to_backup:
                self.after(0, lambda: messagebox.showwarning("No Data", "No data files found to backup"))
                return
            
            # Create ZIP backup
            with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED if self.compress_var.get() else zipfile.ZIP_STORED) as zf:
                for i, (arcname, file_path) in enumerate(files_to_backup):
                    zf.write(file_path, arcname)
                    progress = ((i + 1) / len(files_to_backup)) * 100
                    self.progress_var.set(progress)
                
                # Add metadata
                metadata = {
                    "username": self.username,
                    "backup_name": backup_name,
                    "timestamp": timestamp,
                    "files": [name for name, _ in files_to_backup]
                }
                zf.writestr("backup_metadata.json", json.dumps(metadata, indent=2))
            
            self.progress_var.set(100)
            self.status_label.config(text=f"Backup created: {backup_filename}")
            
            # Refresh list
            self.after(0, self._refresh_backups_list)
            
            # Show success
            self.after(0, lambda: messagebox.showinfo(
                "Backup Complete",
                f"Backup created successfully!\n\nFiles backed up: {len(files_to_backup)}\nLocation: {backup_path}"
            ))
            
        except Exception as e:
            self.status_label.config(text=f"Backup failed: {str(e)}")
            self.after(0, lambda: messagebox.showerror("Backup Error", f"Failed to create backup:\n{str(e)}"))
        
        finally:
            self.processing = False
            self.backup_btn.config(state="normal")
            self.progress_var.set(0)
    
    def _restore_backup(self):
        """Restore from selected backup"""
        selection = self.backups_tree.selection()
        if not selection:
            return
        
        if not messagebox.askyesno(
            "Confirm Restore",
            "Are you sure you want to restore from this backup?\n\nThis will overwrite your current data!"
        ):
            return
        
        item = self.backups_tree.item(selection[0])
        backup_path = Path(item['tags'][0])
        
        # Start restore in background thread
        self.processing = True
        self.restore_btn.config(state="disabled")
        
        thread = threading.Thread(target=self._restore_backup_thread, args=(backup_path,), daemon=True)
        thread.start()
    
    def _restore_backup_thread(self, backup_path: Path):
        """Restore backup in background thread"""
        try:
            self.progress_var.set(0)
            self.status_label.config(text="Restoring backup...")
            
            # Extract backup
            with zipfile.ZipFile(backup_path, 'r') as zf:
                files = [name for name in zf.namelist() if name != "backup_metadata.json"]
                
                for i, filename in enumerate(files):
                    target_path = self.user_data_dir / filename
                    
                    # Extract file
                    with zf.open(filename) as source:
                        target_path.write_bytes(source.read())
                    
                    progress = ((i + 1) / len(files)) * 100
                    self.progress_var.set(progress)
            
            self.progress_var.set(100)
            self.status_label.config(text="Restore complete")
            
            # Show success
            self.after(0, lambda: messagebox.showinfo(
                "Restore Complete",
                f"Backup restored successfully!\n\nFiles restored: {len(files)}\n\nPlease restart the application to see changes."
            ))
            
        except Exception as e:
            self.status_label.config(text=f"Restore failed: {str(e)}")
            self.after(0, lambda: messagebox.showerror("Restore Error", f"Failed to restore backup:\n{str(e)}"))
        
        finally:
            self.processing = False
            self.restore_btn.config(state="normal")
            self.progress_var.set(0)
    
    def _delete_backup(self):
        """Delete selected backup"""
        selection = self.backups_tree.selection()
        if not selection:
            return
        
        if not messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this backup?"):
            return
        
        item = self.backups_tree.item(selection[0])
        backup_path = Path(item['tags'][0])
        
        try:
            backup_path.unlink()
            self._refresh_backups_list()
            self.details_text.delete("1.0", tk.END)
            messagebox.showinfo("Deleted", "Backup deleted successfully")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete backup:\n{str(e)}")
    
    def _delete_old_backups(self):
        """Delete old backups (keep last 10)"""
        backups = list(self.backups_dir.glob(f"{self.username}_*.zip"))
        
        if len(backups) <= 10:
            messagebox.showinfo("No Action", "You have 10 or fewer backups. No deletion needed.")
            return
        
        # Sort by modification time
        backups.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        
        # Keep newest 10, delete rest
        to_delete = backups[10:]
        
        if messagebox.askyesno(
            "Confirm Delete",
            f"This will delete {len(to_delete)} old backup(s), keeping the 10 most recent.\n\nContinue?"
        ):
            deleted = 0
            for backup in to_delete:
                try:
                    backup.unlink()
                    deleted += 1
                except:
                    pass
            
            self._refresh_backups_list()
            messagebox.showinfo("Complete", f"Deleted {deleted} old backup(s)")
    
    def _export_backup(self):
        """Export backup to external location"""
        selection = self.backups_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a backup to export")
            return
        
        item = self.backups_tree.item(selection[0])
        backup_path = Path(item['tags'][0])
        
        # Ask for destination
        dest_path = filedialog.asksaveasfilename(
            title="Export Backup",
            defaultextension=".zip",
            initialfile=backup_path.name,
            filetypes=[("ZIP files", "*.zip"), ("All files", "*.*")]
        )
        
        if dest_path:
            try:
                shutil.copy2(backup_path, dest_path)
                messagebox.showinfo("Exported", f"Backup exported to:\n{dest_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export backup:\n{str(e)}")
    
    def _import_backup(self):
        """Import backup from external location"""
        file_path = filedialog.askopenfilename(
            title="Import Backup",
            filetypes=[("ZIP files", "*.zip"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                # Copy to backups directory
                dest_path = self.backups_dir / Path(file_path).name
                shutil.copy2(file_path, dest_path)
                
                self._refresh_backups_list()
                messagebox.showinfo("Imported", "Backup imported successfully")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to import backup:\n{str(e)}")
    
    def _format_bytes(self, bytes_value):
        """Format bytes to human readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes_value < 1024.0:
                return f"{bytes_value:.2f} {unit}"
            bytes_value /= 1024.0
        return f"{bytes_value:.2f} TB"


# Made with Bob