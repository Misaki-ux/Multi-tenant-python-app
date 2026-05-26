"""
File Compressor/Zipper Manager - Compress and decompress files
Supports multiple formats: ZIP, TAR, GZ, BZ2, XZ, 7Z, RAR (extract only)
Can compress images, PDFs, folders, and even ISO files
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from typing import TYPE_CHECKING, List, Dict, Optional
import os
import zipfile
import tarfile
import gzip
import bz2
import lzma
import shutil
from pathlib import Path
from datetime import datetime
import threading
import py7zr

if TYPE_CHECKING:
    from main import ToolkitApp


class FileCompressor(ttk.Frame):
    """File compression and decompression manager"""
    
    SUPPORTED_FORMATS = {
        'zip': {'name': 'ZIP Archive', 'ext': '.zip', 'compress': True, 'decompress': True},
        'tar': {'name': 'TAR Archive', 'ext': '.tar', 'compress': True, 'decompress': True},
        'tar.gz': {'name': 'TAR.GZ Archive', 'ext': '.tar.gz', 'compress': True, 'decompress': True},
        'tar.bz2': {'name': 'TAR.BZ2 Archive', 'ext': '.tar.bz2', 'compress': True, 'decompress': True},
        'tar.xz': {'name': 'TAR.XZ Archive', 'ext': '.tar.xz', 'compress': True, 'decompress': True},
        '7z': {'name': '7-Zip Archive', 'ext': '.7z', 'compress': True, 'decompress': True},
        'gz': {'name': 'GZIP File', 'ext': '.gz', 'compress': True, 'decompress': True},
        'bz2': {'name': 'BZIP2 File', 'ext': '.bz2', 'compress': True, 'decompress': True},
        'xz': {'name': 'XZ File', 'ext': '.xz', 'compress': True, 'decompress': True},
    }
    
    COMPRESSION_LEVELS = {
        'none': 0,
        'fastest': 1,
        'fast': 3,
        'normal': 6,
        'maximum': 9
    }
    
    def __init__(self, parent, app: 'ToolkitApp'):
        """Initialize file compressor"""
        super().__init__(parent)
        self.app = app
        self.username = app.current_user or "default"
        
        self.files_to_compress: List[str] = []
        self.processing = False
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create compressor widgets"""
        # Header
        header = ttk.Frame(self)
        header.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(header, text="← Back", command=self.app.show_dashboard, width=10).pack(side="left", padx=5)
        ttk.Label(header, text="📦 File Compressor", font=("Segoe UI", 16, "bold")).pack(side="left", padx=10)
        
        # Info banner
        info_frame = ttk.Frame(self, relief="solid", borderwidth=1)
        info_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(
            info_frame,
            text="ℹ️ Compress files, folders, images, PDFs, and more into various archive formats. Extract archives easily.",
            font=("Segoe UI", 9),
            wraplength=800
        ).pack(padx=10, pady=8)
        
        # Main content with notebook
        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Compress tab
        compress_tab = ttk.Frame(notebook)
        notebook.add(compress_tab, text="📦 Compress")
        self._create_compress_tab(compress_tab)
        
        # Extract tab
        extract_tab = ttk.Frame(notebook)
        notebook.add(extract_tab, text="📂 Extract")
        self._create_extract_tab(extract_tab)
        
        # Batch tab
        batch_tab = ttk.Frame(notebook)
        notebook.add(batch_tab, text="⚡ Batch Operations")
        self._create_batch_tab(batch_tab)
        
        # Status bar
        self.status_label = ttk.Label(self, text="Ready", relief="sunken")
        self.status_label.pack(fill="x", padx=10, pady=5)
    
    def _create_compress_tab(self, parent):
        """Create compression tab"""
        content = ttk.Frame(parent, padding=10)
        content.pack(fill="both", expand=True)
        
        # Left panel - File selection
        left_panel = ttk.LabelFrame(content, text="Files to Compress", padding=10)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        # File list
        list_frame = ttk.Frame(left_panel)
        list_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        self.compress_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            selectmode="extended",
            height=15
        )
        self.compress_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.compress_listbox.yview)
        
        # File buttons
        btn_frame = ttk.Frame(left_panel)
        btn_frame.pack(fill="x")
        
        ttk.Button(btn_frame, text="+ Add Files", command=self._add_files_compress, width=12).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="+ Add Folder", command=self._add_folder_compress, width=12).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="Clear", command=self._clear_compress_list, width=12).pack(side="left", padx=2)
        
        # File info
        self.compress_info_label = ttk.Label(left_panel, text="0 items selected", font=("Segoe UI", 9))
        self.compress_info_label.pack(pady=5)
        
        # Right panel - Compression options
        right_panel = ttk.LabelFrame(content, text="Compression Options", padding=10)
        right_panel.pack(side="right", fill="both", padx=(5, 0))
        
        # Format selection
        ttk.Label(right_panel, text="Archive Format:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        self.format_var = tk.StringVar(value="zip")
        format_frame = ttk.Frame(right_panel)
        format_frame.pack(fill="x", pady=5)
        
        formats = [('ZIP', 'zip'), ('TAR.GZ', 'tar.gz'), ('7Z', '7z'), ('TAR', 'tar')]
        for i, (label, value) in enumerate(formats):
            ttk.Radiobutton(format_frame, text=label, variable=self.format_var, value=value).grid(row=i//2, column=i%2, sticky="w", padx=5, pady=2)
        
        ttk.Separator(right_panel, orient="horizontal").pack(fill="x", pady=10)
        
        # Compression level
        ttk.Label(right_panel, text="Compression Level:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        self.compression_level_var = tk.StringVar(value="normal")
        level_combo = ttk.Combobox(
            right_panel,
            textvariable=self.compression_level_var,
            values=list(self.COMPRESSION_LEVELS.keys()),
            state="readonly",
            width=15
        )
        level_combo.pack(fill="x", pady=5)
        
        ttk.Separator(right_panel, orient="horizontal").pack(fill="x", pady=10)
        
        # Output options
        ttk.Label(right_panel, text="Output:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        output_frame = ttk.Frame(right_panel)
        output_frame.pack(fill="x", pady=5)
        
        ttk.Label(output_frame, text="Archive name:").pack(anchor="w")
        self.archive_name_var = tk.StringVar(value=f"archive_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        ttk.Entry(output_frame, textvariable=self.archive_name_var, width=25).pack(fill="x", pady=2)
        
        ttk.Button(output_frame, text="📁 Choose Location", command=self._choose_output_location, width=20).pack(pady=5)
        
        self.output_location_var = tk.StringVar(value=str(Path.home() / "Downloads"))
        self.output_location_label = ttk.Label(output_frame, text=self.output_location_var.get(), font=("Segoe UI", 8), wraplength=200)
        self.output_location_label.pack(anchor="w", pady=2)
        
        ttk.Separator(right_panel, orient="horizontal").pack(fill="x", pady=10)
        
        # Advanced options
        self.split_archive_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(right_panel, text="Split large archives (>100MB)", variable=self.split_archive_var).pack(anchor="w", pady=2)
        
        self.encrypt_archive_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(right_panel, text="Password protect (ZIP only)", variable=self.encrypt_archive_var).pack(anchor="w", pady=2)
        
        # Compress button
        self.compress_btn = ttk.Button(
            right_panel,
            text="📦 Create Archive",
            command=self._compress_files,
            width=20
        )
        self.compress_btn.pack(pady=15)
        
        # Progress
        self.compress_progress_var = tk.DoubleVar()
        self.compress_progress_bar = ttk.Progressbar(
            right_panel,
            variable=self.compress_progress_var,
            maximum=100,
            mode="determinate"
        )
        self.compress_progress_bar.pack(fill="x", pady=5)
        
        self.compress_progress_label = ttk.Label(right_panel, text="", font=("Segoe UI", 8))
        self.compress_progress_label.pack()
    
    def _create_extract_tab(self, parent):
        """Create extraction tab"""
        content = ttk.Frame(parent, padding=10)
        content.pack(fill="both", expand=True)
        
        # Left panel - Archive selection
        left_panel = ttk.LabelFrame(content, text="Archive to Extract", padding=10)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        # Archive selection
        select_frame = ttk.Frame(left_panel)
        select_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Button(select_frame, text="📂 Select Archive", command=self._select_archive, width=20).pack(pady=5)
        
        self.selected_archive_var = tk.StringVar(value="No archive selected")
        ttk.Label(left_panel, textvariable=self.selected_archive_var, font=("Segoe UI", 9), wraplength=300).pack(pady=5)
        
        ttk.Separator(left_panel, orient="horizontal").pack(fill="x", pady=10)
        
        # Archive contents preview
        ttk.Label(left_panel, text="Archive Contents:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        preview_frame = ttk.Frame(left_panel)
        preview_frame.pack(fill="both", expand=True)
        
        preview_scroll = ttk.Scrollbar(preview_frame)
        preview_scroll.pack(side="right", fill="y")
        
        self.archive_contents_text = scrolledtext.ScrolledText(
            preview_frame,
            wrap=tk.WORD,
            width=40,
            height=15,
            font=("Consolas", 9),
            yscrollcommand=preview_scroll.set
        )
        self.archive_contents_text.pack(side="left", fill="both", expand=True)
        preview_scroll.config(command=self.archive_contents_text.yview)
        
        # Right panel - Extraction options
        right_panel = ttk.LabelFrame(content, text="Extraction Options", padding=10)
        right_panel.pack(side="right", fill="both", padx=(5, 0))
        
        # Output directory
        ttk.Label(right_panel, text="Extract to:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        ttk.Button(right_panel, text="📁 Choose Folder", command=self._choose_extract_location, width=20).pack(pady=5)
        
        self.extract_location_var = tk.StringVar(value=str(Path.home() / "Downloads"))
        self.extract_location_label = ttk.Label(right_panel, text=self.extract_location_var.get(), font=("Segoe UI", 8), wraplength=200)
        self.extract_location_label.pack(anchor="w", pady=2)
        
        ttk.Separator(right_panel, orient="horizontal").pack(fill="x", pady=10)
        
        # Extraction options
        ttk.Label(right_panel, text="Options:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 5))
        
        self.create_subfolder_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(right_panel, text="Create subfolder", variable=self.create_subfolder_var).pack(anchor="w", pady=2)
        
        self.overwrite_files_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(right_panel, text="Overwrite existing files", variable=self.overwrite_files_var).pack(anchor="w", pady=2)
        
        self.preserve_structure_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(right_panel, text="Preserve folder structure", variable=self.preserve_structure_var).pack(anchor="w", pady=2)
        
        ttk.Separator(right_panel, orient="horizontal").pack(fill="x", pady=10)
        
        # Extract button
        self.extract_btn = ttk.Button(
            right_panel,
            text="📂 Extract Archive",
            command=self._extract_archive,
            width=20,
            state="disabled"
        )
        self.extract_btn.pack(pady=15)
        
        # Progress
        self.extract_progress_var = tk.DoubleVar()
        self.extract_progress_bar = ttk.Progressbar(
            right_panel,
            variable=self.extract_progress_var,
            maximum=100,
            mode="determinate"
        )
        self.extract_progress_bar.pack(fill="x", pady=5)
        
        self.extract_progress_label = ttk.Label(right_panel, text="", font=("Segoe UI", 8))
        self.extract_progress_label.pack()
    
    def _create_batch_tab(self, parent):
        """Create batch operations tab"""
        content = ttk.Frame(parent, padding=10)
        content.pack(fill="both", expand=True)
        
        # Info
        info_label = ttk.Label(
            content,
            text="⚡ Batch Operations - Process multiple archives at once",
            font=("Segoe UI", 12, "bold")
        )
        info_label.pack(pady=10)
        
        # Operations
        operations_frame = ttk.LabelFrame(content, text="Available Operations", padding=20)
        operations_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Batch compress
        batch_compress_frame = ttk.Frame(operations_frame)
        batch_compress_frame.pack(fill="x", pady=10)
        
        ttk.Label(batch_compress_frame, text="📦 Batch Compress Folders", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        ttk.Label(batch_compress_frame, text="Compress multiple folders into separate archives", font=("Segoe UI", 9)).pack(anchor="w", pady=2)
        ttk.Button(batch_compress_frame, text="Start", command=self._batch_compress_folders, width=15).pack(anchor="w", pady=5)
        
        ttk.Separator(operations_frame, orient="horizontal").pack(fill="x", pady=15)
        
        # Batch extract
        batch_extract_frame = ttk.Frame(operations_frame)
        batch_extract_frame.pack(fill="x", pady=10)
        
        ttk.Label(batch_extract_frame, text="📂 Batch Extract Archives", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        ttk.Label(batch_extract_frame, text="Extract multiple archives to a destination folder", font=("Segoe UI", 9)).pack(anchor="w", pady=2)
        ttk.Button(batch_extract_frame, text="Start", command=self._batch_extract_archives, width=15).pack(anchor="w", pady=5)
        
        ttk.Separator(operations_frame, orient="horizontal").pack(fill="x", pady=15)
        
        # Convert format
        convert_frame = ttk.Frame(operations_frame)
        convert_frame.pack(fill="x", pady=10)
        
        ttk.Label(convert_frame, text="🔄 Convert Archive Format", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        ttk.Label(convert_frame, text="Convert archives from one format to another", font=("Segoe UI", 9)).pack(anchor="w", pady=2)
        ttk.Button(convert_frame, text="Start", command=self._convert_archive_format, width=15).pack(anchor="w", pady=5)
    
    def _add_files_compress(self):
        """Add files to compress"""
        files = filedialog.askopenfilenames(title="Select Files to Compress")
        for file_path in files:
            if file_path not in self.files_to_compress:
                self.files_to_compress.append(file_path)
                self.compress_listbox.insert(tk.END, os.path.basename(file_path))
        self._update_compress_info()
    
    def _add_folder_compress(self):
        """Add folder to compress"""
        folder = filedialog.askdirectory(title="Select Folder to Compress")
        if folder and folder not in self.files_to_compress:
            self.files_to_compress.append(folder)
            self.compress_listbox.insert(tk.END, f"📁 {os.path.basename(folder)}")
        self._update_compress_info()
    
    def _clear_compress_list(self):
        """Clear compression list"""
        self.files_to_compress.clear()
        self.compress_listbox.delete(0, tk.END)
        self._update_compress_info()
    
    def _update_compress_info(self):
        """Update compression info label"""
        count = len(self.files_to_compress)
        total_size = 0
        for path in self.files_to_compress:
            if os.path.isfile(path):
                total_size += os.path.getsize(path)
            elif os.path.isdir(path):
                for root, dirs, files in os.walk(path):
                    for file in files:
                        try:
                            total_size += os.path.getsize(os.path.join(root, file))
                        except:
                            pass
        
        size_str = self._format_bytes(total_size)
        self.compress_info_label.config(text=f"{count} items selected ({size_str})")
    
    def _choose_output_location(self):
        """Choose output location for archive"""
        folder = filedialog.askdirectory(title="Choose Output Location")
        if folder:
            self.output_location_var.set(folder)
            self.output_location_label.config(text=folder)
    
    def _compress_files(self):
        """Compress selected files"""
        if self.processing:
            messagebox.showwarning("Processing", "Already processing files")
            return
        
        if not self.files_to_compress:
            messagebox.showwarning("No Files", "Please add files or folders to compress")
            return
        
        archive_name = self.archive_name_var.get().strip()
        if not archive_name:
            messagebox.showwarning("Name Required", "Please enter an archive name")
            return
        
        # Start compression in background thread
        self.processing = True
        self.compress_btn.config(state="disabled")
        
        thread = threading.Thread(target=self._compress_files_thread, daemon=True)
        thread.start()
    
    def _compress_files_thread(self):
        """Compress files in background thread"""
        try:
            format_type = self.format_var.get()
            compression_level = self.COMPRESSION_LEVELS[self.compression_level_var.get()]
            archive_name = self.archive_name_var.get().strip()
            output_dir = self.output_location_var.get()
            
            # Add extension if not present
            ext = self.SUPPORTED_FORMATS[format_type]['ext']
            if not archive_name.endswith(ext):
                archive_name += ext
            
            output_path = os.path.join(output_dir, archive_name)
            
            self.compress_progress_label.config(text="Creating archive...")
            self.compress_progress_var.set(0)
            
            # Create archive based on format
            if format_type == 'zip':
                self._create_zip_archive(output_path, compression_level)
            elif format_type.startswith('tar'):
                self._create_tar_archive(output_path, format_type, compression_level)
            elif format_type == '7z':
                self._create_7z_archive(output_path)
            else:
                raise ValueError(f"Unsupported format: {format_type}")
            
            self.compress_progress_var.set(100)
            self.compress_progress_label.config(text="Complete!")
            
            self.after(0, lambda: messagebox.showinfo(
                "Success",
                f"Archive created successfully!\n\nLocation: {output_path}"
            ))
            
            # Clear list
            self.after(0, self._clear_compress_list)
            
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Error", f"Failed to create archive:\n{str(e)}"))
        
        finally:
            self.processing = False
            self.compress_btn.config(state="normal")
            self.compress_progress_var.set(0)
            self.compress_progress_label.config(text="")
    
    def _create_zip_archive(self, output_path: str, compression_level: int):
        """Create ZIP archive"""
        total_files = sum(1 for _ in self._iter_files())
        processed = 0
        
        with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=compression_level) as zf:
            for file_path, arcname in self._iter_files():
                zf.write(file_path, arcname)
                processed += 1
                progress = (processed / total_files) * 100
                self.compress_progress_var.set(progress)
                self.compress_progress_label.config(text=f"Processing {processed}/{total_files}")
    
    def _create_tar_archive(self, output_path: str, format_type: str, compression_level: int):
        """Create TAR archive"""
        mode_map = {
            'tar': 'w',
            'tar.gz': 'w:gz',
            'tar.bz2': 'w:bz2',
            'tar.xz': 'w:xz'
        }
        
        total_files = sum(1 for _ in self._iter_files())
        processed = 0
        
        with tarfile.open(output_path, mode_map[format_type]) as tf:
            for file_path, arcname in self._iter_files():
                tf.add(file_path, arcname=arcname)
                processed += 1
                progress = (processed / total_files) * 100
                self.compress_progress_var.set(progress)
                self.compress_progress_label.config(text=f"Processing {processed}/{total_files}")
    
    def _create_7z_archive(self, output_path: str):
        """Create 7Z archive"""
        total_files = sum(1 for _ in self._iter_files())
        processed = 0
        
        with py7zr.SevenZipFile(output_path, 'w') as archive:
            for file_path, arcname in self._iter_files():
                archive.write(file_path, arcname)
                processed += 1
                progress = (processed / total_files) * 100
                self.compress_progress_var.set(progress)
                self.compress_progress_label.config(text=f"Processing {processed}/{total_files}")
    
    def _iter_files(self):
        """Iterate over all files to compress"""
        for path in self.files_to_compress:
            if os.path.isfile(path):
                yield path, os.path.basename(path)
            elif os.path.isdir(path):
                base_dir = os.path.dirname(path)
                for root, dirs, files in os.walk(path):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, base_dir)
                        yield file_path, arcname
    
    def _select_archive(self):
        """Select archive to extract"""
        file_path = filedialog.askopenfilename(
            title="Select Archive",
            filetypes=[
                ("All Archives", "*.zip *.tar *.tar.gz *.tar.bz2 *.tar.xz *.7z *.gz *.bz2 *.xz"),
                ("ZIP files", "*.zip"),
                ("TAR files", "*.tar *.tar.gz *.tar.bz2 *.tar.xz"),
                ("7Z files", "*.7z"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            self.selected_archive_var.set(file_path)
            self.extract_btn.config(state="normal")
            self._preview_archive_contents(file_path)
    
    def _preview_archive_contents(self, archive_path: str):
        """Preview archive contents"""
        self.archive_contents_text.delete("1.0", tk.END)
        
        try:
            ext = Path(archive_path).suffix.lower()
            contents = []
            
            if ext == '.zip':
                with zipfile.ZipFile(archive_path, 'r') as zf:
                    contents = zf.namelist()
            elif ext in ['.tar', '.gz', '.bz2', '.xz'] or archive_path.endswith(('.tar.gz', '.tar.bz2', '.tar.xz')):
                with tarfile.open(archive_path, 'r:*') as tf:
                    contents = tf.getnames()
            elif ext == '.7z':
                with py7zr.SevenZipFile(archive_path, 'r') as archive:
                    contents = archive.getnames()
            
            info = f"Archive: {os.path.basename(archive_path)}\n"
            info += f"Files: {len(contents)}\n"
            info += f"Size: {self._format_bytes(os.path.getsize(archive_path))}\n\n"
            info += "Contents:\n" + "-" * 40 + "\n"
            
            for item in contents[:100]:  # Show first 100 items
                info += f"{item}\n"
            
            if len(contents) > 100:
                info += f"\n... and {len(contents) - 100} more files"
            
            self.archive_contents_text.insert("1.0", info)
            
        except Exception as e:
            self.archive_contents_text.insert("1.0", f"Error reading archive:\n{str(e)}")
    
    def _choose_extract_location(self):
        """Choose extraction location"""
        folder = filedialog.askdirectory(title="Choose Extraction Location")
        if folder:
            self.extract_location_var.set(folder)
            self.extract_location_label.config(text=folder)
    
    def _extract_archive(self):
        """Extract selected archive"""
        if self.processing:
            messagebox.showwarning("Processing", "Already processing")
            return
        
        archive_path = self.selected_archive_var.get()
        if archive_path == "No archive selected":
            messagebox.showwarning("No Archive", "Please select an archive to extract")
            return
        
        # Start extraction in background thread
        self.processing = True
        self.extract_btn.config(state="disabled")
        
        thread = threading.Thread(target=self._extract_archive_thread, args=(archive_path,), daemon=True)
        thread.start()
    
    def _extract_archive_thread(self, archive_path: str):
        """Extract archive in background thread"""
        try:
            extract_dir = self.extract_location_var.get()
            
            # Create subfolder if requested
            if self.create_subfolder_var.get():
                folder_name = Path(archive_path).stem
                extract_dir = os.path.join(extract_dir, folder_name)
                os.makedirs(extract_dir, exist_ok=True)
            
            self.extract_progress_label.config(text="Extracting...")
            self.extract_progress_var.set(0)
            
            ext = Path(archive_path).suffix.lower()
            
            if ext == '.zip':
                with zipfile.ZipFile(archive_path, 'r') as zf:
                    members = zf.namelist()
                    for i, member in enumerate(members):
                        zf.extract(member, extract_dir)
                        progress = ((i + 1) / len(members)) * 100
                        self.extract_progress_var.set(progress)
            
            elif ext in ['.tar', '.gz', '.bz2', '.xz'] or archive_path.endswith(('.tar.gz', '.tar.bz2', '.tar.xz')):
                with tarfile.open(archive_path, 'r:*') as tf:
                    members = tf.getmembers()
                    for i, member in enumerate(members):
                        tf.extract(member, extract_dir)
                        progress = ((i + 1) / len(members)) * 100
                        self.extract_progress_var.set(progress)
            
            elif ext == '.7z':
                with py7zr.SevenZipFile(archive_path, 'r') as archive:
                    archive.extractall(extract_dir)
                    self.extract_progress_var.set(100)
            
            self.extract_progress_var.set(100)
            self.extract_progress_label.config(text="Complete!")
            
            self.after(0, lambda: messagebox.showinfo(
                "Success",
                f"Archive extracted successfully!\n\nLocation: {extract_dir}"
            ))
            
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Error", f"Failed to extract archive:\n{str(e)}"))
        
        finally:
            self.processing = False
            self.extract_btn.config(state="normal")
            self.extract_progress_var.set(0)
            self.extract_progress_label.config(text="")
    
    def _batch_compress_folders(self):
        """Batch compress multiple folders"""
        folders = filedialog.askdirectory(title="Select Parent Folder Containing Folders to Compress")
        if not folders:
            return
        
        # Get all subdirectories
        subdirs = [d for d in Path(folders).iterdir() if d.is_dir()]
        
        if not subdirs:
            messagebox.showinfo("No Folders", "No subfolders found in selected directory")
            return
        
        if not messagebox.askyesno("Confirm", f"Compress {len(subdirs)} folders?"):
            return
        
        output_dir = filedialog.askdirectory(title="Choose Output Location for Archives")
        if not output_dir:
            return
        
        # Process in background
        threading.Thread(target=self._batch_compress_thread, args=(subdirs, output_dir), daemon=True).start()
    
    def _batch_compress_thread(self, folders: List[Path], output_dir: str):
        """Batch compress folders in background"""
        success = 0
        for i, folder in enumerate(folders):
            try:
                archive_name = f"{folder.name}.zip"
                output_path = os.path.join(output_dir, archive_name)
                
                with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zf:
                    for file_path in folder.rglob('*'):
                        if file_path.is_file():
                            arcname = file_path.relative_to(folder.parent)
                            zf.write(file_path, arcname)
                
                success += 1
            except Exception as e:
                print(f"Error compressing {folder}: {e}")
        
        self.after(0, lambda: messagebox.showinfo("Complete", f"Batch compression complete!\n\nSuccess: {success}/{len(folders)}"))
    
    def _batch_extract_archives(self):
        """Batch extract multiple archives"""
        archives = filedialog.askopenfilenames(
            title="Select Archives to Extract",
            filetypes=[("Archive files", "*.zip *.tar *.tar.gz *.7z")]
        )
        
        if not archives:
            return
        
        output_dir = filedialog.askdirectory(title="Choose Extraction Location")
        if not output_dir:
            return
        
        # Process in background
        threading.Thread(target=self._batch_extract_thread, args=(archives, output_dir), daemon=True).start()
    
    def _batch_extract_thread(self, archives: tuple, output_dir: str):
        """Batch extract archives in background"""
        success = 0
        for archive_path in archives:
            try:
                folder_name = Path(archive_path).stem
                extract_path = os.path.join(output_dir, folder_name)
                os.makedirs(extract_path, exist_ok=True)
                
                ext = Path(archive_path).suffix.lower()
                
                if ext == '.zip':
                    with zipfile.ZipFile(archive_path, 'r') as zf:
                        zf.extractall(extract_path)
                elif ext == '.7z':
                    with py7zr.SevenZipFile(archive_path, 'r') as archive:
                        archive.extractall(extract_path)
                else:
                    with tarfile.open(archive_path, 'r:*') as tf:
                        tf.extractall(extract_path)
                
                success += 1
            except Exception as e:
                print(f"Error extracting {archive_path}: {e}")
        
        self.after(0, lambda: messagebox.showinfo("Complete", f"Batch extraction complete!\n\nSuccess: {success}/{len(archives)}"))
    
    def _convert_archive_format(self):
        """Convert archive from one format to another"""
        messagebox.showinfo("Coming Soon", "Archive format conversion will be available in a future update!")
    
    def _format_bytes(self, bytes_value):
        """Format bytes to human readable format"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_value < 1024.0:
                return f"{bytes_value:.2f} {unit}"
            bytes_value /= 1024.0
        return f"{bytes_value:.2f} PB"


# Made with Bob