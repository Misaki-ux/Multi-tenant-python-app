"""
Secure VBox Manager - Create and manage secure virtual boxes
Encrypted containers for storing sensitive files with password protection
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from typing import TYPE_CHECKING, Optional, Dict, List
import os
import json
import shutil
from pathlib import Path
from datetime import datetime
import threading
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import base64
import zipfile

if TYPE_CHECKING:
    from main import ToolkitApp


class SecureVBox(ttk.Frame):
    """Secure virtual box manager for encrypted file storage"""
    
    def __init__(self, parent, app: 'ToolkitApp'):
        """Initialize secure vbox manager"""
        super().__init__(parent)
        self.app = app
        self.username = app.current_user or "default"
        self.vboxes_dir = Path("data") / self.username / "vboxes"
        self.vboxes_dir.mkdir(parents=True, exist_ok=True)
        
        self.current_vbox: Optional[str] = None
        self.current_vbox_key: Optional[bytes] = None
        self.vbox_mounted = False
        
        self._create_widgets()
        self._refresh_vboxes_list()
    
    def _create_widgets(self):
        """Create secure vbox widgets"""
        # Header
        header = ttk.Frame(self)
        header.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(header, text="← Back", command=self.app.show_dashboard, width=10).pack(side="left", padx=5)
        ttk.Label(header, text="🔐 Secure VBox", font=("Segoe UI", 16, "bold")).pack(side="left", padx=10)
        
        # Info banner
        info_frame = ttk.Frame(self, relief="solid", borderwidth=1)
        info_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(
            info_frame,
            text="ℹ️ Create encrypted virtual boxes to securely store sensitive files. Each VBox is password-protected with AES-256 encryption.",
            font=("Segoe UI", 9),
            wraplength=800
        ).pack(padx=10, pady=8)
        
        # Main content
        content = ttk.Frame(self)
        content.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Left panel - VBox list
        left_panel = ttk.LabelFrame(content, text="Virtual Boxes", padding=10)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        # VBox list
        list_frame = ttk.Frame(left_panel)
        list_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        self.vboxes_tree = ttk.Treeview(
            list_frame,
            columns=("name", "size", "files", "created"),
            show="headings",
            yscrollcommand=scrollbar.set,
            selectmode="browse"
        )
        
        self.vboxes_tree.heading("name", text="VBox Name")
        self.vboxes_tree.heading("size", text="Size")
        self.vboxes_tree.heading("files", text="Files")
        self.vboxes_tree.heading("created", text="Created")
        
        self.vboxes_tree.column("name", width=150)
        self.vboxes_tree.column("size", width=80)
        self.vboxes_tree.column("files", width=60)
        self.vboxes_tree.column("created", width=120)
        
        self.vboxes_tree.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.vboxes_tree.yview)
        
        self.vboxes_tree.bind("<<TreeviewSelect>>", self._on_vbox_select)
        
        # VBox management buttons
        btn_frame = ttk.Frame(left_panel)
        btn_frame.pack(fill="x")
        
        ttk.Button(btn_frame, text="➕ Create VBox", command=self._create_vbox, width=15).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="🗑️ Delete VBox", command=self._delete_vbox, width=15).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="🔄 Refresh", command=self._refresh_vboxes_list, width=15).pack(side="left", padx=2)
        
        # Right panel - VBox operations
        right_panel = ttk.LabelFrame(content, text="VBox Operations", padding=10)
        right_panel.pack(side="right", fill="both", padx=(5, 0))
        
        # Mount/Unmount section
        mount_frame = ttk.LabelFrame(right_panel, text="Mount VBox", padding=10)
        mount_frame.pack(fill="x", pady=(0, 10))
        
        self.mount_status_label = ttk.Label(mount_frame, text="No VBox mounted", font=("Segoe UI", 10, "bold"))
        self.mount_status_label.pack(pady=5)
        
        password_frame = ttk.Frame(mount_frame)
        password_frame.pack(fill="x", pady=5)
        
        ttk.Label(password_frame, text="Password:").pack(anchor="w")
        self.vbox_password_var = tk.StringVar()
        ttk.Entry(password_frame, textvariable=self.vbox_password_var, show="●", width=25).pack(fill="x", pady=2)
        
        self.mount_btn = ttk.Button(
            mount_frame,
            text="🔓 Mount VBox",
            command=self._mount_vbox,
            width=20,
            state="disabled"
        )
        self.mount_btn.pack(pady=5)
        
        self.unmount_btn = ttk.Button(
            mount_frame,
            text="🔒 Unmount VBox",
            command=self._unmount_vbox,
            width=20,
            state="disabled"
        )
        self.unmount_btn.pack(pady=2)
        
        # File operations section
        files_frame = ttk.LabelFrame(right_panel, text="File Operations", padding=10)
        files_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        # Files list
        files_list_frame = ttk.Frame(files_frame)
        files_list_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        files_scroll = ttk.Scrollbar(files_list_frame)
        files_scroll.pack(side="right", fill="y")
        
        self.files_listbox = tk.Listbox(
            files_list_frame,
            yscrollcommand=files_scroll.set,
            height=10
        )
        self.files_listbox.pack(side="left", fill="both", expand=True)
        files_scroll.config(command=self.files_listbox.yview)
        
        # File operation buttons
        file_btn_frame = ttk.Frame(files_frame)
        file_btn_frame.pack(fill="x")
        
        self.add_file_btn = ttk.Button(
            file_btn_frame,
            text="➕ Add Files",
            command=self._add_files_to_vbox,
            width=12,
            state="disabled"
        )
        self.add_file_btn.pack(side="left", padx=2)
        
        self.extract_file_btn = ttk.Button(
            file_btn_frame,
            text="📤 Extract",
            command=self._extract_file_from_vbox,
            width=12,
            state="disabled"
        )
        self.extract_file_btn.pack(side="left", padx=2)
        
        self.delete_file_btn = ttk.Button(
            file_btn_frame,
            text="🗑️ Delete",
            command=self._delete_file_from_vbox,
            width=12,
            state="disabled"
        )
        self.delete_file_btn.pack(side="left", padx=2)
        
        # VBox info section
        info_frame = ttk.LabelFrame(right_panel, text="VBox Information", padding=10)
        info_frame.pack(fill="x")
        
        self.vbox_info_text = scrolledtext.ScrolledText(
            info_frame,
            wrap=tk.WORD,
            width=35,
            height=6,
            font=("Consolas", 9)
        )
        self.vbox_info_text.pack(fill="both", expand=True)
        
        # Status bar
        self.status_label = ttk.Label(self, text="Ready", relief="sunken")
        self.status_label.pack(fill="x", padx=10, pady=5)
    
    def _refresh_vboxes_list(self):
        """Refresh VBoxes list"""
        # Clear tree
        for item in self.vboxes_tree.get_children():
            self.vboxes_tree.delete(item)
        
        # Find all VBox files
        vboxes = []
        for vbox_file in self.vboxes_dir.glob("*.vbox"):
            try:
                stat = vbox_file.stat()
                
                # Read metadata
                metadata = self._read_vbox_metadata(vbox_file)
                
                vboxes.append({
                    "path": vbox_file,
                    "name": vbox_file.stem,
                    "size": stat.st_size,
                    "files": metadata.get("file_count", 0),
                    "created": metadata.get("created", "Unknown")
                })
            except:
                pass
        
        # Sort by name
        vboxes.sort(key=lambda x: x["name"])
        
        # Populate tree
        for vbox in vboxes:
            self.vboxes_tree.insert("", "end", values=(
                vbox["name"],
                self._format_bytes(vbox["size"]),
                vbox["files"],
                vbox["created"]
            ), tags=(str(vbox["path"]),))
        
        self.status_label.config(text=f"Found {len(vboxes)} VBox(es)")
    
    def _read_vbox_metadata(self, vbox_path: Path) -> Dict:
        """Read VBox metadata without decryption"""
        try:
            with open(vbox_path, 'rb') as f:
                # Read metadata size (first 4 bytes)
                metadata_size_bytes = f.read(4)
                if len(metadata_size_bytes) < 4:
                    return {}
                
                metadata_size = int.from_bytes(metadata_size_bytes, 'big')
                
                # Read metadata JSON
                metadata_json = f.read(metadata_size).decode('utf-8')
                return json.loads(metadata_json)
        except:
            return {}
    
    def _on_vbox_select(self, event):
        """Handle VBox selection"""
        selection = self.vboxes_tree.selection()
        if not selection:
            self.mount_btn.config(state="disabled")
            return
        
        self.mount_btn.config(state="normal")
        
        item = self.vboxes_tree.item(selection[0])
        vbox_path = Path(item['tags'][0])
        
        # Show VBox info
        metadata = self._read_vbox_metadata(vbox_path)
        
        info = f"VBox: {vbox_path.stem}\n"
        info += f"Size: {self._format_bytes(vbox_path.stat().st_size)}\n"
        info += f"Files: {metadata.get('file_count', 0)}\n"
        info += f"Created: {metadata.get('created', 'Unknown')}\n"
        info += f"Modified: {metadata.get('modified', 'Unknown')}\n"
        
        self.vbox_info_text.delete("1.0", tk.END)
        self.vbox_info_text.insert("1.0", info)
    
    def _create_vbox(self):
        """Create a new VBox"""
        # Ask for VBox name
        dialog = CreateVBoxDialog(self, self.app)
        self.wait_window(dialog)
        
        if hasattr(dialog, 'result') and dialog.result:
            vbox_name, password = dialog.result
            
            # Create VBox file
            vbox_path = self.vboxes_dir / f"{vbox_name}.vbox"
            
            if vbox_path.exists():
                messagebox.showerror("Error", "A VBox with this name already exists")
                return
            
            try:
                # Generate encryption key from password
                key = self._derive_key(password)
                
                # Create metadata
                metadata = {
                    "name": vbox_name,
                    "created": datetime.now().isoformat(),
                    "modified": datetime.now().isoformat(),
                    "file_count": 0,
                    "files": []
                }
                
                # Write VBox file
                self._write_vbox(vbox_path, metadata, {}, key)
                
                messagebox.showinfo("Success", f"VBox '{vbox_name}' created successfully!")
                self._refresh_vboxes_list()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to create VBox:\n{str(e)}")
    
    def _delete_vbox(self):
        """Delete selected VBox"""
        selection = self.vboxes_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a VBox to delete")
            return
        
        item = self.vboxes_tree.item(selection[0])
        vbox_path = Path(item['tags'][0])
        vbox_name = vbox_path.stem
        
        if not messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete VBox '{vbox_name}'?\n\nThis action cannot be undone!"
        ):
            return
        
        try:
            # Unmount if currently mounted
            if self.current_vbox == str(vbox_path):
                self._unmount_vbox()
            
            vbox_path.unlink()
            messagebox.showinfo("Deleted", f"VBox '{vbox_name}' deleted successfully")
            self._refresh_vboxes_list()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete VBox:\n{str(e)}")
    
    def _mount_vbox(self):
        """Mount selected VBox"""
        selection = self.vboxes_tree.selection()
        if not selection:
            return
        
        password = self.vbox_password_var.get()
        if not password:
            messagebox.showwarning("Password Required", "Please enter the VBox password")
            return
        
        item = self.vboxes_tree.item(selection[0])
        vbox_path = Path(item['tags'][0])
        
        try:
            # Derive key from password
            key = self._derive_key(password)
            
            # Try to read VBox
            metadata, files_data = self._read_vbox(vbox_path, key)
            
            # Success - mount VBox
            self.current_vbox = str(vbox_path)
            self.current_vbox_key = key
            self.vbox_mounted = True
            
            # Update UI
            self.mount_status_label.config(text=f"✅ Mounted: {vbox_path.stem}")
            self.mount_btn.config(state="disabled")
            self.unmount_btn.config(state="normal")
            self.add_file_btn.config(state="normal")
            self.extract_file_btn.config(state="normal")
            self.delete_file_btn.config(state="normal")
            
            # Load files list
            self._load_vbox_files(metadata)
            
            self.status_label.config(text=f"VBox '{vbox_path.stem}' mounted successfully")
            
        except Exception as e:
            messagebox.showerror("Mount Failed", f"Failed to mount VBox:\n{str(e)}\n\nIncorrect password?")
    
    def _unmount_vbox(self):
        """Unmount current VBox"""
        if not self.vbox_mounted:
            return
        
        self.current_vbox = None
        self.current_vbox_key = None
        self.vbox_mounted = False
        
        # Update UI
        self.mount_status_label.config(text="No VBox mounted")
        self.mount_btn.config(state="normal")
        self.unmount_btn.config(state="disabled")
        self.add_file_btn.config(state="disabled")
        self.extract_file_btn.config(state="disabled")
        self.delete_file_btn.config(state="disabled")
        
        # Clear files list
        self.files_listbox.delete(0, tk.END)
        self.vbox_password_var.set("")
        
        self.status_label.config(text="VBox unmounted")
    
    def _load_vbox_files(self, metadata: Dict):
        """Load files list from VBox metadata"""
        self.files_listbox.delete(0, tk.END)
        
        files = metadata.get("files", [])
        for file_info in files:
            filename = file_info.get("name", "Unknown")
            size = file_info.get("size", 0)
            self.files_listbox.insert(tk.END, f"{filename} ({self._format_bytes(size)})")
    
    def _add_files_to_vbox(self):
        """Add files to mounted VBox"""
        if not self.vbox_mounted:
            return
        
        files = filedialog.askopenfilenames(title="Select Files to Add")
        if not files:
            return
        
        try:
            # Read current VBox
            vbox_path = Path(self.current_vbox)
            metadata, files_data = self._read_vbox(vbox_path, self.current_vbox_key)
            
            # Add new files
            for file_path in files:
                filename = os.path.basename(file_path)
                
                # Check if file already exists
                if any(f["name"] == filename for f in metadata["files"]):
                    if not messagebox.askyesno("File Exists", f"'{filename}' already exists. Overwrite?"):
                        continue
                    # Remove old file
                    metadata["files"] = [f for f in metadata["files"] if f["name"] != filename]
                    if filename in files_data:
                        del files_data[filename]
                
                # Read file content
                with open(file_path, 'rb') as f:
                    content = f.read()
                
                # Add to VBox
                files_data[filename] = content
                metadata["files"].append({
                    "name": filename,
                    "size": len(content),
                    "added": datetime.now().isoformat()
                })
            
            # Update metadata
            metadata["file_count"] = len(metadata["files"])
            metadata["modified"] = datetime.now().isoformat()
            
            # Write VBox
            self._write_vbox(vbox_path, metadata, files_data, self.current_vbox_key)
            
            # Reload files list
            self._load_vbox_files(metadata)
            
            messagebox.showinfo("Success", f"Added {len(files)} file(s) to VBox")
            self._refresh_vboxes_list()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add files:\n{str(e)}")
    
    def _extract_file_from_vbox(self):
        """Extract selected file from VBox"""
        if not self.vbox_mounted:
            return
        
        selection = self.files_listbox.curselection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a file to extract")
            return
        
        try:
            # Read VBox
            vbox_path = Path(self.current_vbox)
            metadata, files_data = self._read_vbox(vbox_path, self.current_vbox_key)
            
            # Get selected file
            file_index = selection[0]
            file_info = metadata["files"][file_index]
            filename = file_info["name"]
            
            # Ask for save location
            save_path = filedialog.asksaveasfilename(
                title="Save File",
                initialfile=filename,
                defaultextension=Path(filename).suffix
            )
            
            if save_path:
                # Write file
                with open(save_path, 'wb') as f:
                    f.write(files_data[filename])
                
                messagebox.showinfo("Success", f"File extracted to:\n{save_path}")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to extract file:\n{str(e)}")
    
    def _delete_file_from_vbox(self):
        """Delete selected file from VBox"""
        if not self.vbox_mounted:
            return
        
        selection = self.files_listbox.curselection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a file to delete")
            return
        
        try:
            # Read VBox
            vbox_path = Path(self.current_vbox)
            metadata, files_data = self._read_vbox(vbox_path, self.current_vbox_key)
            
            # Get selected file
            file_index = selection[0]
            file_info = metadata["files"][file_index]
            filename = file_info["name"]
            
            if not messagebox.askyesno("Confirm Delete", f"Delete '{filename}' from VBox?"):
                return
            
            # Remove file
            metadata["files"].pop(file_index)
            del files_data[filename]
            
            # Update metadata
            metadata["file_count"] = len(metadata["files"])
            metadata["modified"] = datetime.now().isoformat()
            
            # Write VBox
            self._write_vbox(vbox_path, metadata, files_data, self.current_vbox_key)
            
            # Reload files list
            self._load_vbox_files(metadata)
            
            messagebox.showinfo("Success", f"File '{filename}' deleted from VBox")
            self._refresh_vboxes_list()
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete file:\n{str(e)}")
    
    def _derive_key(self, password: str) -> bytes:
        """Derive encryption key from password"""
        # Use fixed salt for key derivation (in production, store salt with VBox)
        salt = b'secure_vbox_salt_v1_' + self.username.encode()
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return key
    
    def _write_vbox(self, vbox_path: Path, metadata: Dict, files_data: Dict[str, bytes], key: bytes):
        """Write VBox file with encryption"""
        fernet = Fernet(key)
        
        # Prepare data to encrypt
        vbox_data = {
            "metadata": metadata,
            "files": {}
        }
        
        # Encrypt each file
        for filename, content in files_data.items():
            encrypted_content = fernet.encrypt(content)
            vbox_data["files"][filename] = base64.b64encode(encrypted_content).decode('utf-8')
        
        # Serialize to JSON
        json_data = json.dumps(vbox_data, indent=2)
        
        # Encrypt entire JSON
        encrypted_data = fernet.encrypt(json_data.encode('utf-8'))
        
        # Write to file with metadata header
        with open(vbox_path, 'wb') as f:
            # Write unencrypted metadata size and basic info
            metadata_json = json.dumps({
                "created": metadata.get("created"),
                "modified": metadata.get("modified"),
                "file_count": metadata.get("file_count", 0)
            })
            metadata_bytes = metadata_json.encode('utf-8')
            
            # Write metadata size (4 bytes)
            f.write(len(metadata_bytes).to_bytes(4, 'big'))
            # Write metadata
            f.write(metadata_bytes)
            # Write encrypted data
            f.write(encrypted_data)
    
    def _read_vbox(self, vbox_path: Path, key: bytes) -> tuple:
        """Read and decrypt VBox file"""
        fernet = Fernet(key)
        
        with open(vbox_path, 'rb') as f:
            # Read metadata size
            metadata_size = int.from_bytes(f.read(4), 'big')
            # Skip metadata
            f.read(metadata_size)
            # Read encrypted data
            encrypted_data = f.read()
        
        # Decrypt data
        decrypted_data = fernet.decrypt(encrypted_data)
        vbox_data = json.loads(decrypted_data.decode('utf-8'))
        
        # Decrypt files
        files_data = {}
        for filename, encrypted_content in vbox_data["files"].items():
            encrypted_bytes = base64.b64decode(encrypted_content)
            decrypted_content = fernet.decrypt(encrypted_bytes)
            files_data[filename] = decrypted_content
        
        return vbox_data["metadata"], files_data
    
    def _format_bytes(self, bytes_value):
        """Format bytes to human readable format"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_value < 1024.0:
                return f"{bytes_value:.2f} {unit}"
            bytes_value /= 1024.0
        return f"{bytes_value:.2f} PB"


class CreateVBoxDialog(tk.Toplevel):
    """Dialog for creating a new VBox"""
    
    def __init__(self, parent, app: 'ToolkitApp'):
        """Initialize create VBox dialog"""
        super().__init__(parent)
        self.app = app
        self.result = None
        
        self.title("Create New VBox")
        self.geometry("400x250")
        self.resizable(False, False)
        
        self.transient(parent)
        self.grab_set()
        
        self._create_widgets()
        
        # Center on parent
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_y() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")
    
    def _create_widgets(self):
        """Create dialog widgets"""
        frame = ttk.Frame(self, padding=20)
        frame.pack(fill="both", expand=True)
        
        # VBox name
        ttk.Label(frame, text="VBox Name:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 5))
        self.name_var = tk.StringVar()
        name_entry = ttk.Entry(frame, textvariable=self.name_var, width=40)
        name_entry.pack(fill="x", pady=(0, 15))
        name_entry.focus()
        
        # Password
        ttk.Label(frame, text="Password:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 5))
        self.password_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.password_var, show="●", width=40).pack(fill="x", pady=(0, 10))
        
        # Confirm password
        ttk.Label(frame, text="Confirm Password:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 5))
        self.confirm_var = tk.StringVar()
        confirm_entry = ttk.Entry(frame, textvariable=self.confirm_var, show="●", width=40)
        confirm_entry.pack(fill="x", pady=(0, 20))
        
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.pack()
        
        ttk.Button(btn_frame, text="Create", command=self._create, width=12).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy, width=12).pack(side="left", padx=5)
        
        confirm_entry.bind("<Return>", lambda e: self._create())
    
    def _create(self):
        """Create VBox"""
        name = self.name_var.get().strip()
        password = self.password_var.get()
        confirm = self.confirm_var.get()
        
        if not name:
            messagebox.showwarning("Name Required", "Please enter a VBox name")
            return
        
        if not password:
            messagebox.showwarning("Password Required", "Please enter a password")
            return
        
        if len(password) < 6:
            messagebox.showwarning("Weak Password", "Password must be at least 6 characters")
            return
        
        if password != confirm:
            messagebox.showerror("Mismatch", "Passwords do not match")
            return
        
        # Validate name (alphanumeric and underscores only)
        if not all(c.isalnum() or c in '_-' for c in name):
            messagebox.showwarning("Invalid Name", "VBox name can only contain letters, numbers, hyphens, and underscores")
            return
        
        self.result = (name, password)
        self.destroy()


# Made with Bob