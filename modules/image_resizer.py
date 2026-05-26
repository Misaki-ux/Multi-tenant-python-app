"""
Image Resizer Module
Resize images by pixels or percentage scaling
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image
import os
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from main import ToolkitApp

class ImageResizer(ttk.Frame):
    def __init__(self, parent, app: 'ToolkitApp'):
        super().__init__(parent)
        self.app = app
        self.selected_file = None
        self._create_widgets()

    def _create_widgets(self):
        header = ttk.Frame(self)
        header.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(header, text="← Back", command=self.app.show_dashboard, width=10).pack(side="left")
        ttk.Label(header, text="📐 Image Resizer", font=("Segoe UI", 16, "bold")).pack(side="left", padx=20)
        
        content = ttk.Frame(self, padding=20)
        content.pack(fill="both", expand=True)
        
        # File Selection
        file_frame = ttk.Frame(content)
        file_frame.pack(fill="x", pady=(0, 20))
        ttk.Button(file_frame, text="📁 Select Image", command=self._select_file).pack(side="left")
        self.file_label = ttk.Label(file_frame, text="No file selected", foreground="gray")
        self.file_label.pack(side="left", padx=10)
        
        # Resize Options
        opts_frame = ttk.LabelFrame(content, text="Resize Settings", padding=15)
        opts_frame.pack(fill="x", pady=(0, 20))
        
        self.mode_var = tk.StringVar(value="pixels")
        ttk.Radiobutton(opts_frame, text="Pixels", variable=self.mode_var, value="pixels").grid(row=0, column=0, sticky="w")
        ttk.Radiobutton(opts_frame, text="Percentage", variable=self.mode_var, value="percent").grid(row=0, column=1, sticky="w", padx=20)
        
        # Pixel entries
        self.width_var = tk.StringVar(value="800")
        self.height_var = tk.StringVar(value="600")
        ttk.Label(opts_frame, text="Width:").grid(row=1, column=0, pady=10)
        ttk.Entry(opts_frame, textvariable=self.width_var, width=10).grid(row=1, column=1, sticky="w")
        ttk.Label(opts_frame, text="Height:").grid(row=1, column=2)
        ttk.Entry(opts_frame, textvariable=self.height_var, width=10).grid(row=1, column=3, sticky="w")
        
        # Percent entry
        self.percent_var = tk.StringVar(value="50")
        ttk.Label(opts_frame, text="Scale (%):").grid(row=2, column=0)
        ttk.Entry(opts_frame, textvariable=self.percent_var, width=10).grid(row=2, column=1, sticky="w")
        
        self.maintain_aspect = tk.BooleanVar(value=True)
        ttk.Checkbutton(opts_frame, text="Maintain Aspect Ratio", variable=self.maintain_aspect).grid(row=3, column=0, columnspan=2, pady=10)
        
        ttk.Button(content, text="💾 Resize & Save", style="Accent.TButton", command=self._resize_image).pack()

    def _select_file(self):
        file = filedialog.askopenfilename(filetypes=[("Image files", "*.png *.jpg *.jpeg *.webp *.bmp")])
        if file:
            self.selected_file = file
            self.file_label.config(text=os.path.basename(file))
            with Image.open(file) as img:
                self.width_var.set(str(img.width))
                self.height_var.set(str(img.height))

    def _resize_image(self):
        if not self.selected_file:
            messagebox.showwarning("No File", "Please select an image first.")
            return
            
        try:
            with Image.open(self.selected_file) as img:
                if self.mode_var.get() == "pixels":
                    nw = int(self.width_var.get())
                    nh = int(self.height_var.get())
                else:
                    factor = float(self.percent_var.get()) / 100.0
                    nw = int(img.width * factor)
                    nh = int(img.height * factor)
                
                if self.maintain_aspect and self.mode_var.get() == "pixels":
                    img.thumbnail((nw, nh), Image.Resampling.LANCZOS)
                    resized_img = img
                else:
                    resized_img = img.resize((nw, nh), Image.Resampling.LANCZOS)
                
                save_path = filedialog.asksaveasfilename(
                    defaultextension=".png",
                    filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg"), ("WEBP", "*.webp")]
                )
                
                if save_path:
                    resized_img.save(save_path)
                    messagebox.showinfo("Success", f"Image saved to {save_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to resize image: {e}")