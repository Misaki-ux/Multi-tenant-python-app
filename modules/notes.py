"""
Notes & Snippets Module
Quick markdown-like notes with tags and search
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING
import uuid
from datetime import datetime

if TYPE_CHECKING:
    from main import ToolkitApp


class NotesManager(ttk.Frame):
    """Notes and snippets manager"""
    
    def __init__(self, parent, app: 'ToolkitApp'):
        """
        Initialize notes manager
        
        Args:
            parent: Parent widget
            app: Main application instance
        """
        super().__init__(parent)
        self.app = app
        self.vault = app.vault
        
        # Load notes
        self.notes_data = self.vault.load_encrypted_file("notes.json") if self.vault else {}
        if "notes" not in self.notes_data:
            self.notes_data = {"notes": []}
        
        self.selected_id = None
        
        self._create_widgets()
        self._refresh_list()
    
    def _create_widgets(self):
        """Create notes manager widgets"""
        # Header
        header = ttk.Frame(self)
        header.pack(fill="x", padx=10, pady=10)
        
        back_btn = ttk.Button(header, text="← Back", command=self.app.show_dashboard, width=10)
        back_btn.pack(side="left")
        
        title_label = ttk.Label(header, text="📝 Notes & Snippets", font=("Segoe UI", 16, "bold"))
        title_label.pack(side="left", padx=20)
        
        # Main container
        main_container = ttk.Frame(self)
        main_container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Left panel - Notes list
        left_panel = ttk.Frame(main_container)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        # Search and filter
        search_frame = ttk.Frame(left_panel)
        search_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(search_frame, text="Search:").pack(side="left", padx=(0, 5))
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *args: self._refresh_list())
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var)
        search_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        add_btn = ttk.Button(search_frame, text="+ New", command=self._new_note, width=10)
        add_btn.pack(side="left")
        
        # Notes list
        list_frame = ttk.Frame(left_panel)
        list_frame.pack(fill="both", expand=True)
        
        columns = ("title", "tags", "modified")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        
        self.tree.heading("title", text="Title")
        self.tree.heading("tags", text="Tags")
        self.tree.heading("modified", text="Modified")
        
        self.tree.column("title", width=200)
        self.tree.column("tags", width=150)
        self.tree.column("modified", width=120)
        
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        
        # Right panel - Note editor
        right_panel = ttk.Frame(main_container, relief="raised", borderwidth=2)
        right_panel.pack(side="right", fill="both", expand=True, padx=(5, 0))
        
        editor_inner = ttk.Frame(right_panel, padding=15)
        editor_inner.pack(fill="both", expand=True)
        
        ttk.Label(editor_inner, text="Note Editor", font=("Segoe UI", 12, "bold")).pack(pady=(0, 15))
        
        # Title
        ttk.Label(editor_inner, text="Title:").pack(anchor="w", pady=(5, 2))
        self.title_var = tk.StringVar()
        self.title_entry = ttk.Entry(editor_inner, textvariable=self.title_var, font=("Segoe UI", 11))
        self.title_entry.pack(fill="x", pady=(0, 10))
        
        # Tags
        ttk.Label(editor_inner, text="Tags (comma-separated):").pack(anchor="w", pady=(5, 2))
        self.tags_var = tk.StringVar()
        self.tags_entry = ttk.Entry(editor_inner, textvariable=self.tags_var)
        self.tags_entry.pack(fill="x", pady=(0, 10))
        
        # Pinned checkbox
        self.pinned_var = tk.BooleanVar()
        ttk.Checkbutton(editor_inner, text="📌 Pin this note", variable=self.pinned_var).pack(anchor="w", pady=(0, 10))
        
        # Content
        ttk.Label(editor_inner, text="Content:").pack(anchor="w", pady=(5, 2))
        
        content_frame = ttk.Frame(editor_inner)
        content_frame.pack(fill="both", expand=True, pady=(0, 15))
        
        self.content_text = tk.Text(content_frame, wrap="word", font=("Consolas", 10))
        content_scrollbar = ttk.Scrollbar(content_frame, command=self.content_text.yview)
        self.content_text.configure(yscrollcommand=content_scrollbar.set)
        
        self.content_text.pack(side="left", fill="both", expand=True)
        content_scrollbar.pack(side="right", fill="y")
        
        # Action buttons
        btn_frame = ttk.Frame(editor_inner)
        btn_frame.pack(fill="x", pady=10)
        
        self.save_btn = ttk.Button(btn_frame, text="💾 Save", command=self._save_note, width=12)
        self.save_btn.pack(side="left", padx=2)
        
        self.delete_btn = ttk.Button(btn_frame, text="🗑 Delete", command=self._delete_note, width=12, state="disabled")
        self.delete_btn.pack(side="left", padx=2)
        
        ttk.Button(btn_frame, text="🔄 Clear", command=self._clear_editor, width=12).pack(side="left", padx=2)
    
    def _refresh_list(self):
        """Refresh notes list"""
        # Clear tree
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        search_term = self.search_var.get().lower()
        
        # Sort: pinned first, then by modified date
        sorted_notes = sorted(
            self.notes_data["notes"],
            key=lambda n: (not n.get("pinned", False), n.get("modified", "")),
            reverse=True
        )
        
        for note in sorted_notes:
            title = note.get("title", "Untitled")
            tags = ", ".join(note.get("tags", []))
            
            # Filter by search
            if search_term:
                if search_term not in title.lower() and search_term not in tags.lower():
                    content = note.get("content", "")
                    if search_term not in content.lower():
                        continue
            
            modified = note.get("modified", "")[:10]
            
            # Add pin indicator
            if note.get("pinned", False):
                title = "📌 " + title
            
            self.tree.insert("", "end", iid=note["id"], values=(title, tags, modified))
    
    def _on_select(self, event):
        """Handle note selection"""
        selection = self.tree.selection()
        if not selection:
            return
        
        note_id = selection[0]
        self.selected_id = note_id
        
        # Find note
        note = None
        for n in self.notes_data["notes"]:
            if n["id"] == note_id:
                note = n
                break
        
        if note:
            self.title_var.set(note.get("title", ""))
            self.tags_var.set(", ".join(note.get("tags", [])))
            self.pinned_var.set(note.get("pinned", False))
            
            self.content_text.delete("1.0", tk.END)
            self.content_text.insert("1.0", note.get("content", ""))
            
            self.delete_btn.config(state="normal")
    
    def _new_note(self):
        """Create new note"""
        self._clear_editor()
        self.title_entry.focus()
    
    def _clear_editor(self):
        """Clear editor fields"""
        self.selected_id = None
        self.title_var.set("")
        self.tags_var.set("")
        self.pinned_var.set(False)
        self.content_text.delete("1.0", tk.END)
        self.delete_btn.config(state="disabled")
    
    def _save_note(self):
        """Save note"""
        title = self.title_var.get().strip()
        tags_str = self.tags_var.get().strip()
        content = self.content_text.get("1.0", tk.END).strip()
        pinned = self.pinned_var.get()
        
        if not title:
            messagebox.showwarning("Required", "Title is required")
            return
        
        # Parse tags
        tags = [t.strip() for t in tags_str.split(",") if t.strip()]
        
        # Create or update note
        if self.selected_id:
            # Update existing
            for note in self.notes_data["notes"]:
                if note["id"] == self.selected_id:
                    note["title"] = title
                    note["tags"] = tags
                    note["content"] = content
                    note["pinned"] = pinned
                    note["modified"] = datetime.now().isoformat()
                    break
        else:
            # Create new
            note = {
                "id": str(uuid.uuid4()),
                "title": title,
                "tags": tags,
                "content": content,
                "pinned": pinned,
                "created": datetime.now().isoformat(),
                "modified": datetime.now().isoformat()
            }
            self.notes_data["notes"].append(note)
            self.selected_id = note["id"]
        
        # Save to vault
        if self.vault and self.vault.save_encrypted_file("notes.json", self.notes_data):
            messagebox.showinfo("Success", "Note saved successfully")
            self._refresh_list()
            # Select the saved note
            self.tree.selection_set(self.selected_id)
            self.delete_btn.config(state="normal")
        else:
            messagebox.showerror("Error", "Failed to save note")
    
    def _delete_note(self):
        """Delete selected note"""
        if not self.selected_id:
            return
        
        if not messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this note?"):
            return
        
        # Remove note
        self.notes_data["notes"] = [n for n in self.notes_data["notes"] if n["id"] != self.selected_id]
        
        # Save
        if self.vault and self.vault.save_encrypted_file("notes.json", self.notes_data):
            messagebox.showinfo("Success", "Note deleted")
            self._clear_editor()
            self._refresh_list()
        else:
            messagebox.showerror("Error", "Failed to delete note")

# Made with Bob
