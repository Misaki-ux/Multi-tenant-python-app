"""
Universal Search Module
Instant search across notes, files, snippets, clipboard, OCR history, vaults
"""

import tkinter as tk
from tkinter import ttk
from pathlib import Path
from typing import List, Dict, Optional
import json
import re


class SearchResult:
    """Represents a search result"""
    
    def __init__(self, source: str, title: str, content: str, path: str = ""):
        self.source = source  # "notes", "files", "snippets", "clipboard", "ocr", "vaults"
        self.title = title
        self.content = content
        self.path = path
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "source": self.source,
            "title": self.title,
            "content": self.content,
            "path": self.path
        }


class UniversalSearch(ttk.Frame):
    """Universal search UI"""
    
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.search_results: List[SearchResult] = []
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the universal search UI"""
        # Main container
        container = ttk.Frame(self, padding=20)
        container.pack(fill="both", expand=True)
        
        # Header
        header = ttk.Frame(container)
        header.pack(fill="x", pady=(0, 20))
        
        title = tk.Label(header, text="🔍 Universal Search", 
                       font=("Segoe UI", 24, "bold"),
                       bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                       fg="white" if self.app.settings.get("theme") == "dark" else "black")
        title.pack(side="left")
        
        # Back button
        back_btn = ttk.Button(header, text="← Back", command=self.app.show_dashboard)
        back_btn.pack(side="right")
        
        # Search box
        search_frame = ttk.LabelFrame(container, text="Search", padding=15)
        search_frame.pack(fill="x", pady=(0, 15))
        
        # Search input
        input_frame = ttk.Frame(search_frame)
        input_frame.pack(fill="x", pady=5)
        
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self._on_search_change)
        
        search_entry = ttk.Entry(input_frame, textvariable=self.search_var, font=("Segoe UI", 12))
        search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        search_entry.bind("<Return>", lambda e: self._perform_search())
        
        ttk.Button(input_frame, text="🔍 Search", 
                 command=self._perform_search).pack(side="left")
        
        # Search options
        options_frame = ttk.Frame(search_frame)
        options_frame.pack(fill="x", pady=10)
        
        # Source filters
        self.search_notes = tk.BooleanVar(value=True)
        self.search_files = tk.BooleanVar(value=True)
        self.search_snippets = tk.BooleanVar(value=True)
        self.search_clipboard = tk.BooleanVar(value=True)
        self.search_ocr = tk.BooleanVar(value=True)
        self.search_vaults = tk.BooleanVar(value=True)
        
        ttk.Checkbutton(options_frame, text="Notes", variable=self.search_notes).pack(side="left", padx=5)
        ttk.Checkbutton(options_frame, text="Files", variable=self.search_files).pack(side="left", padx=5)
        ttk.Checkbutton(options_frame, text="Snippets", variable=self.search_snippets).pack(side="left", padx=5)
        ttk.Checkbutton(options_frame, text="Clipboard", variable=self.search_clipboard).pack(side="left", padx=5)
        ttk.Checkbutton(options_frame, text="OCR History", variable=self.search_ocr).pack(side="left", padx=5)
        ttk.Checkbutton(options_frame, text="Vaults", variable=self.search_vaults).pack(side="left", padx=5)
        
        # Results
        results_frame = ttk.LabelFrame(container, text="Results", padding=15)
        results_frame.pack(fill="both", expand=True)
        
        # Treeview for results
        columns = ("source", "title", "preview")
        self.results_tree = ttk.Treeview(results_frame, columns=columns, show="headings", height=15)
        
        self.results_tree.heading("source", text="Source")
        self.results_tree.heading("title", text="Title")
        self.results_tree.heading("preview", text="Preview")
        
        self.results_tree.column("source", width=100)
        self.results_tree.column("title", width=200)
        self.results_tree.column("preview", width=400)
        
        scrollbar = ttk.Scrollbar(results_frame, orient="vertical", command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=scrollbar.set)
        
        self.results_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Result details
        details_frame = ttk.LabelFrame(container, text="Details", padding=15)
        details_frame.pack(fill="both", expand=True, pady=(15, 0))
        
        self.details_text = tk.Text(details_frame, height=6, 
                                   font=("Segoe UI", 9),
                                   bg="#2b2b2b" if self.app.settings.get("theme") == "dark" else "white",
                                   fg="white" if self.app.settings.get("theme") == "dark" else "black",
                                   wrap=tk.WORD)
        self.details_text.pack(fill="both", expand=True)
        
        # Bind selection
        self.results_tree.bind("<<TreeviewSelect>>", self.on_result_select)
        
        # Status
        self.status_label = tk.Label(container, text="Ready to search",
                                    font=("Segoe UI", 9),
                                    bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                                    fg="white" if self.app.settings.get("theme") == "dark" else "black")
        self.status_label.pack(pady=10)
    
    def _on_search_change(self, *args):
        """Handle search input change (debounced)"""
        # Could implement debouncing here for instant search
        pass
    
    def _perform_search(self):
        """Perform the search across all enabled sources"""
        query = self.search_var.get().strip()
        
        if not query:
            self.status_label.config(text="Please enter a search query")
            return
        
        self.search_results.clear()
        
        # Search in each enabled source
        if self.search_notes.get():
            self._search_notes(query)
        
        if self.search_files.get():
            self._search_files(query)
        
        if self.search_snippets.get():
            self._search_snippets(query)
        
        if self.search_clipboard.get():
            self._search_clipboard(query)
        
        if self.search_ocr.get():
            self._search_ocr(query)
        
        if self.search_vaults.get():
            self._search_vaults(query)
        
        # Update UI
        self._update_results_list()
        self.status_label.config(text=f"Found {len(self.search_results)} results for '{query}'")
    
    def _search_notes(self, query: str):
        """Search in user notes"""
        notes_dir = Path("data") / self.app.current_user / "notes"
        
        if not notes_dir.exists():
            return
        
        for note_file in notes_dir.glob("*.json"):
            try:
                with open(note_file, 'r', encoding='utf-8') as f:
                    note_data = json.load(f)
                
                content = note_data.get("content", "")
                title = note_data.get("title", note_file.stem)
                
                # Case-insensitive search
                if query.lower() in content.lower() or query.lower() in title.lower():
                    preview = content[:200] + "..." if len(content) > 200 else content
                    self.search_results.append(
                        SearchResult("notes", title, preview, str(note_file))
                    )
            except Exception as e:
                print(f"Error reading note {note_file}: {e}")
    
    def _search_files(self, query: str):
        """Search in file names (could be extended to content)"""
        # Search in user data directory
        user_dir = Path("data") / self.app.current_user
        
        if not user_dir.exists():
            return
        
        for file_path in user_dir.rglob("*"):
            if file_path.is_file():
                # Search in filename
                if query.lower() in file_path.name.lower():
                    self.search_results.append(
                        SearchResult("files", file_path.name, str(file_path.parent), str(file_path))
                    )
    
    def _search_snippets(self, query: str):
        """Search in code snippets"""
        snippets_file = Path("data") / self.app.current_user / "snippets.json"
        
        if not snippets_file.exists():
            return
        
        try:
            with open(snippets_file, 'r', encoding='utf-8') as f:
                snippets_data = json.load(f)
            
            snippets = snippets_data.get("snippets", [])
            
            for snippet in snippets:
                title = snippet.get("title", "")
                content = snippet.get("content", "")
                language = snippet.get("language", "")
                
                if query.lower() in content.lower() or query.lower() in title.lower():
                    preview = content[:200] + "..." if len(content) > 200 else content
                    self.search_results.append(
                        SearchResult("snippets", f"{title} ({language})", preview, "")
                    )
        except Exception as e:
            print(f"Error reading snippets: {e}")
    
    def _search_clipboard(self, query: str):
        """Search in clipboard history"""
        clipboard_file = Path("data") / self.app.current_user / "clipboard_history.json"
        
        if not clipboard_file.exists():
            return
        
        try:
            with open(clipboard_file, 'r', encoding='utf-8') as f:
                clipboard_data = json.load(f)
            
            history = clipboard_data.get("history", [])
            
            for item in history:
                content = item.get("content", "")
                timestamp = item.get("timestamp", "")
                
                if query.lower() in content.lower():
                    preview = content[:200] + "..." if len(content) > 200 else content
                    self.search_results.append(
                        SearchResult("clipboard", f"Clipboard entry", preview, timestamp)
                    )
        except Exception as e:
            print(f"Error reading clipboard history: {e}")
    
    def _search_ocr(self, query: str):
        """Search in OCR history"""
        ocr_dir = Path("data") / self.app.current_user / "ocr_history"
        
        if not ocr_dir.exists():
            return
        
        for ocr_file in ocr_dir.glob("*.json"):
            try:
                with open(ocr_file, 'r', encoding='utf-8') as f:
                    ocr_data = json.load(f)
                
                text = ocr_data.get("text", "")
                source = ocr_data.get("source_file", ocr_file.stem)
                
                if query.lower() in text.lower():
                    preview = text[:200] + "..." if len(text) > 200 else text
                    self.search_results.append(
                        SearchResult("ocr", source, preview, str(ocr_file))
                    )
            except Exception as e:
                print(f"Error reading OCR file {ocr_file}: {e}")
    
    def _search_vaults(self, query: str):
        """Search in vault entries (metadata only, not passwords)"""
        vault_file = Path("data") / self.app.current_user / "vault.json"
        
        if not vault_file.exists():
            return
        
        try:
            with open(vault_file, 'r', encoding='utf-8') as f:
                vault_data = json.load(f)
            
            entries = vault_data.get("entries", [])
            
            for entry in entries:
                title = entry.get("title", "")
                username = entry.get("username", "")
                url = entry.get("url", "")
                notes = entry.get("notes", "")
                
                # Search in metadata (not passwords)
                searchable_text = f"{title} {username} {url} {notes}"
                
                if query.lower() in searchable_text.lower():
                    preview = f"{title} - {username} - {url}"
                    self.search_results.append(
                        SearchResult("vaults", title, preview, url)
                    )
        except Exception as e:
            print(f"Error reading vault: {e}")
    
    def _update_results_list(self):
        """Update the results list in UI"""
        # Clear current list
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        # Add results
        for result in self.search_results:
            self.results_tree.insert("", "end", values=(
                result.source.capitalize(),
                result.title,
                result.content
            ))
    
    def on_result_select(self, event):
        """Handle result selection"""
        selection = self.results_tree.selection()
        
        if not selection:
            return
        
        item = selection[0]
        values = self.results_tree.item(item, "values")
        
        # Find the result
        source = values[0].lower()
        title = values[1]
        
        for result in self.search_results:
            if result.source == source and result.title == title:
                details = f"""Source: {result.source.capitalize()}
Title: {result.title}
Path: {result.path}

Content:
{result.content}
"""
                self.details_text.delete(1.0, tk.END)
                self.details_text.insert(1.0, details)
                break


# Made with Bob
