"""
Password Manager Module
Secure encrypted password vault with generation, strength checking, and import capabilities
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import TYPE_CHECKING
import uuid
import csv
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

if TYPE_CHECKING:
    from main import ToolkitApp

from core.vault import generate_password, calculate_password_strength


class PasswordManager(ttk.Frame):
    """Password manager with encrypted storage and import features"""
    
    def __init__(self, parent, app: 'ToolkitApp'):
        """
        Initialize password manager
        
        Args:
            parent: Parent widget
            app: Main application instance
        """
        super().__init__(parent)
        self.app = app
        self.vault = app.vault
        
        # Load passwords
        self.passwords = self.vault.load_encrypted_file("passwords.json") if self.vault else {}
        if "entries" not in self.passwords:
            self.passwords = {"entries": []}
        
        self.selected_id = None
        self.clipboard_timer = None
        
        self._create_widgets()
        self._refresh_list()
    
    def _create_widgets(self):
        """Create password manager widgets with modern UI"""
        # Header with gradient-like effect
        header = ttk.Frame(self)
        header.pack(fill="x", padx=10, pady=10)
        
        back_btn = ttk.Button(header, text="← Back", command=self.app.show_dashboard, width=10)
        back_btn.pack(side="left")
        
        title_label = ttk.Label(header, text="🔐 Password Vault", font=("Segoe UI", 18, "bold"))
        title_label.pack(side="left", padx=20)
        
        # Stats label
        self.stats_label = ttk.Label(header, text="", font=("Segoe UI", 10), foreground="gray")
        self.stats_label.pack(side="right", padx=10)
        
        # Toolbar
        toolbar = ttk.Frame(self)
        toolbar.pack(fill="x", padx=10, pady=(0, 10))
        
        ttk.Button(toolbar, text="➕ Add New", command=self._add_password, width=12).pack(side="left", padx=2)
        ttk.Button(toolbar, text="📥 Import", command=self._show_import_menu, width=12).pack(side="left", padx=2)
        ttk.Button(toolbar, text="📤 Export CSV", command=self._export_csv, width=12).pack(side="left", padx=2)
        
        # Main container with better spacing
        main_container = ttk.Frame(self)
        main_container.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Left panel - Password list with modern styling
        left_panel = ttk.LabelFrame(main_container, text="  📋 Password List  ", padding=10)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        # Search bar with icon
        search_frame = ttk.Frame(left_panel)
        search_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(search_frame, text="🔍", font=("Segoe UI", 12)).pack(side="left", padx=(0, 5))
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *args: self._refresh_list())
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, font=("Segoe UI", 10))
        search_entry.pack(side="left", fill="x", expand=True)
        
        # Filter options
        filter_frame = ttk.Frame(left_panel)
        filter_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(filter_frame, text="Sort by:", font=("Segoe UI", 9)).pack(side="left", padx=(0, 5))
        self.sort_var = tk.StringVar(value="modified")
        sort_combo = ttk.Combobox(filter_frame, textvariable=self.sort_var, 
                                  values=["modified", "site", "username"], 
                                  state="readonly", width=12)
        sort_combo.pack(side="left")
        sort_combo.bind("<<ComboboxSelected>>", lambda e: self._refresh_list())
        
        # Password list with better columns
        list_frame = ttk.Frame(left_panel)
        list_frame.pack(fill="both", expand=True)
        
        columns = ("icon", "site", "username", "strength", "modified")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        
        self.tree.heading("icon", text="")
        self.tree.heading("site", text="Site/Service")
        self.tree.heading("username", text="Username")
        self.tree.heading("strength", text="Strength")
        self.tree.heading("modified", text="Modified")
        
        self.tree.column("icon", width=30, anchor="center")
        self.tree.column("site", width=180)
        self.tree.column("username", width=150)
        self.tree.column("strength", width=80, anchor="center")
        self.tree.column("modified", width=100)
        
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Double-1>", lambda e: self._copy_password())
        
        # Right panel - Details with modern card design
        right_panel = ttk.LabelFrame(main_container, text="  📝 Password Details  ", padding=15)
        right_panel.pack(side="right", fill="both", padx=(5, 0))
        
        # URL/Site with icon
        site_frame = ttk.Frame(right_panel)
        site_frame.pack(fill="x", pady=(5, 10))
        
        ttk.Label(site_frame, text="🌐 Site/Service:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 5))
        self.site_var = tk.StringVar()
        self.site_entry = ttk.Entry(site_frame, textvariable=self.site_var, width=35, font=("Segoe UI", 10))
        self.site_entry.pack(fill="x")
        
        # Username with icon
        username_frame = ttk.Frame(right_panel)
        username_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(username_frame, text="👤 Username/Email:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 5))
        self.username_var = tk.StringVar()
        username_entry_frame = ttk.Frame(username_frame)
        username_entry_frame.pack(fill="x")
        
        self.username_entry = ttk.Entry(username_entry_frame, textvariable=self.username_var, width=28, font=("Segoe UI", 10))
        self.username_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        ttk.Button(username_entry_frame, text="📋", command=self._copy_username, width=3).pack(side="left")
        
        # Password with enhanced controls
        password_frame = ttk.Frame(right_panel)
        password_frame.pack(fill="x", pady=(0, 5))
        
        ttk.Label(password_frame, text="🔑 Password:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        password_controls = ttk.Frame(password_frame)
        password_controls.pack(fill="x")
        
        self.password_var = tk.StringVar()
        self.password_entry = ttk.Entry(password_controls, textvariable=self.password_var, 
                                       show="●", width=22, font=("Segoe UI", 10))
        self.password_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        self.show_password_var = tk.BooleanVar()
        ttk.Checkbutton(password_controls, text="👁", variable=self.show_password_var,
                       command=self._toggle_password, width=3).pack(side="left", padx=2)
        
        ttk.Button(password_controls, text="📋", command=self._copy_password, width=3).pack(side="left")
        
        # Password strength with visual indicator
        strength_frame = ttk.Frame(right_panel)
        strength_frame.pack(fill="x", pady=(5, 10))
        
        self.strength_label = ttk.Label(strength_frame, text="Strength: -", font=("Segoe UI", 9))
        self.strength_label.pack(side="left")
        
        self.strength_bar = ttk.Progressbar(strength_frame, length=150, mode='determinate')
        self.strength_bar.pack(side="left", padx=(10, 0))
        
        self.password_var.trace("w", lambda *args: self._update_strength())
        
        # Generator button with better styling
        ttk.Button(right_panel, text="🎲 Generate Strong Password", 
                  command=self._show_generator).pack(fill="x", pady=(0, 15))
        
        # URL field
        url_frame = ttk.Frame(right_panel)
        url_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(url_frame, text="🔗 URL (optional):", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 5))
        self.url_var = tk.StringVar()
        self.url_entry = ttk.Entry(url_frame, textvariable=self.url_var, width=35, font=("Segoe UI", 9))
        self.url_entry.pack(fill="x")
        
        # Notes with better styling
        notes_frame = ttk.Frame(right_panel)
        notes_frame.pack(fill="x", pady=(0, 15))
        
        ttk.Label(notes_frame, text="📄 Notes:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        notes_container = ttk.Frame(notes_frame)
        notes_container.pack(fill="x")
        
        self.notes_text = tk.Text(notes_container, height=4, width=35, wrap="word", font=("Segoe UI", 9))
        notes_scrollbar = ttk.Scrollbar(notes_container, command=self.notes_text.yview)
        self.notes_text.configure(yscrollcommand=notes_scrollbar.set)
        
        self.notes_text.pack(side="left", fill="both", expand=True)
        notes_scrollbar.pack(side="right", fill="y")
        
        # Action buttons with icons
        btn_frame = ttk.Frame(right_panel)
        btn_frame.pack(fill="x", pady=10)
        
        self.save_btn = ttk.Button(btn_frame, text="💾 Save", command=self._save_password, width=14)
        self.save_btn.pack(side="left", padx=2)
        
        self.delete_btn = ttk.Button(btn_frame, text="🗑️ Delete", command=self._delete_password, width=14)
        self.delete_btn.pack(side="left", padx=2)
        
        # Initially disable buttons
        self._set_buttons_state("disabled")
        
        # Update stats
        self._update_stats()
    
    def _update_stats(self):
        """Update statistics display"""
        total = len(self.passwords["entries"])
        weak_count = sum(1 for e in self.passwords["entries"] 
                        if calculate_password_strength(e.get("password", ""))[0] < 60)
        
        stats_text = f"Total: {total} | Weak passwords: {weak_count}"
        self.stats_label.config(text=stats_text)
    
    def _refresh_list(self):
        """Refresh password list with sorting"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        search_term = self.search_var.get().lower()
        sort_by = self.sort_var.get()
        
        # Filter entries
        filtered_entries = []
        for entry in self.passwords["entries"]:
            site = entry.get("site", "").lower()
            username = entry.get("username", "").lower()
            
            if search_term and search_term not in site and search_term not in username:
                continue
            
            filtered_entries.append(entry)
        
        # Sort entries
        if sort_by == "site":
            filtered_entries.sort(key=lambda e: e.get("site", "").lower())
        elif sort_by == "username":
            filtered_entries.sort(key=lambda e: e.get("username", "").lower())
        else:  # modified
            filtered_entries.sort(key=lambda e: e.get("modified", ""), reverse=True)
        
        # Add to tree
        for entry in filtered_entries:
            site = entry.get("site", "Untitled")
            username = entry.get("username", "")
            modified = entry.get("modified", "")[:10]
            
            # Calculate strength
            password = entry.get("password", "")
            score, label = calculate_password_strength(password)
            
            # Icon based on strength
            if score >= 80:
                icon = "🟢"
            elif score >= 60:
                icon = "🟡"
            else:
                icon = "🔴"
            
            self.tree.insert("", "end", iid=entry["id"], 
                           values=(icon, site, username, label, modified))
        
        self._update_stats()
    
    def _on_select(self, event):
        """Handle password selection"""
        selection = self.tree.selection()
        if not selection:
            self._clear_details()
            return
        
        entry_id = selection[0]
        self.selected_id = entry_id
        
        # Find entry
        entry = None
        for e in self.passwords["entries"]:
            if e["id"] == entry_id:
                entry = e
                break
        
        if entry:
            self.site_var.set(entry.get("site", ""))
            self.username_var.set(entry.get("username", ""))
            self.password_var.set(entry.get("password", ""))
            self.url_var.set(entry.get("url", ""))
            
            self.notes_text.delete("1.0", tk.END)
            self.notes_text.insert("1.0", entry.get("notes", ""))
            
            self._set_buttons_state("normal")
    
    def _clear_details(self):
        """Clear detail fields"""
        self.selected_id = None
        self.site_var.set("")
        self.username_var.set("")
        self.password_var.set("")
        self.url_var.set("")
        self.notes_text.delete("1.0", tk.END)
        self._set_buttons_state("disabled")
    
    def _set_buttons_state(self, state):
        """Enable/disable action buttons"""
        self.delete_btn.config(state=state)
    
    def _toggle_password(self):
        """Toggle password visibility"""
        if self.show_password_var.get():
            self.password_entry.config(show="")
        else:
            self.password_entry.config(show="●")
    
    def _update_strength(self):
        """Update password strength indicator"""
        password = self.password_var.get()
        if not password:
            self.strength_label.config(text="Strength: -")
            self.strength_bar['value'] = 0
            return
        
        score, label = calculate_password_strength(password)
        
        colors = {"Weak": "red", "Fair": "orange", "Good": "blue", "Strong": "green"}
        color = colors.get(label, "gray")
        
        self.strength_label.config(text=f"Strength: {label} ({score}/100)", foreground=color)
        self.strength_bar['value'] = score
    
    def _add_password(self):
        """Add new password entry"""
        self._clear_details()
        self.site_entry.focus()
        self.save_btn.config(state="normal")
    
    def _save_password(self):
        """Save password entry"""
        site = self.site_var.get().strip()
        username = self.username_var.get().strip()
        password = self.password_var.get()
        url = self.url_var.get().strip()
        notes = self.notes_text.get("1.0", tk.END).strip()
        
        if not site:
            messagebox.showwarning("Required", "Site/Service is required")
            return
        
        if not password:
            messagebox.showwarning("Required", "Password is required")
            return
        
        # Create or update entry
        if self.selected_id:
            for entry in self.passwords["entries"]:
                if entry["id"] == self.selected_id:
                    entry["site"] = site
                    entry["username"] = username
                    entry["password"] = password
                    entry["url"] = url
                    entry["notes"] = notes
                    entry["modified"] = datetime.now().isoformat()
                    break
        else:
            entry = {
                "id": str(uuid.uuid4()),
                "site": site,
                "username": username,
                "password": password,
                "url": url,
                "notes": notes,
                "created": datetime.now().isoformat(),
                "modified": datetime.now().isoformat()
            }
            self.passwords["entries"].append(entry)
            self.selected_id = entry["id"]
        
        if self.vault and self.vault.save_encrypted_file("passwords.json", self.passwords):
            messagebox.showinfo("Success", "✅ Password saved successfully")
            self._refresh_list()
            self.tree.selection_set(self.selected_id)
        else:
            messagebox.showerror("Error", "Failed to save password")
    
    def _copy_username(self):
        """Copy username to clipboard"""
        username = self.username_var.get()
        if username:
            self.clipboard_clear()
            self.clipboard_append(username)
            messagebox.showinfo("Copied", "✅ Username copied to clipboard")
    
    def _copy_password(self):
        """Copy password to clipboard"""
        password = self.password_var.get()
        if not password:
            return
        
        self.clipboard_clear()
        self.clipboard_append(password)
        
        messagebox.showinfo("Copied", "✅ Password copied to clipboard\n⏱️ Will be cleared in 30 seconds")
        
        if self.clipboard_timer:
            self.after_cancel(self.clipboard_timer)
        
        self.clipboard_timer = self.after(30000, self._clear_clipboard)
    
    def _clear_clipboard(self):
        """Clear clipboard"""
        try:
            self.clipboard_clear()
        except:
            pass
    
    def _delete_password(self):
        """Delete selected password"""
        if not self.selected_id:
            return
        
        if not messagebox.askyesno("Confirm Delete", "⚠️ Are you sure you want to delete this password?"):
            return
        
        self.passwords["entries"] = [e for e in self.passwords["entries"] if e["id"] != self.selected_id]
        
        if self.vault and self.vault.save_encrypted_file("passwords.json", self.passwords):
            messagebox.showinfo("Success", "✅ Password deleted")
            self._clear_details()
            self._refresh_list()
        else:
            messagebox.showerror("Error", "Failed to delete password")
    
    def _show_generator(self):
        """Show password generator dialog"""
        PasswordGeneratorDialog(self, self.password_var)
    
    def _show_import_menu(self):
        """Show import options menu"""
        ImportDialog(self, self)
    
    def _export_csv(self):
        """Export passwords to CSV"""
        if not self.passwords["entries"]:
            messagebox.showwarning("No Data", "No passwords to export")
            return
        
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Export Passwords"
        )
        
        if not filepath:
            return
        
        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["Site", "Username", "Password", "URL", "Notes", "Created", "Modified"])
                
                for entry in self.passwords["entries"]:
                    writer.writerow([
                        entry.get("site", ""),
                        entry.get("username", ""),
                        entry.get("password", ""),
                        entry.get("url", ""),
                        entry.get("notes", ""),
                        entry.get("created", ""),
                        entry.get("modified", "")
                    ])
            
            messagebox.showinfo("Success", f"✅ Exported {len(self.passwords['entries'])} passwords to CSV")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export: {str(e)}")
    
    def import_from_csv(self, filepath: str) -> int:
        """Import passwords from CSV file"""
        imported = 0
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                
                for row in reader:
                    site = row.get("Site", row.get("site", "")).strip()
                    username = row.get("Username", row.get("username", "")).strip()
                    password = row.get("Password", row.get("password", "")).strip()
                    
                    if not site or not password:
                        continue
                    
                    entry = {
                        "id": str(uuid.uuid4()),
                        "site": site,
                        "username": username,
                        "password": password,
                        "url": row.get("URL", row.get("url", "")).strip(),
                        "notes": row.get("Notes", row.get("notes", "")).strip(),
                        "created": datetime.now().isoformat(),
                        "modified": datetime.now().isoformat()
                    }
                    
                    self.passwords["entries"].append(entry)
                    imported += 1
            
            if imported > 0 and self.vault:
                self.vault.save_encrypted_file("passwords.json", self.passwords)
                self._refresh_list()
            
            return imported
        except Exception as e:
            raise Exception(f"CSV import error: {str(e)}")
    
    def import_from_txt(self, filepath: str) -> int:
        """Import passwords from TXT file (format: site|username|password per line)"""
        imported = 0
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    
                    parts = line.split('|')
                    if len(parts) < 3:
                        continue
                    
                    site = parts[0].strip()
                    username = parts[1].strip()
                    password = parts[2].strip()
                    
                    if not site or not password:
                        continue
                    
                    entry = {
                        "id": str(uuid.uuid4()),
                        "site": site,
                        "username": username,
                        "password": password,
                        "url": parts[3].strip() if len(parts) > 3 else "",
                        "notes": parts[4].strip() if len(parts) > 4 else "",
                        "created": datetime.now().isoformat(),
                        "modified": datetime.now().isoformat()
                    }
                    
                    self.passwords["entries"].append(entry)
                    imported += 1
            
            if imported > 0 and self.vault:
                self.vault.save_encrypted_file("passwords.json", self.passwords)
                self._refresh_list()
            
            return imported
        except Exception as e:
            raise Exception(f"TXT import error: {str(e)}")
    
    def import_from_keepass(self, filepath: str) -> int:
        """Import passwords from KeePass XML export"""
        imported = 0
        try:
            tree = ET.parse(filepath)
            root = tree.getroot()
            
            # KeePass XML structure: Root/Group/Entry
            for entry_elem in root.findall(".//Entry"):
                site = ""
                username = ""
                password = ""
                url = ""
                notes = ""
                
                for string_elem in entry_elem.findall("String"):
                    key_elem = string_elem.find("Key")
                    value_elem = string_elem.find("Value")
                    
                    if key_elem is not None and value_elem is not None:
                        key = key_elem.text
                        value = value_elem.text or ""
                        
                        if key == "Title":
                            site = value
                        elif key == "UserName":
                            username = value
                        elif key == "Password":
                            password = value
                        elif key == "URL":
                            url = value
                        elif key == "Notes":
                            notes = value
                
                if not site or not password:
                    continue
                
                entry = {
                    "id": str(uuid.uuid4()),
                    "site": site,
                    "username": username,
                    "password": password,
                    "url": url,
                    "notes": notes,
                    "created": datetime.now().isoformat(),
                    "modified": datetime.now().isoformat()
                }
                
                self.passwords["entries"].append(entry)
                imported += 1
            
            if imported > 0 and self.vault:
                self.vault.save_encrypted_file("passwords.json", self.passwords)
                self._refresh_list()
            
            return imported
        except Exception as e:
            raise Exception(f"KeePass import error: {str(e)}")


class ImportDialog(tk.Toplevel):
    """Import passwords dialog"""
    
    def __init__(self, parent, password_manager: PasswordManager):
        super().__init__(parent)
        self.password_manager = password_manager
        
        self.title("Import Passwords")
        self.geometry("500x400")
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
    
    def _create_widgets(self):
        """Create import dialog widgets"""
        frame = ttk.Frame(self, padding=20)
        frame.pack(fill="both", expand=True)
        
        ttk.Label(frame, text="📥 Import Passwords", font=("Segoe UI", 16, "bold")).pack(pady=(0, 20))
        
        ttk.Label(frame, text="Select import format:", font=("Segoe UI", 11)).pack(anchor="w", pady=(0, 15))
        
        # CSV Import
        csv_frame = ttk.LabelFrame(frame, text="  CSV File  ", padding=15)
        csv_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(csv_frame, text="Import from CSV file with columns:\nSite, Username, Password, URL, Notes", 
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 10))
        ttk.Button(csv_frame, text="📄 Select CSV File", command=self._import_csv, width=20).pack()
        
        # TXT Import
        txt_frame = ttk.LabelFrame(frame, text="  Text File  ", padding=15)
        txt_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(txt_frame, text="Import from TXT file with format:\nsite|username|password|url|notes (one per line)", 
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 10))
        ttk.Button(txt_frame, text="📝 Select TXT File", command=self._import_txt, width=20).pack()
        
        # KeePass Import
        keepass_frame = ttk.LabelFrame(frame, text="  KeePass XML  ", padding=15)
        keepass_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(keepass_frame, text="Import from KeePass XML export\n(File → Export → KeePass XML)", 
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 10))
        ttk.Button(keepass_frame, text="🔐 Select XML File", command=self._import_keepass, width=20).pack()
        
        # Close button
        ttk.Button(frame, text="Close", command=self.destroy, width=15).pack(pady=(20, 0))
    
    def _import_csv(self):
        """Import from CSV"""
        filepath = filedialog.askopenfilename(
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Select CSV File"
        )
        
        if not filepath:
            return
        
        try:
            count = self.password_manager.import_from_csv(filepath)
            messagebox.showinfo("Success", f"✅ Successfully imported {count} passwords from CSV")
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def _import_txt(self):
        """Import from TXT"""
        filepath = filedialog.askopenfilename(
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            title="Select TXT File"
        )
        
        if not filepath:
            return
        
        try:
            count = self.password_manager.import_from_txt(filepath)
            messagebox.showinfo("Success", f"✅ Successfully imported {count} passwords from TXT")
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def _import_keepass(self):
        """Import from KeePass XML"""
        filepath = filedialog.askopenfilename(
            filetypes=[("XML files", "*.xml"), ("All files", "*.*")],
            title="Select KeePass XML File"
        )
        
        if not filepath:
            return
        
        try:
            count = self.password_manager.import_from_keepass(filepath)
            messagebox.showinfo("Success", f"✅ Successfully imported {count} passwords from KeePass")
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e))


class PasswordGeneratorDialog(tk.Toplevel):
    """Enhanced password generator dialog"""
    
    def __init__(self, parent, password_var: tk.StringVar):
        super().__init__(parent)
        self.password_var = password_var
        
        self.title("Password Generator")
        self.geometry("500x450")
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
        self._generate()
    
    def _create_widgets(self):
        """Create generator widgets"""
        frame = ttk.Frame(self, padding=20)
        frame.pack(fill="both", expand=True)
        
        ttk.Label(frame, text="🎲 Password Generator", font=("Segoe UI", 16, "bold")).pack(pady=(0, 20))
        
        # Generated password display
        ttk.Label(frame, text="Generated Password:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        password_frame = ttk.Frame(frame)
        password_frame.pack(fill="x", pady=(0, 10))
        
        self.generated_var = tk.StringVar()
        password_entry = ttk.Entry(password_frame, textvariable=self.generated_var, 
                                   font=("Courier New", 12), state="readonly")
        password_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        ttk.Button(password_frame, text="📋", command=self._copy, width=3).pack(side="left")
        
        # Strength indicator with progress bar
        strength_frame = ttk.Frame(frame)
        strength_frame.pack(fill="x", pady=(0, 20))
        
        self.strength_label = ttk.Label(strength_frame, text="", font=("Segoe UI", 10, "bold"))
        self.strength_label.pack(side="left")
        
        self.strength_bar = ttk.Progressbar(strength_frame, length=200, mode='determinate')
        self.strength_bar.pack(side="left", padx=(10, 0))
        
        # Options
        options_frame = ttk.LabelFrame(frame, text="  Options  ", padding=15)
        options_frame.pack(fill="x", pady=(0, 20))
        
        # Length slider
        length_frame = ttk.Frame(options_frame)
        length_frame.pack(fill="x", pady=5)
        
        ttk.Label(length_frame, text="Length:", font=("Segoe UI", 10)).pack(side="left", padx=(0, 10))
        self.length_var = tk.IntVar(value=16)
        self.length_label = ttk.Label(length_frame, text="16", font=("Segoe UI", 10, "bold"))
        self.length_label.pack(side="right")
        
        length_scale = ttk.Scale(length_frame, from_=8, to=64, variable=self.length_var, 
                                orient="horizontal", command=self._on_length_change)
        length_scale.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        # Checkboxes
        self.uppercase_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="✓ Include Uppercase (A-Z)", 
                       variable=self.uppercase_var, command=self._generate).pack(anchor="w", pady=3)
        
        self.digits_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="✓ Include Digits (0-9)", 
                       variable=self.digits_var, command=self._generate).pack(anchor="w", pady=3)
        
        self.symbols_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="✓ Include Symbols (!@#$...)", 
                       variable=self.symbols_var, command=self._generate).pack(anchor="w", pady=3)
        
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="🔄 Regenerate", command=self._generate, width=15).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="✓ Use This", command=self._use_password, width=15).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy, width=15).pack(side="left", padx=5)
    
    def _on_length_change(self, value):
        """Update length label and regenerate"""
        length = int(float(value))
        self.length_label.config(text=str(length))
        self._generate()
    
    def _generate(self):
        """Generate new password"""
        length = self.length_var.get()
        use_uppercase = self.uppercase_var.get()
        use_digits = self.digits_var.get()
        use_symbols = self.symbols_var.get()
        
        password = generate_password(length, use_symbols, use_digits, use_uppercase)
        self.generated_var.set(password)
        
        # Update strength
        score, label = calculate_password_strength(password)
        colors = {"Weak": "red", "Fair": "orange", "Good": "blue", "Strong": "green"}
        color = colors.get(label, "gray")
        
        self.strength_label.config(text=f"{label} ({score}/100)", foreground=color)
        self.strength_bar['value'] = score
    
    def _copy(self):
        """Copy to clipboard"""
        password = self.generated_var.get()
        self.clipboard_clear()
        self.clipboard_append(password)
        messagebox.showinfo("Copied", "✅ Password copied to clipboard")
    
    def _use_password(self):
        """Use generated password"""
        self.password_var.set(self.generated_var.get())
        self.destroy()


# Made with Bob
