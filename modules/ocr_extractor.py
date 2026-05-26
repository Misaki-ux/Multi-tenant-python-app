"""
OCR Text Extractor - Extract text from images, PDFs, and screenshots
Supports batch processing with Tesseract OCR
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from typing import TYPE_CHECKING, List
import os
from pathlib import Path
import threading
from PIL import Image, ImageGrab
import io

if TYPE_CHECKING:
    from main import ToolkitApp


class OCRExtractor(ttk.Frame):
    """OCR text extraction from images and PDFs"""
    
    def __init__(self, parent, app: 'ToolkitApp'):
        """Initialize OCR extractor"""
        super().__init__(parent)
        self.app = app
        self.username = app.current_user or "default"
        
        self.files_to_process: List[str] = []
        self.processing = False
        self.extracted_texts = {}
        
        # Check if Tesseract is available
        self.tesseract_available = self._check_tesseract()
        
        self._create_widgets()
    
    def _check_tesseract(self) -> bool:
        """Check if Tesseract OCR is installed"""
        try:
            import pytesseract
            # Try to get version
            pytesseract.get_tesseract_version()
            return True
        except:
            return False
    
    def _create_widgets(self):
        """Create OCR widgets"""
        # Header
        header = ttk.Frame(self)
        header.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(header, text="← Back", command=self.app.show_dashboard, width=10).pack(side="left", padx=5)
        ttk.Label(header, text="👁️ OCR Text Extractor", font=("Segoe UI", 16, "bold")).pack(side="left", padx=10)
        
        # Tesseract status
        if not self.tesseract_available:
            warning_frame = ttk.Frame(self, relief="solid", borderwidth=1)
            warning_frame.pack(fill="x", padx=10, pady=5)
            
            ttk.Label(
                warning_frame,
                text="⚠️ Tesseract OCR not found! Please install Tesseract and pytesseract.\nWindows: Download from https://github.com/UB-Mannheim/tesseract/wiki\nLinux: sudo apt-get install tesseract-ocr\nMac: brew install tesseract",
                font=("Segoe UI", 9),
                foreground="red",
                wraplength=800
            ).pack(padx=10, pady=8)
        
        # Info banner
        info_frame = ttk.Frame(self, relief="solid", borderwidth=1)
        info_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(
            info_frame,
            text="ℹ️ Extract text from images (PNG, JPG, BMP), PDFs, or capture screenshots. Supports batch processing.",
            font=("Segoe UI", 9),
            wraplength=800
        ).pack(padx=10, pady=8)
        
        # Main content
        main_container = ttk.Frame(self)
        main_container.pack(fill="both", expand=True)
        
        # Centered content frame
        content = ttk.Frame(main_container)
        content.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Left panel - File list and actions
        left_panel = ttk.LabelFrame(content, text="Source Files", padding=10)
        left_panel.pack(side="left", fill="both", expand=True, padx=(10, 5), pady=5)
        
        # Action buttons
        action_frame = ttk.Frame(left_panel)
        action_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        ttk.Button(action_frame, text="📷 Screenshot", command=self._capture_screenshot, width=15).pack(side="left", padx=2, expand=True)
        ttk.Button(action_frame, text="🖼️ Add Images", command=self._add_images, width=15).pack(side="left", padx=2, expand=True)
        ttk.Button(action_frame, text="📄 Add PDFs", command=self._add_pdfs, width=15).pack(side="left", padx=2, expand=True)
        ttk.Button(action_frame, text="📁 Add Folder", command=self._add_folder, width=15).pack(side="left", padx=2, expand=True)
        
        # File list
        list_frame = ttk.Frame(left_panel)
        list_frame.pack(fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        self.files_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            selectmode="extended",
            height=15
        )
        self.files_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.files_listbox.yview)
        self.files_listbox.bind("<<ListboxSelect>>", self._on_file_select)
        
        # File management buttons
        file_btn_frame = ttk.Frame(left_panel)
        file_btn_frame.pack(fill="both", expand=True, pady=(10, 0))
        
        ttk.Button(file_btn_frame, text="Clear All", command=self._clear_files, width=12).pack(side="left", padx=2, expand=True)
        ttk.Button(file_btn_frame, text="Remove Selected", command=self._remove_selected, width=15).pack(side="left", padx=2, expand=True)
        
        # Right panel - OCR options and results
        right_panel = ttk.Frame(content)
        right_panel.pack(side="right", fill="both", expand=True, padx=(5, 10))
        
        # OCR options
        options_frame = ttk.LabelFrame(right_panel, text="OCR Options", padding=10)
        options_frame.pack(fill="x", pady=(0, 5), padx=5)
        
        # Language selection
        lang_frame = ttk.Frame(options_frame)
        lang_frame.pack(fill="x", pady=5)
        
        ttk.Label(lang_frame, text="Language:").pack(side="left", padx=5)
        self.language_var = tk.StringVar(value="eng")
        lang_combo = ttk.Combobox(lang_frame, textvariable=self.language_var, width=15, state="readonly")
        lang_combo['values'] = ["eng", "fra", "deu", "spa", "ita", "por", "rus", "chi_sim", "jpn", "kor"]
        lang_combo.pack(side="left", padx=5, expand=True)
        
        # PSM mode
        psm_frame = ttk.Frame(options_frame)
        psm_frame.pack(fill="x", pady=5)
        
        ttk.Label(psm_frame, text="Page Segmentation:").pack(side="left", padx=5)
        self.psm_var = tk.StringVar(value="3")
        psm_combo = ttk.Combobox(psm_frame, textvariable=self.psm_var, width=15, state="readonly")
        psm_combo['values'] = ["3 - Auto", "6 - Single Block", "11 - Sparse Text", "12 - Sparse Text + OSD"]
        psm_combo.pack(side="left", padx=5, expand=True)
        
        # Process button
        self.process_btn = ttk.Button(
            options_frame,
            text="▶ Extract Text",
            command=self._process_files,
            width=20
        )
        self.process_btn.pack(pady=10)
        
        # Progress
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            options_frame,
            variable=self.progress_var,
            maximum=100,
            mode="determinate"
        )
        self.progress_bar.pack(fill="x", pady=5)
        
        self.progress_label = ttk.Label(options_frame, text="Ready", font=("Segoe UI", 9))
        self.progress_label.pack(pady=5)
        
        # Results
        results_frame = ttk.LabelFrame(right_panel, text="Extracted Text", padding=10)
        results_frame.pack(fill="both", expand=True, pady=(5, 0), padx=5)
        
        # Text display
        self.result_text = scrolledtext.ScrolledText(
            results_frame,
            wrap=tk.WORD,
            width=50,
            height=20,
            font=("Consolas", 10)
        )
        self.result_text.pack(fill="both", expand=True)
        
        # Result buttons
        result_btn_frame = ttk.Frame(results_frame)
        result_btn_frame.pack(fill="x", pady=(10, 0))
        
        ttk.Button(result_btn_frame, text="📋 Copy", command=self._copy_text, width=12).pack(side="left", padx=2, expand=True)
        ttk.Button(result_btn_frame, text="💾 Save", command=self._save_text, width=12).pack(side="left", padx=2, expand=True)
        ttk.Button(result_btn_frame, text="🗑️ Clear", command=self._clear_text, width=12).pack(side="left", padx=2, expand=True)
        
        # Status bar
        self.status_label = ttk.Label(self, text="Ready", relief="sunken")
        self.status_label.pack(fill="x", padx=10, pady=5)
    
    def _capture_screenshot(self):
        """Capture screenshot for OCR"""
        if not self.tesseract_available:
            messagebox.showerror("Tesseract Required", "Tesseract OCR is not installed")
            return
        
        # Hide window temporarily
        self.app.root.withdraw()
        self.app.root.after(500, self._do_screenshot)
    
    def _do_screenshot(self):
        """Perform screenshot capture"""
        try:
            # Capture screen
            screenshot = ImageGrab.grab()
            
            # Save to temp file
            temp_dir = Path("data") / self.username / "temp"
            temp_dir.mkdir(parents=True, exist_ok=True)
            
            import time
            temp_file = temp_dir / f"screenshot_{int(time.time())}.png"
            screenshot.save(temp_file)
            
            # Add to list
            self.files_to_process.append(str(temp_file))
            self.files_listbox.insert(tk.END, f"📷 {temp_file.name}")
            
            self._update_status()
            messagebox.showinfo("Screenshot", "Screenshot captured successfully!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to capture screenshot:\n{str(e)}")
        finally:
            self.app.root.deiconify()
    
    def _add_images(self):
        """Add image files"""
        files = filedialog.askopenfilenames(
            title="Select Images",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.bmp *.tiff *.gif"),
                ("All files", "*.*")
            ]
        )
        
        for file_path in files:
            if file_path not in self.files_to_process:
                self.files_to_process.append(file_path)
                self.files_listbox.insert(tk.END, os.path.basename(file_path))
        
        self._update_status()
    
    def _add_pdfs(self):
        """Add PDF files"""
        files = filedialog.askopenfilenames(
            title="Select PDFs",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        
        for file_path in files:
            if file_path not in self.files_to_process:
                self.files_to_process.append(file_path)
                self.files_listbox.insert(tk.END, os.path.basename(file_path))
        
        self._update_status()
    
    def _add_folder(self):
        """Add all supported files from folder"""
        folder = filedialog.askdirectory(title="Select Folder")
        if folder:
            supported_exts = {'.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.gif', '.pdf'}
            
            for root, dirs, files in os.walk(folder):
                for file in files:
                    ext = os.path.splitext(file)[1].lower()
                    if ext in supported_exts:
                        file_path = os.path.join(root, file)
                        if file_path not in self.files_to_process:
                            self.files_to_process.append(file_path)
                            self.files_listbox.insert(tk.END, os.path.basename(file_path))
            
            self._update_status()
    
    def _clear_files(self):
        """Clear file list"""
        self.files_to_process.clear()
        self.files_listbox.delete(0, tk.END)
        self.extracted_texts.clear()
        self._update_status()
    
    def _remove_selected(self):
        """Remove selected files"""
        selection = self.files_listbox.curselection()
        if not selection:
            return
        
        # Remove in reverse order to maintain indices
        for index in reversed(selection):
            file_path = self.files_to_process[index]
            del self.files_to_process[index]
            self.files_listbox.delete(index)
            if file_path in self.extracted_texts:
                del self.extracted_texts[file_path]
        
        self._update_status()
    
    def _on_file_select(self, event):
        """Handle file selection"""
        selection = self.files_listbox.curselection()
        if not selection:
            return
        
        index = selection[0]
        file_path = self.files_to_process[index]
        
        # Show extracted text if available
        if file_path in self.extracted_texts:
            self.result_text.delete("1.0", tk.END)
            self.result_text.insert("1.0", self.extracted_texts[file_path])
    
    def _update_status(self):
        """Update status label"""
        count = len(self.files_to_process)
        self.status_label.config(text=f"{count} file(s) ready for OCR")
    
    def _process_files(self):
        """Process files with OCR"""
        if not self.tesseract_available:
            messagebox.showerror("Tesseract Required", "Tesseract OCR is not installed")
            return
        
        if self.processing:
            messagebox.showwarning("Processing", "Already processing files")
            return
        
        if not self.files_to_process:
            messagebox.showwarning("No Files", "Please add files to process")
            return
        
        # Start processing in background thread
        self.processing = True
        self.process_btn.config(state="disabled")
        
        thread = threading.Thread(target=self._process_files_thread, daemon=True)
        thread.start()
    
    def _process_files_thread(self):
        """Process files in background thread"""
        import pytesseract
        
        language = self.language_var.get()
        psm_mode = self.psm_var.get().split(" ")[0]
        
        total = len(self.files_to_process)
        success_count = 0
        error_count = 0
        
        all_text = []
        
        for i, file_path in enumerate(self.files_to_process):
            try:
                # Update progress
                progress = (i / total) * 100
                self.progress_var.set(progress)
                self.progress_label.config(text=f"Processing {i+1}/{total}: {os.path.basename(file_path)}")
                
                # Extract text based on file type
                if file_path.lower().endswith('.pdf'):
                    text = self._extract_from_pdf(file_path, language, psm_mode)
                else:
                    text = self._extract_from_image(file_path, language, psm_mode)
                
                # Store result
                self.extracted_texts[file_path] = text
                all_text.append(f"=== {os.path.basename(file_path)} ===\n{text}\n\n")
                
                success_count += 1
                
            except Exception as e:
                error_count += 1
                error_msg = f"Error: {str(e)}"
                self.extracted_texts[file_path] = error_msg
                all_text.append(f"=== {os.path.basename(file_path)} ===\n{error_msg}\n\n")
                print(f"Error processing {file_path}: {e}")
        
        # Complete
        self.progress_var.set(100)
        self.progress_label.config(text=f"Complete: {success_count} success, {error_count} errors")
        self.processing = False
        self.process_btn.config(state="normal")
        
        # Display all results
        combined_text = "".join(all_text)
        self.after(0, lambda: self.result_text.delete("1.0", tk.END))
        self.after(0, lambda: self.result_text.insert("1.0", combined_text))
        
        # Show result
        self.after(0, lambda: messagebox.showinfo(
            "Complete",
            f"OCR processing complete!\n\nSuccess: {success_count}\nErrors: {error_count}"
        ))
    
    def _extract_from_image(self, file_path: str, language: str, psm_mode: str) -> str:
        """Extract text from image file"""
        import pytesseract
        
        image = Image.open(file_path)
        
        # Configure Tesseract
        config = f'--psm {psm_mode}'
        
        # Extract text
        text = pytesseract.image_to_string(image, lang=language, config=config)
        
        return text.strip()
    
    def _extract_from_pdf(self, file_path: str, language: str, psm_mode: str) -> str:
        """Extract text from PDF file"""
        try:
            import pdf2image
            import pytesseract
            
            # Convert PDF to images
            images = pdf2image.convert_from_path(file_path)
            
            # Extract text from each page
            texts = []
            for i, image in enumerate(images):
                config = f'--psm {psm_mode}'
                text = pytesseract.image_to_string(image, lang=language, config=config)
                texts.append(f"--- Page {i+1} ---\n{text}")
            
            return "\n\n".join(texts).strip()
            
        except ImportError:
            return "Error: pdf2image library not installed. Install with: pip install pdf2image"
        except Exception as e:
            return f"Error extracting from PDF: {str(e)}"
    
    def _copy_text(self):
        """Copy extracted text to clipboard"""
        text = self.result_text.get("1.0", "end-1c")
        if text.strip():
            self.clipboard_clear()
            self.clipboard_append(text)
            messagebox.showinfo("Copied", "Text copied to clipboard")
        else:
            messagebox.showwarning("No Text", "No text to copy")
    
    def _save_text(self):
        """Save extracted text to file"""
        text = self.result_text.get("1.0", "end-1c")
        if not text.strip():
            messagebox.showwarning("No Text", "No text to save")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Save Extracted Text",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(text)
                messagebox.showinfo("Saved", "Text saved successfully")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save text:\n{str(e)}")
    
    def _clear_text(self):
        """Clear result text"""
        self.result_text.delete("1.0", tk.END)


# Made with Bob