"""
HOMEFLIX Module
Netflix-style interface for playing local VIDEO files
Supports network discovery and casting.
Premium UI/UX rewrite — cinematic dark theme, smooth animations, polished layout.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path
import json
import os
from typing import List, Dict, Optional
import subprocess
import threading
import urllib.parse
import webbrowser
from PIL import Image, ImageTk, ImageFilter, ImageDraw
import time
import socket
import http.server
import socketserver
import mimetypes
import requests
import re
import unicodedata
import math

try:
    import pychromecast
    CASTING_AVAILABLE = True
except ImportError:
    CASTING_AVAILABLE = False

mimetypes.init()
mimetypes.add_type('video/x-matroska', '.mkv')
mimetypes.add_type('video/mp4', '.mp4')
mimetypes.add_type('video/x-msvideo', '.avi')
mimetypes.add_type('video/quicktime', '.mov')

# ── Palette ────────────────────────────────────────────────────────────────────
BG          = "#0a0a0a"
BG2         = "#141414"
BG3         = "#1c1c1c"
CARD        = "#1a1a1a"
CARD_HOVER  = "#242424"
RED         = "#E50914"
RED_DARK    = "#b20710"
WHITE       = "#ffffff"
GRAY1       = "#e0e0e0"
GRAY2       = "#aaaaaa"
GRAY3       = "#666666"
GRAY4       = "#2e2e2e"

FONT_TITLE  = ("Segoe UI", 32, "bold")
FONT_HERO   = ("Segoe UI", 13)
FONT_CARD   = ("Segoe UI", 10, "bold")
FONT_SMALL  = ("Segoe UI", 8)
FONT_NAV    = ("Segoe UI", 11)
FONT_LOGO   = ("Segoe UI Black", 22, "bold")
FONT_BTN    = ("Segoe UI", 11, "bold")

CARD_W, CARD_H = 200, 300
THUMB_H        = 220
HERO_H         = 420
HEADER_H       = 64


# ── Helpers ────────────────────────────────────────────────────────────────────

def get_local_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()


def format_size(size_bytes: int) -> str:
    if size_bytes == 0:
        return "0 B"
    units = ("B", "KB", "MB", "GB", "TB")
    i = int(math.floor(math.log(size_bytes, 1024)))
    return f"{round(size_bytes / math.pow(1024, i), 1)} {units[i]}"


def clean_title(raw: str) -> str:
    """Convert ugly scene/torrent names into readable movie titles."""

    name = Path(raw).stem

    # Normalize unicode
    name = unicodedata.normalize('NFKD', name)
    name = name.encode('ascii', 'ignore').decode('ascii')

    # Remove bracketed junk FIRST
    name = re.sub(r'\[.*?\]', ' ', name)
    name = re.sub(r'\(.*?\)', ' ', name)

    # Replace separators
    name = re.sub(r'[._-]+', ' ', name)

    # Remove URLs / trackers
    name = re.sub(r'www\s+\S+', ' ', name, flags=re.IGNORECASE)
    name = re.sub(r'\b(?:yts|ytsmx|torrent911|cpasbien|tgx)\b', ' ', name, flags=re.IGNORECASE)

    # Remove release tags
    patterns = [
        r'\b\d{3,4}p\b',
        r'\b2160p\b',
        r'\b4k\b',

        r'\bbluray\b',
        r'\bbrrip\b',
        r'\bwebrip\b',
        r'\bweb\b',
        r'\bwebdl\b',
        r'\bhdtv\b',
        r'\bdvdrip\b',
        r'\bremux\b',

        r'\bx264\b',
        r'\bx265\b',
        r'\bh264\b',
        r'\bh265\b',
        r'\bhevc\b',
        r'\bxvid\b',

        r'\b10bit\b',
        r'\b8bit\b',

        r'\baac[\d.]*\b',
        r'\bdts\b',
        r'\btruefrench\b',
        r'\bfrench\b',
        r'\bvostfr\b',
        r'\bmulti\b',

        r'\brepack\b',
        r'\bproper\b',
        r'\bextended\b',
        r'\buncut\b',

        # Release groups
        r'\b[a-z0-9]*group\b',
        r'\bgigahoundofultimateaction\b',
        r'\bddlpz\b',
        r'\bslay3r\b',
    ]

    for pattern in patterns:
        name = re.sub(pattern, ' ', name, flags=re.IGNORECASE)

    # Remove years ONLY if isolated
    name = re.sub(r'\b(19|20)\d{2}\b', ' ', name)

    # Cleanup spaces
    name = re.sub(r'\s+', ' ', name).strip()

    return name.title()
class VideoStreamHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, directory=None, **kwargs):
        self.directory = directory or os.getcwd()
        super().__init__(*args, directory=self.directory, **kwargs)

    def end_headers(self):
        self.send_header('Accept-Ranges', 'bytes')
        super().end_headers()

    def guess_type(self, path):
        if path.lower().endswith(".mkv"):
            return "video/x-matroska"
        if path.lower().endswith(".mp4"):
            return "video/mp4"
        return super().guess_type(path)

    def log_message(self, *args):
        pass  # silence server logs


# ── Animated Button ────────────────────────────────────────────────────────────

class AnimButton(tk.Canvas):
    """Smooth hover-animated flat button."""

    def __init__(self, parent, text, command=None,
                 bg=GRAY4, fg=WHITE, hover_bg=None,
                 font=FONT_BTN, width=140, height=40,
                 radius=6, icon="", **kw):
        super().__init__(parent, width=width, height=height,
                         bg=parent["bg"] if isinstance(parent, tk.Frame) else BG2,
                         highlightthickness=0, cursor="hand2", **kw)
        self._bg       = bg
        self._fg       = fg
        self._hover_bg = hover_bg or self._lighten(bg)
        self._font     = font
        self._text     = f"{icon}  {text}" if icon else text
        self._cmd      = command
        self._r        = radius
        self._bw       = width
        self._bh       = height
        self._current  = bg

        self._draw(bg)
        self.bind("<Enter>",    self._on_enter)
        self.bind("<Leave>",    self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _lighten(self, hex_color: str) -> str:
        r, g, b = int(hex_color[1:3],16), int(hex_color[3:5],16), int(hex_color[5:7],16)
        r, g, b = min(r+40,255), min(g+40,255), min(b+40,255)
        return f"#{r:02x}{g:02x}{b:02x}"

    def _draw(self, bg):
        self.delete("all")
        r, w, h = self._r, self._bw, self._bh
        self.create_arc( 0,   0,   r*2, r*2, start= 90, extent=90,  fill=bg, outline=bg)
        self.create_arc( w-r*2,0,  w,   r*2, start=  0, extent=90,  fill=bg, outline=bg)
        self.create_arc( 0,   h-r*2, r*2, h,  start=180, extent=90,  fill=bg, outline=bg)
        self.create_arc( w-r*2,h-r*2, w,  h,  start=270, extent=90,  fill=bg, outline=bg)
        self.create_rectangle(r, 0,   w-r, h,   fill=bg, outline=bg)
        self.create_rectangle(0, r,   w,   h-r, fill=bg, outline=bg)
        self.create_text(w//2, h//2, text=self._text, fill=self._fg,
                         font=self._font, anchor="center")

    def _animate(self, target, steps=6, step=0):
        if step >= steps:
            return
        # Simple lerp between current and target color
        def lerp_channel(a, b, t): return int(a + (b - a) * t)
        t = (step + 1) / steps
        cr = int(self._current[1:3], 16)
        cg = int(self._current[3:5], 16)
        cb = int(self._current[5:7], 16)
        tr = int(target[1:3], 16)
        tg = int(target[3:5], 16)
        tb = int(target[5:7], 16)
        mid = f"#{lerp_channel(cr,tr,t):02x}{lerp_channel(cg,tg,t):02x}{lerp_channel(cb,tb,t):02x}"
        self._draw(mid)
        self.after(16, lambda: self._animate(target, steps, step + 1))
        if step == steps - 1:
            self._current = target

    def _on_enter(self, _=None):
        self._animate(self._hover_bg)

    def _on_leave(self, _=None):
        self._animate(self._bg)

    def _on_click(self, _=None):
        if self._cmd:
            self._cmd()


# ── Rating stars ───────────────────────────────────────────────────────────────

class StarRating(tk.Frame):
    def __init__(self, parent, rating: float, **kw):
        kw.setdefault("bg", BG)
        super().__init__(parent, **kw)
        filled = int(round(rating / 2))  # IMDb /10 → /5 stars
        for i in range(5):
            color = "#f5c518" if i < filled else GRAY4
            tk.Label(self, text="★", font=("Segoe UI", 11),
                     bg=self["bg"], fg=color).pack(side="left")
        tk.Label(self, text=f"  {rating}/10", font=FONT_SMALL,
                 bg=self["bg"], fg=GRAY2).pack(side="left")


# ── Main Module ────────────────────────────────────────────────────────────────

class Homeflix(ttk.Frame):
    """Netflix-style local video library with casting support."""

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.configure(style="HF.TFrame")
        ttk.Style().configure("HF.TFrame", background=BG)

        Path("data/thumbnails").mkdir(parents=True, exist_ok=True)

        self.video_library_file = Path("data/homeflix_library.json")
        self.video_library: List[Dict] = self._load_library()
        self.current_video: Optional[Dict] = None

        self.cache_file = Path("data/homeflix_cache.json")
        self.cache = self._load_cache()

        self.httpd        = None
        self.server_thread= None

        # Sync with main app network settings for hosting
        host_pref = self.app.settings.get("network_interface", "0.0.0.0")
        self.local_ip     = get_local_ip() if host_pref in ("0.0.0.0", "127.0.0.1") else host_pref
        self.server_port  = self.app.settings.get("network_port", 5000)
        self.manual_cast_ip = self.app.settings.get("homeflix_manual_ip", "")

        # Jellyfin Integration
        self.jellyfin_url = "https://homeflix:8096"
        self.jellyfin_api_key = "4c6fae7e14d64e148b6a062592e3b5ef"

        self.chromecasts        = []
        self.thumbnails_cache   = {}
        self.photo_cache        = {}   # keep PhotoImage refs alive
        self._chromecasts_lock  = threading.Lock()
        self._hero_photo        = None
        self._hero_blur_photo   = None

        self._build_ui()
        self._load_cached_thumbnails()

        if self.video_library:
            self.after(100, lambda: self._select_video(self.video_library[0]))

        if CASTING_AVAILABLE:
            threading.Thread(target=self._discover_devices, daemon=True).start()

    # ── Lifecycle ──────────────────────────────────────────────────────────────

    def destroy(self):
        if self.httpd:
            self.httpd.shutdown()
            self.httpd.server_close()
        super().destroy()

    # ── UI Build ───────────────────────────────────────────────────────────────

    def _build_ui(self):
        self._build_header()
        self._build_hero()
        self._build_library()
        self._build_statusbar()

    # ── Header ─────────────────────────────────────────────────────────────────

    def _build_header(self):
        bar = tk.Frame(self, bg=BG, height=HEADER_H)
        bar.pack(fill="x", side="top")
        bar.pack_propagate(False)

        # Thin red accent line at bottom of header
        tk.Frame(bar, bg=RED, height=2).place(relx=0, rely=1.0, relwidth=1.0, anchor="sw")

        # Logo
        tk.Label(bar, text="HOMEFLIX", font=FONT_LOGO,
                 bg=BG, fg=RED).pack(side="left", padx=24, pady=0)

        # Nav links
        nav_frame = tk.Frame(bar, bg=BG)
        nav_frame.pack(side="left", padx=16)
        for label in ("Home", "Movies", "Series", "Recent"):
            lbl = tk.Label(nav_frame, text=label, font=FONT_NAV,
                           bg=BG, fg=GRAY2, cursor="hand2", padx=12)
            lbl.pack(side="left")
            lbl.bind("<Enter>", lambda e, l=lbl: l.config(fg=WHITE))
            lbl.bind("<Leave>", lambda e, l=lbl: l.config(fg=GRAY2))

        # Right controls
        right = tk.Frame(bar, bg=BG)
        right.pack(side="right", padx=20)

        AnimButton(right, "Network", command=self._show_network_config,
                   bg=GRAY4, hover_bg="#3a3a3a", width=110, height=34).pack(side="left", padx=4)
        AnimButton(right, "← Back", command=self.app.show_dashboard,
                   bg=GRAY4, hover_bg="#3a3a3a", width=90, height=34).pack(side="left", padx=4)

        # Search
        search_wrap = tk.Frame(bar, bg=GRAY4, highlightthickness=1,
                               highlightbackground=GRAY3)
        search_wrap.pack(side="right", padx=16)
        tk.Label(search_wrap, text="🔍", bg=GRAY4, fg=GRAY2,
                 font=("Segoe UI", 11)).pack(side="left", padx=6)
        self.search_var = tk.StringVar()
        e = tk.Entry(search_wrap, textvariable=self.search_var,
                     bg=GRAY4, fg=WHITE, insertbackground=WHITE,
                     relief="flat", font=FONT_NAV, width=22)
        e.pack(side="left", pady=8, padx=(0, 8))
        e.bind("<KeyRelease>", self._on_search)

        # Jellyfin Sync button
        AnimButton(bar, "Sync Jellyfin", command=self._sync_jellyfin,
                   bg="#0062a3", hover_bg="#0078d4", fg=WHITE,
                   width=130, height=34).pack(side="right", padx=4)

        # Scan button
        AnimButton(bar, "＋ Scan Folder", command=self._scan_folder,
                   bg=RED, hover_bg=RED_DARK, fg=WHITE,
                   width=148, height=34).pack(side="right", padx=4)

    # ── Hero Banner ────────────────────────────────────────────────────────────

    def _build_hero(self):
        self.hero_canvas = tk.Canvas(self, bg=BG, height=HERO_H,
                                     highlightthickness=0)
        self.hero_canvas.pack(fill="x", side="top")
        self.hero_canvas.bind("<Configure>", self._redraw_hero)

        # Overlay gradient frame (sits on top of canvas via place)
        self._hero_overlay = tk.Frame(self.hero_canvas, bg=BG)

        # Text content
        self._hero_tag = tk.Label(self._hero_overlay, text="",
                                  font=("Segoe UI", 9, "bold"), bg=BG,
                                  fg=RED, anchor="w")
        self._hero_tag.pack(anchor="w", pady=(0, 6))

        self.hero_title = tk.Label(self._hero_overlay, text="",
                                   font=("Segoe UI", 22, "bold"), bg=BG,
                                   fg=WHITE, anchor="w", wraplength=620,
                                   justify="left")
        self.hero_title.pack(anchor="w")

        self._hero_meta = tk.Label(self._hero_overlay, text="",
                                   font=("Segoe UI", 10), bg=BG,
                                   fg=GRAY2, anchor="w")
        self._hero_meta.pack(anchor="w", pady=(4, 0))

        self.hero_desc = tk.Label(self._hero_overlay, text="",
                                  font=FONT_HERO, bg=BG, fg=GRAY1,
                                  anchor="w", justify="left", wraplength=600)
        self.hero_desc.pack(anchor="w", pady=(10, 0))

        self._star_frame = tk.Frame(self._hero_overlay, bg=BG)
        self._star_frame.pack(anchor="w", pady=(8, 0))

        self._hero_btns = tk.Frame(self._hero_overlay, bg=BG)
        self._hero_btns.pack(anchor="w", pady=(20, 0))

        self._btn_play    = AnimButton(self._hero_btns, "▶  Play",
                                       command=self._play_current,
                                       bg=WHITE, fg="#0a0a0a",
                                       hover_bg="#cccccc", width=130, height=46)
        self._btn_trailer = AnimButton(self._hero_btns, "Trailer",
                                       command=self._open_trailer,
                                       bg=GRAY4, hover_bg="#3a3a3a", icon="🎬",
                                       width=120, height=46)
        self._btn_cast    = AnimButton(self._hero_btns, "Cast",
                                       command=self._cast_current,
                                       bg=RED, hover_bg=RED_DARK, icon="📺",
                                       width=110, height=46)
        self._btn_link    = AnimButton(self._hero_btns, "Link",
                                       command=self._show_stream_link,
                                       bg=GRAY4, hover_bg="#3a3a3a", icon="🔗",
                                       width=120, height=46)

    def _redraw_hero(self, event=None):
        """Re-draw blurred poster background when canvas resizes."""
        w = self.hero_canvas.winfo_width()
        h = HERO_H
        self.hero_canvas.delete("all")

        # Background fill
        self.hero_canvas.create_rectangle(0, 0, w, h, fill=BG, outline="")

        # Blurred poster on right side
        if self._hero_blur_photo:
            self.hero_canvas.create_image(w, 0, image=self._hero_blur_photo,
                                          anchor="ne")

        # Left→right gradient overlay (simulate with rectangles)
        steps = 40
        for i in range(steps):
            alpha_ratio = i / steps
            # Blend BG → transparent
            r = int(0x0a + (0x0a - 0x0a) * alpha_ratio)
            x0 = int(w * i / steps)
            x1 = int(w * (i + 1) / steps)
            # Darker on left, fading right
            darkness = int(220 * (1 - alpha_ratio ** 1.5))
            col = f"#{darkness:02x}{darkness//10:02x}{darkness//10:02x}" if darkness > 0 else BG
            try:
                self.hero_canvas.create_rectangle(x0, 0, x1, h,
                                                  fill=col, outline="", stipple="gray50" if alpha_ratio > 0.6 else "")
            except Exception:
                pass

        # Bottom fade
        self.hero_canvas.create_rectangle(0, h - 80, w, h, fill=BG, outline="")

        # Position overlay text on left
        pad = 56
        self._hero_overlay.place(x=pad, y=60, width=680)

    def _update_hero_image(self, video: Dict):
        """Load poster, blur it, and refresh the hero canvas."""
        vid_id = video.get("id", "")
        thumb  = self.thumbnails_cache.get(vid_id)

        if thumb and Path(thumb).exists():
            try:
                img = Image.open(thumb).convert("RGB")
                # Resize to fill hero height maintaining aspect
                aspect = img.width / img.height
                new_h  = HERO_H
                new_w  = int(new_h * aspect)
                img    = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
                blurred = img.filter(ImageFilter.GaussianBlur(radius=18))
                # Darken
                darkener = Image.new("RGB", blurred.size, (0, 0, 0))
                blurred  = Image.blend(blurred, darkener, 0.45)
                self._hero_blur_photo = ImageTk.PhotoImage(blurred)
            except Exception:
                self._hero_blur_photo = None
        else:
            self._hero_blur_photo = None

        self.after(0, self._redraw_hero)

    # ── Library Grid ───────────────────────────────────────────────────────────

    def _build_library(self):
        # Section label
        lbl_frame = tk.Frame(self, bg=BG)
        lbl_frame.pack(fill="x", padx=30, pady=(18, 6))
        tk.Label(lbl_frame, text="MY LIBRARY", font=("Segoe UI", 10, "bold"),
                 bg=BG, fg=RED).pack(side="left")
        self._count_lbl = tk.Label(lbl_frame, text="", font=FONT_SMALL,
                                    bg=BG, fg=GRAY3)
        self._count_lbl.pack(side="left", padx=8)

        # Scrollable grid
        outer = tk.Frame(self, bg=BG)
        outer.pack(fill="both", expand=True, padx=20)

        self._canvas = tk.Canvas(outer, bg=BG, highlightthickness=0)
        sb = ttk.Scrollbar(outer, orient="vertical", command=self._canvas.yview)

        self._grid_frame = tk.Frame(self._canvas, bg=BG)
        self._grid_frame.bind("<Configure>",
            lambda e: self._canvas.configure(
                scrollregion=self._canvas.bbox("all")))

        self._cwin = self._canvas.create_window(
            (0, 0), window=self._grid_frame, anchor="nw")
        self._canvas.configure(yscrollcommand=sb.set)
        self._canvas.bind("<Configure>", self._on_canvas_resize)

        self._canvas.bind("<Enter>",
            lambda _: self._canvas.bind_all("<MouseWheel>", self._mw))
        self._canvas.bind("<Leave>",
            lambda _: self._canvas.unbind_all("<MouseWheel>"))
        self._canvas.bind("<Button-4>",
            lambda _: self._canvas.yview_scroll(-1, "units"))
        self._canvas.bind("<Button-5>",
            lambda _: self._canvas.yview_scroll(1, "units"))

        self._canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self._refresh_grid()

    def _on_canvas_resize(self, event):
        """Recalculate columns and reflow grid when the window size changes."""
        self._canvas.itemconfig(self._cwin, width=event.width)
        cols = max(1, event.width // (CARD_W + 20))
        if not hasattr(self, '_last_cols') or self._last_cols != cols:
            self._last_cols = cols
            self._refresh_grid(self.search_var.get())

    def _mw(self, event):
        self._canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    # ── Status bar ─────────────────────────────────────────────────────────────

    def _build_statusbar(self):
        bar = tk.Frame(self, bg=BG3, height=28)
        bar.pack(fill="x", side="bottom")
        bar.pack_propagate(False)
        self.status_label = tk.Label(bar, text="Ready", font=FONT_SMALL,
                                     bg=BG3, fg=GRAY3, anchor="w")
        self.status_label.pack(side="left", padx=16)

        self._server_lbl = tk.Label(bar, text="", font=FONT_SMALL,
                                    bg=BG3, fg=GRAY3, anchor="e")
        self._server_lbl.pack(side="right", padx=16)

    def _set_status(self, msg: str):
        if self.status_label:
            self.status_label.config(text=msg)

    # ── Grid Refresh ───────────────────────────────────────────────────────────

    def _refresh_grid(self, query=""):
        for w in self._grid_frame.winfo_children():
            w.destroy()
        self.photo_cache.clear()

        videos = self.video_library
        if query:
            videos = [v for v in videos if query.lower() in v["name"].lower()]

        self._count_lbl.config(text=f"{len(videos)} title{'s' if len(videos)!=1 else ''}")

        if not videos:
            tk.Label(self._grid_frame,
                     text="No videos found.\nClick  ＋ Scan Folder  to add your library.",
                     font=("Segoe UI", 13), bg=BG, fg=GRAY3,
                     justify="center").pack(pady=60)
            return

        # Safely determine width to prevent 1-column bug on initialization
        self.update_idletasks()
        w = self._canvas.winfo_width()
        if w < 200: w = 1100 
            
        cols = max(1, w // (CARD_W + 20))
        if hasattr(self, '_last_cols') and self._last_cols != cols:
            self._last_cols = cols

        self._last_cols = cols
        for i, video in enumerate(videos):
            self._make_card(video, i // cols, i % cols)

        for c in range(cols):
            self._grid_frame.columnconfigure(c, weight=1)

    def _make_card(self, video: Dict, row: int, col: int):
        """Craft a single poster card."""
        outer = tk.Frame(self._grid_frame, bg=BG, padx=10, pady=10)
        outer.grid(row=row, column=col, sticky="n")

        card = tk.Frame(outer, bg=CARD, width=CARD_W, height=CARD_H,
                        highlightthickness=2,
                        highlightbackground=GRAY4,
                        cursor="hand2")
        card.pack()
        card.pack_propagate(False)

        # ── Poster area ──
        poster = tk.Frame(card, bg="#111111", width=CARD_W, height=THUMB_H)
        poster.pack(fill="x")
        poster.pack_propagate(False)

        vid_id = video.get("id", "")
        thumb  = self.thumbnails_cache.get(vid_id)

        if thumb and Path(thumb).exists():
            try:
                img  = Image.open(thumb).resize(
                    (CARD_W, THUMB_H), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.photo_cache[vid_id] = photo
                lbl = tk.Label(poster, image=photo, bg="#111111")
                lbl.image = photo
                lbl.pack(fill="both", expand=True)
            except Exception:
                self._placeholder(poster)
        else:
            self._placeholder(poster)

        # ── Info area ──
        info = tk.Frame(card, bg=CARD, padx=10, pady=10)
        info.pack(fill="both", expand=True)

        name = video["name"]
        display = (name[:35] + "…") if len(name) > 35 else name
        tk.Label(info, text=display, font=FONT_CARD, bg=CARD,
                 fg=WHITE, anchor="nw", wraplength=CARD_W - 24,
                 justify="left", height=2).pack(fill="x")

        # Watched Badge
        if video.get("id") in self.cache.get("watched", []):
            badge = tk.Frame(info, bg=RED)
            badge.place(relx=1.0, rely=0.0, anchor="ne", x=5)
            tk.Label(badge, text="WATCHED", font=("Segoe UI", 7, "bold"),
                     bg=RED, fg=WHITE, padx=4).pack()

        meta = f"{video.get('year','—')}  ·  {video['size']}"
        tk.Label(info, text=meta, font=FONT_SMALL, bg=CARD,
                 fg=GRAY3, anchor="w").pack(fill="x", pady=(4, 0))

        # Category pill
        cat = video.get("category", "")
        if cat:
            pill = tk.Frame(info, bg=GRAY4)
            pill.pack(anchor="w", pady=(6, 0))
            tk.Label(pill, text=f" {cat} ", font=("Segoe UI", 7),
                     bg=GRAY4, fg=GRAY2).pack()

        # ── Hover ──
        all_w = self._gather(card)

        def enter(_e, c=card):
            c.config(highlightbackground=RED)
            for w in self._gather(c):
                try:
                    w.config(bg=CARD_HOVER)
                except Exception:
                    pass

        def leave(_e, c=card, v=video):
            sel = self.current_video
            c.config(highlightbackground=RED if sel and sel.get("id") == v.get("id") else GRAY4)
            for w in self._gather(c):
                try:
                    w.config(bg=CARD)
                except Exception:
                    pass

        def click(_e, v=video, c=card):
            # Deselect all
            for child in self._grid_frame.winfo_children():
                for f in child.winfo_children():
                    try: f.config(highlightbackground=GRAY4)
                    except Exception: pass
            c.config(highlightbackground=WHITE)
            self._select_video(v)

        for w in all_w:
            w.bind("<Enter>", enter)
            w.bind("<Leave>", leave)
            w.bind("<Button-1>", click)

    def _gather(self, widget) -> list:
        """Recursively collect widget and all children."""
        result = [widget]
        for child in widget.winfo_children():
            result.extend(self._gather(child))
        return result

    def _placeholder(self, parent):
        tk.Label(parent, text="🎬", font=("Segoe UI", 44),
                 bg="#111111", fg=RED).pack(expand=True)

    # ── Video Selection ────────────────────────────────────────────────────────

    def _select_video(self, video: Dict):
        self.current_video = video

        # Hero text
        self.hero_title.config(text=video["name"])

        year = video.get("year", "")
        genre = video.get("genre", "")
        runtime = video.get("runtime", "")
        meta_parts = [p for p in [year, genre, runtime] if p]
        self._hero_meta.config(text="  ·  ".join(meta_parts) if meta_parts else "")

        plot = video.get("plot", f"📂 {video['path']}")
        self.hero_desc.config(text=plot)

        tag = video.get("category", "").upper()
        self._hero_tag.config(text=f"▐ {tag}" if tag else "")

        # Stars
        for w in self._star_frame.winfo_children():
            w.destroy()
        try:
            rating = float(video.get("rating", 0))
            if rating:
                StarRating(self._star_frame, rating, bg=BG).pack(side="left")
        except Exception:
            pass

        # Buttons
        for w in self._hero_btns.winfo_children():
            w.pack_forget()
        self._btn_play.pack(side="left", padx=(0, 12))
        self._btn_trailer.pack(side="left", padx=(0, 12))
        self._btn_cast.pack(side="left")
        self._btn_link.pack(side="left")

        # Blurred hero bg in background thread
        threading.Thread(target=self._update_hero_image,
                         args=(video,), daemon=True).start()

    # ── Library I/O ───────────────────────────────────────────────────────────

    def _load_cache(self) -> Dict:
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'r') as f:
                    return json.load(f)
            except: pass
        return {"watched": [], "progress": {}}

    def _save_cache(self):
        self.cache_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.cache_file, 'w') as f:
            json.dump(self.cache, f)

    def _mark_watched(self, vid_id):
        if vid_id not in self.cache["watched"]:
            self.cache["watched"].append(vid_id)
            self._save_cache()
            self._refresh_grid(self.search_var.get())

    def _load_library(self) -> List[Dict]:
        if self.video_library_file.exists():
            try:
                with open(self.video_library_file, 'r') as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def _save_library(self):
        with open(self.video_library_file, 'w') as f:
            json.dump(self.video_library, f, indent=2)

    def _load_cached_thumbnails(self):
        for thumb in Path("data/thumbnails").glob("*.jpg"):
            self.thumbnails_cache[thumb.stem] = str(thumb)

    # ── Folder Scan ───────────────────────────────────────────────────────────

    def _scan_folder(self):
        folder = filedialog.askdirectory(title="Select Video Library Folder")
        if not folder:
            return

        exts = {'.mp4', '.mkv', '.avi', '.mov', '.wmv', '.flv', '.webm'}
        existing = {v["path"] for v in self.video_library}
        added = 0

        for root, _, files in os.walk(folder):
            for file in files:
                if Path(file).suffix.lower() not in exts:
                    continue
                full = os.path.join(root, file)
                if full in existing:
                    continue
                vid = {
                    "id":       f"{len(self.video_library) + added + 1}",
                    "name":     clean_title(Path(full).stem),
                    "path":     full,
                    "size":     format_size(os.path.getsize(full)),
                    "category": Path(root).name,
                    "thumbnail":"",
                    "added_at": str(Path(full).stat().st_mtime),
                    "year": "", "genre": "", "runtime": "",
                    "plot": "", "rating": "",
                }
                self.video_library.append(vid)
                added += 1
                threading.Thread(target=self._fetch_metadata,
                                 args=(vid,), daemon=True).start()

        if added:
            self._save_library()
            self._refresh_grid()
            self._set_status(f"Added {added} new video{'s' if added!=1 else ''}.")
            messagebox.showinfo("Scan Complete",
                                f"Added {added} new video{'s' if added!=1 else ''} to library.")
        else:
            messagebox.showinfo("Scan Complete", "No new videos found.")

    # ── Metadata Fetch ────────────────────────────────────────────────────────

    def _fetch_metadata(self, video: Dict):
        try:
            title = clean_title(video["name"])
            url   = (f"https://www.omdbapi.com/?t={urllib.parse.quote(title)}"
                     f"&apikey=2557e0e7")
            r = requests.get(url, timeout=6)
            if r.status_code != 200:
                return
            data = r.json()
            if data.get("Response") != "True":
                return

            # Enrich video entry
            video["year"]    = data.get("Year", "")
            video["genre"]   = data.get("Genre", "").split(",")[0].strip()
            video["runtime"] = data.get("Runtime", "")
            video["plot"]    = data.get("Plot", "")
            video["rating"]  = data.get("imdbRating", "")
            video["name"]    = data.get("Title", video["name"])

            poster = data.get("Poster", "")
            if poster and poster != "N/A":
                img_bytes = requests.get(poster, timeout=8).content
                thumb_path = Path(f"data/thumbnails/{video['id']}.jpg")
                thumb_path.write_bytes(img_bytes)
                self.thumbnails_cache[video["id"]] = str(thumb_path)

            self._save_library()
            self.after(0, self._refresh_grid)

        except Exception as e:
            print(f"[Homeflix] Metadata fetch failed for '{video['name']}': {e}")

    # ── Playback ──────────────────────────────────────────────────────────────

    def _play_current(self):
        if not self.current_video:
            return
        path = self.current_video["path"]
        self._mark_watched(self.current_video["id"])
        try:
            if path.startswith("http"):
                # For Jellyfin streams, open in default browser or system player
                webbrowser.open(path)
            else:
                if os.name == 'nt':
                    os.startfile(path)
                else:
                    subprocess.call(['xdg-open', path])
        except Exception as e:
            messagebox.showerror("Error", f"Failed to play: {e}")

    # ── Jellyfin Integration ──────────────────────────────────────────────────

    def _sync_jellyfin(self):
        self._set_status("Connecting to Jellyfin...")
        threading.Thread(target=self._fetch_jellyfin_library, daemon=True).start()

    def _fetch_jellyfin_library(self):
        try:
            # Fetch Movies and Episodes from Jellyfin API
            url = f"{self.jellyfin_url}/Items?api_key={self.jellyfin_api_key}&Recursive=true&IncludeItemTypes=Movie,Episode&Fields=Overview,ProductionYear,RunTimeTicks,CommunityRating,Genres"
            response = requests.get(url, timeout=10)
            if response.status_code != 200:
                self.after(0, lambda: messagebox.showerror("Jellyfin Error", f"Server connection failed: {response.status_code}"))
                return
            
            data = response.json()
            items = data.get("Items", [])
            
            added = 0
            existing_paths = {v["path"] for v in self.video_library}
            
            for item in items:
                jf_id = item["Id"]
                # Use the static stream endpoint to play the original file directly
                stream_url = f"{self.jellyfin_url}/Videos/{jf_id}/stream?api_key={self.jellyfin_api_key}&static=true"
                
                if stream_url in existing_paths:
                    continue
                
                # Runtime calculation (Jellyfin ticks are 10,000,000 per second)
                ticks = item.get("RunTimeTicks", 0)
                runtime_mins = int(ticks / 600000000) if ticks else 0
                
                vid = {
                    "id":       f"jf_{jf_id}",
                    "name":     item.get("Name", "Unknown"),
                    "path":     stream_url,
                    "size":     "Jellyfin Stream",
                    "category": "Jellyfin",
                    "year":     str(item.get("ProductionYear", "")),
                    "genre":    item.get("Genres", [""])[0],
                    "runtime":  f"{runtime_mins} min" if runtime_mins else "",
                    "plot":     item.get("Overview", ""),
                    "rating":   str(item.get("CommunityRating", "")),
                    "is_stream": True
                }
                
                # Cache the poster locally
                poster_url = f"{self.jellyfin_url}/Items/{jf_id}/Images/Primary?api_key={self.jellyfin_api_key}"
                try:
                    img_bytes = requests.get(poster_url, timeout=5).content
                    thumb_path = Path(f"data/thumbnails/{vid['id']}.jpg")
                    thumb_path.write_bytes(img_bytes)
                    self.thumbnails_cache[vid["id"]] = str(thumb_path)
                except: pass
                
                self.video_library.append(vid)
                added += 1
            
            if added:
                self._save_library()
                self.after(0, self._refresh_grid)
                self.after(0, lambda: self._set_status(f"Synced {added} items from Jellyfin."))
            else:
                self.after(0, lambda: self._set_status("Jellyfin library is up to date."))

        except Exception as e:
            self.after(0, lambda: self._set_status(f"Jellyfin Sync Error: {e}"))

    def _open_trailer(self):
        if not self.current_video:
            return
        q = urllib.parse.quote(f"{self.current_video['name']} trailer")
        webbrowser.open(f"https://www.youtube.com/results?search_query={q}")

    # ── Casting ───────────────────────────────────────────────────────────────

    def _discover_devices(self):
        try:
            casts, _ = pychromecast.get_chromecasts()
            with self._chromecasts_lock:
                self.chromecasts = casts
        except Exception as e:
            print(f"[Homeflix] Cast discovery error: {e}")

    def _start_server_for_directory(self, directory: str):
        if self.httpd:
            self.httpd.shutdown()
            self.httpd.server_close()

        import functools
        handler = functools.partial(VideoStreamHandler, directory=directory)
        port = self.server_port
        while True:
            try:
                self.httpd = socketserver.TCPServer(("", port), handler)
                self.server_port = port
                break
            except OSError:
                port += 1

        self.server_thread = threading.Thread(
            target=self.httpd.serve_forever, daemon=True)
        self.server_thread.start()
        self.after(0, lambda: self._server_lbl.config(
            text=f"Stream server: {self.local_ip}:{self.server_port}"))

    def _cast_current(self):
        if not self.current_video:
            return
        if not CASTING_AVAILABLE:
            messagebox.showwarning("Unavailable",
                                   "pychromecast is not installed.")
            return
        self._open_cast_popup()

    def _show_stream_link(self):
        """Generate a manual stream link as an alternative to Chromecast."""
        if not self.current_video:
            return
        
        self._start_server_for_directory(os.path.dirname(self.current_video["path"]))
        safe = urllib.parse.quote(os.path.basename(self.current_video["path"]), safe="")
        url = f"http://{self.local_ip}:{self.server_port}/{safe}"
        
        # Copy to clipboard
        self.app.root.clipboard_clear()
        self.app.root.clipboard_append(url)
        
        messagebox.showinfo("Stream Link", 
            f"Casting alternative:\n\nStream URL:\n{url}\n\n"
            "This link has been copied to your clipboard. "
            "You can open it in any browser or VLC on your TV or another device.")

    def _open_cast_popup(self):
        pop = tk.Toplevel(self)
        pop.title("Cast to Device")
        pop.configure(bg=BG2)
        pop.geometry("340x440")
        pop.transient(self.app.root)
        pop.grab_set()

        # Center
        self.update_idletasks()
        x = self.app.root.winfo_x() + self.app.root.winfo_width()//2 - 170
        y = self.app.root.winfo_y() + self.app.root.winfo_height()//2 - 220
        pop.geometry(f"+{x}+{y}")

        tk.Frame(pop, bg=RED, height=3).pack(fill="x")

        tk.Label(pop, text="📺  Cast to Device",
                 font=("Segoe UI", 15, "bold"), bg=BG2, fg=WHITE).pack(pady=20)

        self._cast_list = tk.Frame(pop, bg=BG2)
        self._cast_list.pack(fill="both", expand=True, padx=20)

        self._populate_cast_list(pop)

        btn_row = tk.Frame(pop, bg=BG2)
        btn_row.pack(pady=16)
        AnimButton(btn_row, "🔄 Refresh", width=120, height=34,
                   command=lambda: self._refresh_cast(pop),
                   bg=GRAY4, hover_bg="#3a3a3a").pack(side="left", padx=6)
        AnimButton(btn_row, "Cancel", width=100, height=34,
                   command=pop.destroy,
                   bg=GRAY4, hover_bg="#3a3a3a").pack(side="left", padx=6)

    def _populate_cast_list(self, popup):
        for w in self._cast_list.winfo_children():
            w.destroy()

        with self._chromecasts_lock:
            casts = list(self.chromecasts)

        if self.manual_cast_ip:
            manual_exists = any(
                getattr(c, 'host', None) == self.manual_cast_ip for c in casts)
            if not manual_exists:
                self._cast_device_btn(
                    f"🌐  Manual  ({self.manual_cast_ip})",
                    lambda ip=self.manual_cast_ip, p=popup:
                        threading.Thread(target=self._cast_to_ip,
                                         args=(ip, p), daemon=True).start())

        if not casts and not self.manual_cast_ip:
            tk.Label(self._cast_list,
                     text="No devices found.\nEnsure Chromecast is on the same network.",
                     font=FONT_SMALL, bg=BG2, fg=GRAY2,
                     justify="center").pack(pady=20)
        else:
            for cast in casts:
                name = cast.name if hasattr(cast, 'name') else str(cast)
                self._cast_device_btn(
                    f"📺  {name}",
                    lambda c=cast, p=popup: self._start_cast(c, p))

    def _cast_device_btn(self, label: str, cmd):
        f = tk.Frame(self._cast_list, bg=GRAY4, cursor="hand2")
        f.pack(fill="x", pady=4)
        lbl = tk.Label(f, text=label, font=("Segoe UI", 11),
                       bg=GRAY4, fg=WHITE, anchor="w", pady=10, padx=14)
        lbl.pack(fill="x")
        for w in (f, lbl):
            w.bind("<Enter>", lambda e, x=f: x.config(bg="#3a3a3a"))
            w.bind("<Leave>", lambda e, x=f: x.config(bg=GRAY4))
            w.bind("<Button-1>", lambda e: cmd())

    def _refresh_cast(self, popup):
        with self._chromecasts_lock:
            self.chromecasts = []
        threading.Thread(target=self._discover_devices, daemon=True).start()
        self.after(2200, lambda: self._populate_cast_list(popup))

    def _cast_to_ip(self, ip: str, popup):
        try:
            self.after(0, lambda: self._set_status(f"Connecting to {ip}..."))

            # Using get_chromecasts with a host filter is often safer than the 
            # from_host helper in environments with zeroconf/unpacking issues.
            casts, browser = pychromecast.get_chromecasts(known_hosts=[ip], timeout=5)
            if not casts:
                raise Exception(f"No Chromecast found at {ip}")
            
            cast = casts[0]
            cast.wait()

            cast_name = getattr(
                getattr(cast, "device", None),
                "friendly_name",
                None
            ) or getattr(cast, "name", "Unknown Device")

            with self._chromecasts_lock:
                if cast not in self.chromecasts:
                    self.chromecasts.append(cast)

            self._mark_watched(self.current_video["id"])
            self.after(0, lambda c=cast: self._start_cast(c, popup))

        except Exception as e:
            err_msg = str(e)

            self.after(
                0,
                lambda m=err_msg: messagebox.showerror(
                    "Connection Error",
                    f"Could not connect to {ip}:\n{m}"
                )
            )

    def _start_cast(self, cast, popup):
        if popup.winfo_exists():
            popup.destroy()
        video = self.current_video
        try:
            if video.get("is_stream"):
                url = video["path"]
            else:
                self._start_server_for_directory(os.path.dirname(video["path"]))
                safe   = urllib.parse.quote(
                    os.path.basename(video["path"]),
                    safe=""
                )
                url    = f"http://{self.local_ip}:{self.server_port}/{safe}"

            ctype  = mimetypes.guess_type(video["path"])[0] or "video/mp4"
            if video["path"].lower().endswith(('.mkv', '.webm')):
                ctype = "video/x-matroska"

            cast.wait()
            mc = cast.media_controller
            print("CAST URL:", url)
            print("CONTENT TYPE:", ctype)
            mc.play_media(url, ctype)
            mc.block_until_active()

            friendly_name = cast.name if hasattr(cast, 'name') else "Chromecast"
            self._set_status(f"Casting to {friendly_name}")
            messagebox.showinfo("Casting",
                f"Now casting '{video['name']}' to {friendly_name}!")
        except Exception as e:
            messagebox.showerror("Cast Error", f"Failed to cast:\n{e}")

    # ── Network Config ────────────────────────────────────────────────────────

    def _show_network_config(self):
        pop = tk.Toplevel(self)
        pop.title("Network Configuration")
        pop.geometry("420x280")
        pop.configure(bg=BG2)
        pop.transient(self.app.root)
        pop.grab_set()

        self.update_idletasks()
        x = self.app.root.winfo_x() + self.app.root.winfo_width()//2 - 210
        y = self.app.root.winfo_y() + self.app.root.winfo_height()//2 - 140
        pop.geometry(f"+{x}+{y}")

        tk.Frame(pop, bg=RED, height=3).pack(fill="x")
        tk.Label(pop, text="Network Settings", font=("Segoe UI", 14, "bold"),
                 bg=BG2, fg=WHITE).pack(pady=20)

        def row(label, value):
            f = tk.Frame(pop, bg=BG2)
            f.pack(fill="x", padx=36, pady=5)
            tk.Label(f, text=label, bg=BG2, fg=GRAY2,
                     font=FONT_SMALL, width=16, anchor="w").pack(side="left")
            var = tk.StringVar(value=value)
            tk.Entry(f, textvariable=var, bg=GRAY4, fg=WHITE,
                     insertbackground=WHITE, relief="flat",
                     font=FONT_NAV).pack(side="right", fill="x", expand=True)
            return var

        ip_var   = row("Manual Cast IP:", self.manual_cast_ip)
        port_var = row("Stream Port:", str(self.server_port))

        def save():
            try:
                self.manual_cast_ip = ip_var.get().strip()
                self.server_port    = int(port_var.get())
                self.app.settings.set("homeflix_manual_ip", self.manual_cast_ip)
                self.app.settings.set("homeflix_port",      self.server_port)
                if self.manual_cast_ip:
                    threading.Thread(target=self._add_manual_cast,
                                     args=(self.manual_cast_ip,), daemon=True).start()
                pop.destroy()
                messagebox.showinfo("Saved", "Network settings saved.")
            except ValueError:
                messagebox.showerror("Error", "Invalid port number.")

        AnimButton(pop, "Save Settings", command=save,
                   bg=RED, hover_bg=RED_DARK, width=160, height=40).pack(pady=22)

    def _add_manual_cast(self, ip: str):
        try:
            casts, browser = pychromecast.get_chromecasts(known_hosts=[ip], timeout=5)
            if not casts:
                return
            cast = casts[0]
            cast.wait()
            with self._chromecasts_lock:
                if cast not in self.chromecasts:
                    self.chromecasts.append(cast)
        except Exception as e:
            print(f"[Homeflix] Manual cast failed ({ip}): {e}")

    # ── Search ────────────────────────────────────────────────────────────────

    def _on_search(self, _event=None):
        self._refresh_grid(self.search_var.get())