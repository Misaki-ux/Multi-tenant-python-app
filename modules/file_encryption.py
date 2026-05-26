"""
File Encryption - AES-256 encryption with drag & drop support
Encrypt and decrypt files securely with password protection
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinterdnd2 import DND_FILES, TkinterDnD
from typing import TYPE_CHECKING, List
import os
from pathlib import Path
import threading
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import hashes, padding as sym_padding
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import secrets
import base64

if TYPE_CHECKING:
    from main import ToolkitApp


class FileEncryption(ttk.Frame):
    """File encryption/decryption with AES-256"""
    
    def __init__(self, parent, app: 'ToolkitApp'):
        """Initialize file encryption module"""
        super().__init__(parent)
        self.app = app
        self.username = app.current_user or "default"
        
        self.files_to_process: List[str] = []
        self.processing = False
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create encryption widgets"""
        # Header
        header = ttk.Frame(self)
        header.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(header, text="← Back", command=self.app.show_dashboard, width=10).pack(side="left", padx=5)
        ttk.Label(header, text="🔒 File Encryption", font=("Segoe UI", 16, "bold")).pack(side="left", padx=10)
        
        # Info banner
        info_frame = ttk.Frame(self, relief="solid", borderwidth=1)
        info_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(
            info_frame,
            text="ℹ️ Drag & drop files or use the buttons below. AES-256 encryption with PBKDF2 key derivation.",
            font=("Segoe UI", 9),
            wraplength=800
        ).pack(padx=10, pady=8)
        
        # Main content
        content = ttk.Frame(self)
        content.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Left panel - File list
        left_panel = ttk.LabelFrame(content, text="Files to Process", padding=10)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        # Drop zone
        drop_frame = ttk.Frame(left_panel, relief="solid", borderwidth=2)
        drop_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        self.drop_label = ttk.Label(
            drop_frame,
            text="📁 Drag & Drop Files Here\n\nor use buttons below",
            font=("Segoe UI", 12),
            justify="center"
        )
        self.drop_label.pack(expand=True, pady=50)
        
        # File list
        list_frame = ttk.Frame(left_panel)
        list_frame.pack(fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        self.files_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            selectmode="extended",
            height=10
        )
        self.files_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.files_listbox.yview)
        
        # File buttons
        file_btn_frame = ttk.Frame(left_panel)
        file_btn_frame.pack(fill="x", pady=(10, 0))
        
        ttk.Button(file_btn_frame, text="+ Add Files", command=self._add_files, width=12).pack(side="left", padx=2)
        ttk.Button(file_btn_frame, text="+ Add Folder", command=self._add_folder, width=12).pack(side="left", padx=2)
        ttk.Button(file_btn_frame, text="Clear", command=self._clear_files, width=12).pack(side="left", padx=2)
        
        # Right panel - Options and actions
        right_panel = ttk.LabelFrame(content, text="Encryption Options", padding=10)
        right_panel.pack(side="right", fill="both", padx=(5, 0))
        
        # Operation mode
        ttk.Label(right_panel, text="Operation:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        self.operation_var = tk.StringVar(value="encrypt")
        ttk.Radiobutton(right_panel, text="🔒 Encrypt", variable=self.operation_var, value="encrypt").pack(anchor="w", pady=2)
        ttk.Radiobutton(right_panel, text="🔓 Decrypt", variable=self.operation_var, value="decrypt").pack(anchor="w", pady=2)
        
        ttk.Separator(right_panel, orient="horizontal").pack(fill="x", pady=15)
        
        # Password
        ttk.Label(right_panel, text="Password:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        self.password_var = tk.StringVar()
        password_entry = ttk.Entry(right_panel, textvariable=self.password_var, show="●", width=30)
        password_entry.pack(fill="x", pady=5)
        
        # Show password checkbox
        self.show_password_var = tk.BooleanVar(value=False)
        show_check = ttk.Checkbutton(
            right_panel,
            text="Show password",
            variable=self.show_password_var,
            command=lambda: password_entry.config(show="" if self.show_password_var.get() else "●")
        )
        show_check.pack(anchor="w", pady=2)
        
        # Password strength indicator
        self.strength_label = ttk.Label(right_panel, text="", font=("Segoe UI", 8))
        self.strength_label.pack(anchor="w", pady=2)
        self.password_var.trace('w', lambda *args: self._update_password_strength())
        
        ttk.Separator(right_panel, orient="horizontal").pack(fill="x", pady=15)
        
        # Output options
        ttk.Label(right_panel, text="After Processing:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        self.keep_original_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(right_panel, text="Keep original files", variable=self.keep_original_var).pack(anchor="w", pady=2)
        
        self.output_suffix_var = tk.StringVar(value=".encrypted")
        suffix_frame = ttk.Frame(right_panel)
        suffix_frame.pack(fill="x", pady=5)
        ttk.Label(suffix_frame, text="Output suffix:").pack(side="left")
        ttk.Entry(suffix_frame, textvariable=self.output_suffix_var, width=15).pack(side="left", padx=5)
        
        ttk.Separator(right_panel, orient="horizontal").pack(fill="x", pady=15)
        
        # Process button
        self.process_btn = ttk.Button(
            right_panel,
            text="▶ Start Processing",
            command=self._process_files,
            width=20
        )
        self.process_btn.pack(pady=10)
        
        # Progress
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            right_panel,
            variable=self.progress_var,
            maximum=100,
            mode="determinate"
        )
        self.progress_bar.pack(fill="x", pady=5)
        
        self.progress_label = ttk.Label(right_panel, text="Ready", font=("Segoe UI", 9))
        self.progress_label.pack(pady=5)
        
        # Status bar
        self.status_label = ttk.Label(self, text="Ready", relief="sunken")
        self.status_label.pack(fill="x", padx=10, pady=5)
        
        # Setup drag and drop (if available)
        try:
            self.drop_label.drop_target_register(DND_FILES)
            self.drop_label.dnd_bind('<<Drop>>', self._on_drop)
        except:
            # TkinterDnD not available, disable drag & drop
            self.drop_label.config(text="📁 Use buttons below to add files\n\n(Drag & drop not available)")
    
    def _on_drop(self, event):
        """Handle file drop event"""
        files = self.tk.splitlist(event.data)
        for file_path in files:
            if os.path.isfile(file_path):
                if file_path not in self.files_to_process:
                    self.files_to_process.append(file_path)
                    self.files_listbox.insert(tk.END, os.path.basename(file_path))
            elif os.path.isdir(file_path):
                self._add_files_from_directory(file_path)
        
        self._update_status()
    
    def _add_files(self):
        """Add files via file dialog"""
        files = filedialog.askopenfilenames(title="Select Files to Encrypt/Decrypt")
        for file_path in files:
            if file_path not in self.files_to_process:
                self.files_to_process.append(file_path)
                self.files_listbox.insert(tk.END, os.path.basename(file_path))
        
        self._update_status()
    
    def _add_folder(self):
        """Add all files from a folder"""
        folder = filedialog.askdirectory(title="Select Folder")
        if folder:
            self._add_files_from_directory(folder)
            self._update_status()
    
    def _add_files_from_directory(self, directory: str):
        """Add all files from directory recursively"""
        for root, dirs, files in os.walk(directory):
            for file in files:
                file_path = os.path.join(root, file)
                if file_path not in self.files_to_process:
                    self.files_to_process.append(file_path)
                    self.files_listbox.insert(tk.END, os.path.basename(file_path))
    
    def _clear_files(self):
        """Clear file list"""
        self.files_to_process.clear()
        self.files_listbox.delete(0, tk.END)
        self._update_status()
    
    def _update_status(self):
        """Update status label"""
        count = len(self.files_to_process)
        self.status_label.config(text=f"{count} file(s) ready to process")
    
    def _update_password_strength(self):
        """Update password strength indicator"""
        password = self.password_var.get()
        if not password:
            self.strength_label.config(text="", foreground="")
            return
        
        strength = 0
        if len(password) >= 8:
            strength += 1
        if len(password) >= 12:
            strength += 1
        if any(c.isupper() for c in password):
            strength += 1
        if any(c.islower() for c in password):
            strength += 1
        if any(c.isdigit() for c in password):
            strength += 1
        if any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
            strength += 1
        
        if strength <= 2:
            self.strength_label.config(text="⚠️ Weak password", foreground="red")
        elif strength <= 4:
            self.strength_label.config(text="⚡ Medium password", foreground="orange")
        else:
            self.strength_label.config(text="✅ Strong password", foreground="green")
    
    def _process_files(self):
        """Process files (encrypt or decrypt)"""
        if self.processing:
            messagebox.showwarning("Processing", "Already processing files")
            return
        
        if not self.files_to_process:
            messagebox.showwarning("No Files", "Please add files to process")
            return
        
        password = self.password_var.get()
        if not password:
            messagebox.showwarning("Password Required", "Please enter a password")
            return
        
        if len(password) < 6:
            messagebox.showwarning("Weak Password", "Password should be at least 6 characters")
            return
        
        # Confirm operation
        operation = self.operation_var.get()
        count = len(self.files_to_process)
        
        if not messagebox.askyesno(
            "Confirm",
            f"Are you sure you want to {operation} {count} file(s)?"
        ):
            return
        
        # Start processing in background thread
        self.processing = True
        self.process_btn.config(state="disabled")
        
        thread = threading.Thread(target=self._process_files_thread, args=(password,), daemon=True)
        thread.start()
    
    def _process_files_thread(self, password: str):
        """Process files in background thread"""
        operation = self.operation_var.get()
        keep_original = self.keep_original_var.get()
        suffix = self.output_suffix_var.get()
        
        total = len(self.files_to_process)
        success_count = 0
        error_count = 0
        
        for i, file_path in enumerate(self.files_to_process):
            try:
                # Update progress
                progress = (i / total) * 100
                self.progress_var.set(progress)
                self.progress_label.config(text=f"Processing {i+1}/{total}: {os.path.basename(file_path)}")
                
                if operation == "encrypt":
                    output_path = file_path + suffix
                    self._encrypt_file(file_path, output_path, password)
                else:
                    # Remove suffix for decryption
                    if file_path.endswith(suffix):
                        output_path = file_path[:-len(suffix)]
                    else:
                        output_path = file_path + ".decrypted"
                    self._decrypt_file(file_path, output_path, password)
                
                # Delete original if requested
                if not keep_original:
                    os.remove(file_path)
                
                success_count += 1
                
            except Exception as e:
                error_count += 1
                print(f"Error processing {file_path}: {e}")
        
        # Complete
        self.progress_var.set(100)
        self.progress_label.config(text=f"Complete: {success_count} success, {error_count} errors")
        self.processing = False
        self.process_btn.config(state="normal")
        
        # Show result
        self.after(0, lambda: messagebox.showinfo(
            "Complete",
            f"Processing complete!\n\nSuccess: {success_count}\nErrors: {error_count}"
        ))
        
        # Clear list
        self.after(0, self._clear_files)
    
    def _encrypt_file(self, input_path: str, output_path: str, password: str):
        """Encrypt a file with AES-256"""
        # Generate salt and derive key
        salt = secrets.token_bytes(32)
        key = self._derive_key(password, salt)
        
        # Generate IV
        iv = secrets.token_bytes(16)
        
        # Read file
        with open(input_path, 'rb') as f:
            plaintext = f.read()
        
        # Pad plaintext
        padder = sym_padding.PKCS7(128).padder()
        padded_data = padder.update(plaintext) + padder.finalize()
        
        # Encrypt
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        encryptor = cipher.encryptor()
        ciphertext = encryptor.update(padded_data) + encryptor.finalize()
        
        # Write encrypted file: salt + iv + ciphertext
        with open(output_path, 'wb') as f:
            f.write(salt)
            f.write(iv)
            f.write(ciphertext)
    
    def _decrypt_file(self, input_path: str, output_path: str, password: str):
        """Decrypt a file with AES-256"""
        # Read encrypted file
        with open(input_path, 'rb') as f:
            salt = f.read(32)
            iv = f.read(16)
            ciphertext = f.read()
        
        # Derive key
        key = self._derive_key(password, salt)
        
        # Decrypt
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        padded_plaintext = decryptor.update(ciphertext) + decryptor.finalize()
        
        # Unpad
        unpadder = sym_padding.PKCS7(128).unpadder()
        plaintext = unpadder.update(padded_plaintext) + unpadder.finalize()
        
        # Write decrypted file
        with open(output_path, 'wb') as f:
            f.write(plaintext)
    
    def _derive_key(self, password: str, salt: bytes) -> bytes:
        """Derive encryption key from password using PBKDF2"""
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        return kdf.derive(password.encode())


# Made with Bob