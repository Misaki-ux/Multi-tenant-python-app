"""
Clipboard History Manager - Track and manage clipboard history
Store text, images, and files with search and favorites
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from typing import TYPE_CHECKING, List, Dict
import json
from pathlib import Path
from datetime import datetime
import threading
import time

if TYPE_CHECKING:
    from main import ToolkitApp


class ClipboardManager(ttk.Frame):
    """Clipboard history manager with search and favorites"""
    
    MAX_HISTORY = 500  # Maximum clipboard items to store
    
    def __init__(self, parent, app: 'ToolkitApp'):
        """Initialize clipboard manager"""
        super().__init__(parent)
        self.app = app
        self.username = app.current_user or "default"
        self.history_file = Path("data") / self.username / "clipboard_history.json"
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
        
        self.clipboard_history: List[Dict] = []
        self.monitoring = False
        self.monitor_thread = None
        self.last_clipboard = ""
        
        self._load_history()
        self._create_widgets()
        self._refresh_history_list()
    
    def _load_history(self):
        """Load clipboard history from file"""
        if self.history_file.exists():
            try:
                self.clipboard_history = json.loads(self.history_file.read_text())
            except Exception as e:
                print(f"Error loading clipboard history: {e}")
                self.clipboard_history = []
        else:
            self.clipboard_history = []
    
    def _save_history(self):
        """Save clipboard history to file"""
        try:
            self.history_file.write_text(json.dumps(self.clipboard_history, indent=2))
        except Exception as e:
            print(f"Error saving clipboard history: {e}")
    
    def _create_widgets(self):
        """Create clipboard manager widgets"""
        # Header
        header = ttk.Frame(self)
        header.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(header, text="← Back", command=self.app.show_dashboard, width=10).pack(side="left", padx=5)
        ttk.Label(header, text="📋 Clipboard Manager", font=("Segoe UI", 16, "bold")).pack(side="left", padx=10)
        
        # Toolbar
        toolbar = ttk.Frame(self)
        toolbar.pack(fill="x", padx=10, pady=5)
        
        # Monitor toggle
        self.monitor_btn = ttk.Button(
            toolbar,
            text="▶ Start Monitoring",
            command=self._toggle_monitoring,
            width=18
        )
        self.monitor_btn.pack(side="left", padx=2)
        
        ttk.Button(toolbar, text="🗑️ Clear History", command=self._clear_history, width=15).pack(side="left", padx=2)
        ttk.Button(toolbar, text="💾 Export", command=self._export_history, width=12).pack(side="left", padx=2)
        
        # Search
        search_frame = ttk.Frame(self)
        search_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(search_frame, text="Search:").pack(side="left", padx=5)
        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *args: self._filter_history())
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=40)
        search_entry.pack(side="left", padx=5)
        
        # Filter options
        ttk.Label(search_frame, text="Show:").pack(side="left", padx=(20, 5))
        self.filter_var = tk.StringVar(value="all")
        filter_combo = ttk.Combobox(search_frame, textvariable=self.filter_var, width=15, state="readonly")
        filter_combo['values'] = ["All", "Favorites", "Text Only", "Today", "This Week"]
        filter_combo.pack(side="left", padx=5)
        filter_combo.bind("<<ComboboxSelected>>", lambda e: self._filter_history())
        
        # Main content
        content = ttk.Frame(self)
        content.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Left panel - History list
        left_panel = ttk.LabelFrame(content, text="Clipboard History", padding=10)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        # History tree
        tree_frame = ttk.Frame(left_panel)
        tree_frame.pack(fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side="right", fill="y")
        
        self.history_tree = ttk.Treeview(
            tree_frame,
            columns=("time", "preview", "type", "size"),
            show="headings",
            yscrollcommand=scrollbar.set,
            selectmode="browse"
        )
        
        self.history_tree.heading("time", text="Time")
        self.history_tree.heading("preview", text="Preview")
        self.history_tree.heading("type", text="Type")
        self.history_tree.heading("size", text="Size")
        
        self.history_tree.column("time", width=150)
        self.history_tree.column("preview", width=300)
        self.history_tree.column("type", width=80)
        self.history_tree.column("size", width=80)
        
        self.history_tree.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.history_tree.yview)
        
        self.history_tree.bind("<<TreeviewSelect>>", self._on_item_select)
        self.history_tree.bind("<Double-Button-1>", lambda e: self._copy_to_clipboard())
        
        # Right panel - Preview and actions
        right_panel = ttk.Frame(content)
        right_panel.pack(side="right", fill="both", expand=True, padx=(5, 0))
        
        # Preview
        preview_frame = ttk.LabelFrame(right_panel, text="Preview", padding=10)
        preview_frame.pack(fill="both", expand=True, pady=(0, 5))
        
        self.preview_text = scrolledtext.ScrolledText(
            preview_frame,
            wrap=tk.WORD,
            width=40,
            height=20,
            font=("Consolas", 10)
        )
        self.preview_text.pack(fill="both", expand=True)
        
        # Actions
        actions_frame = ttk.LabelFrame(right_panel, text="Actions", padding=10)
        actions_frame.pack(fill="x", pady=(5, 0))
        
        ttk.Button(actions_frame, text="📋 Copy to Clipboard", command=self._copy_to_clipboard, width=20).pack(fill="x", pady=2)
        ttk.Button(actions_frame, text="⭐ Toggle Favorite", command=self._toggle_favorite, width=20).pack(fill="x", pady=2)
        ttk.Button(actions_frame, text="💾 Save to File", command=self._save_to_file, width=20).pack(fill="x", pady=2)
        ttk.Button(actions_frame, text="🗑️ Delete", command=self._delete_item, width=20).pack(fill="x", pady=2)
        
        # Item info
        self.info_label = ttk.Label(actions_frame, text="", font=("Segoe UI", 8), wraplength=250)
        self.info_label.pack(pady=(10, 0))
        
        # Status bar
        self.status_label = ttk.Label(self, text="Ready - Monitoring stopped", relief="sunken")
        self.status_label.pack(fill="x", padx=10, pady=5)
    
    def _toggle_monitoring(self):
        """Toggle clipboard monitoring"""
        if self.monitoring:
            self._stop_monitoring()
        else:
            self._start_monitoring()
    
    def _start_monitoring(self):
        """Start monitoring clipboard"""
        self.monitoring = True
        self.monitor_btn.config(text="⏸ Stop Monitoring")
        self.status_label.config(text="Monitoring clipboard...")
        
        # Start monitor thread
        self.monitor_thread = threading.Thread(target=self._monitor_clipboard, daemon=True)
        self.monitor_thread.start()
    
    def _stop_monitoring(self):
        """Stop monitoring clipboard"""
        self.monitoring = False
        self.monitor_btn.config(text="▶ Start Monitoring")
        self.status_label.config(text="Monitoring stopped")
    
    def _monitor_clipboard(self):
        """Monitor clipboard in background thread"""
        while self.monitoring:
            try:
                # Get current clipboard content
                current = self.clipboard_get()
                
                # Check if changed
                if current != self.last_clipboard and current.strip():
                    self.last_clipboard = current
                    
                    # Add to history
                    self._add_to_history(current)
                    
                    # Update UI
                    self.after(0, self._refresh_history_list)
                
            except tk.TclError:
                # Clipboard empty or contains non-text data
                pass
            except Exception as e:
                print(f"Clipboard monitor error: {e}")
            
            time.sleep(1)  # Check every second
    
    def _add_to_history(self, content: str):
        """Add item to clipboard history"""
        # Check if already exists (avoid duplicates)
        for item in self.clipboard_history:
            if item.get("content") == content:
                # Update timestamp
                item["timestamp"] = datetime.now().isoformat()
                item["count"] = item.get("count", 1) + 1
                self._save_history()
                return
        
        # Create new item
        item = {
            "id": len(self.clipboard_history),
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "type": "text",
            "size": len(content),
            "favorite": False,
            "count": 1
        }
        
        # Add to beginning
        self.clipboard_history.insert(0, item)
        
        # Limit history size
        if len(self.clipboard_history) > self.MAX_HISTORY:
            # Remove non-favorites from end
            self.clipboard_history = [
                item for item in self.clipboard_history[:self.MAX_HISTORY]
                if item.get("favorite", False)
            ] + self.clipboard_history[:self.MAX_HISTORY]
            self.clipboard_history = self.clipboard_history[:self.MAX_HISTORY]
        
        self._save_history()
    
    def _refresh_history_list(self):
        """Refresh history list display"""
        self._filter_history()
    
    def _filter_history(self):
        """Filter history based on search and filter"""
        # Clear tree
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        
        search_text = self.search_var.get().lower()
        filter_type = self.filter_var.get().lower()
        
        # Filter items
        filtered = []
        for item in self.clipboard_history:
            # Filter by type
            if filter_type == "favorites" and not item.get("favorite", False):
                continue
            elif filter_type == "text only" and item.get("type") != "text":
                continue
            elif filter_type == "today":
                item_date = datetime.fromisoformat(item["timestamp"]).date()
                if item_date != datetime.now().date():
                    continue
            elif filter_type == "this week":
                item_date = datetime.fromisoformat(item["timestamp"])
                days_ago = (datetime.now() - item_date).days
                if days_ago > 7:
                    continue
            
            # Search filter
            if search_text:
                content = item.get("content", "").lower()
                if search_text not in content:
                    continue
            
            filtered.append(item)
        
        # Populate tree
        for item in filtered:
            timestamp = datetime.fromisoformat(item["timestamp"]).strftime("%Y-%m-%d %H:%M:%S")
            content = item.get("content", "")
            preview = content[:50] + "..." if len(content) > 50 else content
            preview = preview.replace("\n", " ").replace("\r", "")
            
            # Add favorite indicator
            if item.get("favorite", False):
                preview = "⭐ " + preview
            
            item_type = item.get("type", "text")
            size = f"{item.get('size', 0)} chars"
            
            self.history_tree.insert("", "end", values=(timestamp, preview, item_type, size), tags=(item["id"],))
        
        self.status_label.config(text=f"Showing {len(filtered)} of {len(self.clipboard_history)} items")
    
    def _on_item_select(self, event):
        """Handle item selection"""
        selection = self.history_tree.selection()
        if not selection:
            return
        
        item_data = self.history_tree.item(selection[0])
        item_id = int(item_data['tags'][0])
        
        # Find item
        item = next((i for i in self.clipboard_history if i["id"] == item_id), None)
        if item:
            # Show preview
            self.preview_text.delete("1.0", tk.END)
            self.preview_text.insert("1.0", item.get("content", ""))
            
            # Show info
            timestamp = datetime.fromisoformat(item["timestamp"]).strftime("%Y-%m-%d %H:%M:%S")
            count = item.get("count", 1)
            favorite = "Yes" if item.get("favorite", False) else "No"
            
            info = f"Time: {timestamp}\nSize: {item.get('size', 0)} chars\nCopied: {count} times\nFavorite: {favorite}"
            self.info_label.config(text=info)
    
    def _copy_to_clipboard(self):
        """Copy selected item to clipboard"""
        selection = self.history_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an item")
            return
        
        item_data = self.history_tree.item(selection[0])
        item_id = int(item_data['tags'][0])
        
        item = next((i for i in self.clipboard_history if i["id"] == item_id), None)
        if item:
            content = item.get("content", "")
            self.clipboard_clear()
            self.clipboard_append(content)
            self.last_clipboard = content  # Prevent re-adding
            messagebox.showinfo("Copied", "Content copied to clipboard")
    
    def _toggle_favorite(self):
        """Toggle favorite status of selected item"""
        selection = self.history_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an item")
            return
        
        item_data = self.history_tree.item(selection[0])
        item_id = int(item_data['tags'][0])
        
        for item in self.clipboard_history:
            if item["id"] == item_id:
                item["favorite"] = not item.get("favorite", False)
                self._save_history()
                self._refresh_history_list()
                break
    
    def _save_to_file(self):
        """Save selected item to file"""
        selection = self.history_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an item")
            return
        
        item_data = self.history_tree.item(selection[0])
        item_id = int(item_data['tags'][0])
        
        item = next((i for i in self.clipboard_history if i["id"] == item_id), None)
        if item:
            from tkinter import filedialog
            
            file_path = filedialog.asksaveasfilename(
                title="Save Content",
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
            )
            
            if file_path:
                try:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(item.get("content", ""))
                    messagebox.showinfo("Saved", "Content saved successfully")
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to save:\n{str(e)}")
    
    def _delete_item(self):
        """Delete selected item"""
        selection = self.history_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an item")
            return
        
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this item?"):
            item_data = self.history_tree.item(selection[0])
            item_id = int(item_data['tags'][0])
            
            self.clipboard_history = [i for i in self.clipboard_history if i["id"] != item_id]
            self._save_history()
            self._refresh_history_list()
            
            # Clear preview
            self.preview_text.delete("1.0", tk.END)
            self.info_label.config(text="")
    
    def _clear_history(self):
        """Clear all clipboard history"""
        if messagebox.askyesno(
            "Clear History",
            "Are you sure you want to clear all clipboard history?\n\nFavorites will be kept."
        ):
            # Keep only favorites
            self.clipboard_history = [i for i in self.clipboard_history if i.get("favorite", False)]
            self._save_history()
            self._refresh_history_list()
            
            # Clear preview
            self.preview_text.delete("1.0", tk.END)
            self.info_label.config(text="")
    
    def _export_history(self):
        """Export clipboard history to file"""
        if not self.clipboard_history:
            messagebox.showwarning("No History", "No clipboard history to export")
            return
        
        from tkinter import filedialog
        
        file_path = filedialog.asksaveasfilename(
            title="Export Clipboard History",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                if file_path.endswith('.json'):
                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump(self.clipboard_history, f, indent=2)
                else:
                    # Export as text
                    with open(file_path, 'w', encoding='utf-8') as f:
                        for item in self.clipboard_history:
                            timestamp = datetime.fromisoformat(item["timestamp"]).strftime("%Y-%m-%d %H:%M:%S")
                            f.write(f"=== {timestamp} ===\n")
                            f.write(item.get("content", ""))
                            f.write("\n\n")
                
                messagebox.showinfo("Exported", f"Exported {len(self.clipboard_history)} items")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export:\n{str(e)}")


# Made with Bob