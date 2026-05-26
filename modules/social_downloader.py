"""
Social Media Downloader Module
Supports YouTube, TikTok, Instagram Reels, LinkedIn, and more using yt-dlp
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import yt_dlp
import os
import json
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from main import ToolkitApp

from core.borderless_popup import BorderlessPopup


class TutorialManager:
    """Manages tutorial display and tracking"""
    
    def __init__(self, module_name: str):
        self.module_name = module_name
        self.tutorial_file = Path.home() / f".sleekai_tutorial_{module_name}.json"
        self.max_shows = 10
        self._load_data()
    
    def _load_data(self):
        """Load tutorial data from file"""
        if self.tutorial_file.exists():
            with open(self.tutorial_file, 'r') as f:
                self.data = json.load(f)
        else:
            self.data = {"show_count": 0, "dismissed": False}
    
    def _save_data(self):
        """Save tutorial data to file"""
        with open(self.tutorial_file, 'w') as f:
            json.dump(self.data, f)
    
    def should_show(self) -> bool:
        """Check if tutorial should be shown"""
        if self.data.get("dismissed", False):
            return False
        return self.data.get("show_count", 0) < self.max_shows
    
    def increment_show(self):
        """Increment the show count"""
        self.data["show_count"] = self.data.get("show_count", 0) + 1
        self._save_data()
    
    def dismiss(self):
        """Dismiss the tutorial permanently"""
        self.data["dismissed"] = True
        self._save_data()
    
    def reset(self):
        """Reset tutorial to show again"""
        self.data = {"show_count": 0, "dismissed": False}
        self._save_data()


class SocialDownloader(ttk.Frame):
    """Universal social media content downloader"""
    
    def __init__(self, parent, app: 'ToolkitApp'):
        super().__init__(parent)
        self.app = app
        self.download_path = str(Path.home() / "Downloads")
        self.is_downloading = False
        
        # Initialize tutorial manager
        self.tutorial_manager = TutorialManager("social_downloader")
        
        self._create_widgets()
        
        # Show tutorial if needed
        if self.tutorial_manager.should_show():
            self._show_tutorial()

    def _create_widgets(self):
        # Header
        header = ttk.Frame(self)
        header.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(header, text="← Back", command=self.app.show_dashboard, width=10).pack(side="left")
        ttk.Label(header, text="🎬 Social Downloader", font=("Segoe UI", 16, "bold")).pack(side="left", padx=20)
        
        # Main Content
        content = ttk.Frame(self, padding=20)
        content.pack(fill="both", expand=True)
        
        # URL Input
        ttk.Label(content, text="Video/Post URL:", font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 5))
        self.url_var = tk.StringVar()
        ttk.Entry(content, textvariable=self.url_var, font=("Segoe UI", 11)).pack(fill="x", pady=(0, 20))
        
        # Options Frame
        opts_frame = ttk.LabelFrame(content, text="Download Options", padding=15)
        opts_frame.pack(fill="x", pady=(0, 20))
        
        # Content Type Selection
        ttk.Label(opts_frame, text="Content Type:").grid(row=0, column=0, sticky="w", padx=5)
        self.content_type_var = tk.StringVar(value="video")
        content_types = [("Video", "video"), ("Image", "image"), ("LinkedIn Post", "linkedin")]
        for i, (label, val) in enumerate(content_types):
            ttk.Radiobutton(opts_frame, text=label, variable=self.content_type_var, value=val, command=self._on_content_type_change).grid(row=0, column=i+1, padx=10)
        
        # Format Selection
        ttk.Label(opts_frame, text="Format:").grid(row=1, column=0, sticky="w", padx=5, pady=10)
        self.format_var = tk.StringVar(value="best")
        self.format_combo = ttk.Combobox(opts_frame, textvariable=self.format_var, values=["best", "bestaudio/best", "mp4", "webm", "jpg", "png", "json", "txt"], state="readonly", width=20)
        self.format_combo.grid(row=1, column=1, columnspan=2, sticky="w", padx=10, pady=10)
        self.format_combo.set("best")
        
        # Save Path
        ttk.Label(opts_frame, text="Save to:").grid(row=2, column=0, sticky="w", padx=5, pady=10)
        self.path_label = ttk.Label(opts_frame, text=self.download_path, foreground="gray")
        self.path_label.grid(row=2, column=1, columnspan=2, sticky="w", padx=10, pady=10)
        ttk.Button(opts_frame, text="Browse", command=self._browse_path).grid(row=2, column=3, padx=5, pady=10)
        
        # Download Button
        self.download_btn = ttk.Button(content, text="🚀 Start Download", style="Accent.TButton", command=self._start_download)
        self.download_btn.pack(pady=10)
        
        # Progress
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(content, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill="x", pady=5)
        
        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(content, textvariable=self.status_var, font=("Segoe UI", 9)).pack()

    def _browse_path(self):
        path = filedialog.askdirectory(initialdir=self.download_path)
        if path:
            self.download_path = path
            self.path_label.config(text=path)
    
    def _on_content_type_change(self):
        """Handle content type selection change"""
        content_type = self.content_type_var.get()
        if content_type == "video":
            self.format_combo['values'] = ["best", "bestaudio/best", "mp4", "webm"]
            self.format_combo.set("best")
        elif content_type == "image":
            self.format_combo['values'] = ["jpg", "png", "webp", "best"]
            self.format_combo.set("best")
        elif content_type == "linkedin":
            self.format_combo['values'] = ["json", "txt", "jpg", "png"]
            self.format_combo.set("json")

    def _progress_hook(self, d):
        if d['status'] == 'downloading':
            p = d.get('_percent_str', '0%').replace('%', '')
            try:
                self.progress_var.set(float(p))
                self.status_var.set(f"Downloading... {d.get('_percent_str', '0%')} at {d.get('_speed_str', 'N/A')}")
            except ValueError:
                pass
        elif d['status'] == 'finished':
            self.status_var.set("Processing... please wait.")

    def _start_download(self):
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("Input Required", "Please paste a URL first!")
            return
            
        if self.is_downloading:
            return
            
        self.is_downloading = True
        self.download_btn.config(state="disabled")
        self.progress_var.set(0)
        
        threading.Thread(target=self._download_thread, args=(url,), daemon=True).start()

    def _download_thread(self, url):
        content_type = self.content_type_var.get()
        format_val = self.format_var.get()
        
        ydl_opts = {
            'outtmpl': os.path.join(self.download_path, '%(title)s.%(ext)s'),
            'progress_hooks': [self._progress_hook],
        }
        
        # Configure options based on content type and format
        if content_type == "video":
            ydl_opts['format'] = format_val
            if format_val == "bestaudio/best":
                ydl_opts['postprocessors'] = [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }]
        elif content_type == "image":
            ydl_opts['format'] = format_val if format_val != "best" else "best"
            ydl_opts['writethumbnail'] = True
            ydl_opts['writeinfojson'] = False
        elif content_type == "linkedin":
            if format_val == "json":
                ydl_opts['writeinfojson'] = True
                ydl_opts['skip_download'] = True
            elif format_val == "txt":
                ydl_opts['writedescription'] = True
                ydl_opts['skip_download'] = True
            else:
                ydl_opts['format'] = format_val
                ydl_opts['writethumbnail'] = True

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            self.status_var.set("✅ Download Complete!")
            self.after(0, lambda: messagebox.showinfo("Success", "File downloaded successfully!"))
        except Exception as e:
            self.status_var.set(f"❌ Error: {str(e)}")
            self.after(0, lambda: messagebox.showerror("Error", f"Download failed: {str(e)}"))
        finally:
            self.is_downloading = False
            self.download_btn.config(state="normal")
    
    def _show_tutorial(self):
        """Show tutorial popup"""
        self.tutorial_manager.increment_show()
        
        tutorial_window = BorderlessPopup(self.app.root, title="📚 Tutorial - Social Downloader", width=500, height=400, resizable=False)
        
        # Apply theme
        is_dark = self.app.settings.get("theme") == "dark"
        bg_color = "#212121" if is_dark else "#f0f0f0"
        fg_color = "white" if is_dark else "black"
        
        tutorial_window.configure(bg=bg_color)
        
        # Content
        content = tk.Frame(tutorial_window, bg=bg_color, padx=20, pady=10)
        content.pack(fill="both", expand=True)
        
        tutorial_text = """
1. Paste a video/post URL from YouTube, TikTok, Instagram, or LinkedIn
2. Select content type (Video, Image, or LinkedIn Post)
3. Choose your preferred format
4. Choose download location (default: Downloads folder)
5. Click "Download" to start the download
6. Wait for the download to complete

Supported platforms:
• YouTube (videos, playlists)
• TikTok (videos, images)
• Instagram Reels
• LinkedIn posts (text, images, videos)
• And more!
        """
        
        tk.Label(content, text=tutorial_text, font=("Segoe UI", 10), 
                bg=bg_color, fg=fg_color, justify="left").pack(anchor="w")
        
        # Footer with show count
        shows_left = self.tutorial_manager.max_shows - self.tutorial_manager.data["show_count"]
        footer = tk.Frame(tutorial_window, bg=bg_color)
        footer.pack(fill="x", padx=10, pady=10)
        
        tk.Label(footer, text=f"This tutorial will show {shows_left} more time(s)", 
                font=("Segoe UI", 8), bg=bg_color, fg="gray").pack(side="left")
        
        dismiss_btn = ttk.Button(footer, text="Don't show again", 
                                 command=lambda: self._dismiss_tutorial(tutorial_window))
        dismiss_btn.pack(side="right")
    
    def _dismiss_tutorial(self, window):
        """Dismiss tutorial permanently"""
        self.tutorial_manager.dismiss()
        window.destroy()