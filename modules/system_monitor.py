"""
System Monitor Dashboard - Real-time system monitoring
CPU, RAM, Disk, Network, and Temperature monitoring with graphs
"""

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING
import psutil
import threading
import time
from datetime import datetime

if TYPE_CHECKING:
    from main import ToolkitApp


class SystemMonitor(ttk.Frame):
    """Real-time system monitoring dashboard"""
    
    def __init__(self, parent, app: 'ToolkitApp'):
        """Initialize system monitor"""
        super().__init__(parent)
        self.app = app
        
        self.monitoring = False
        self.monitor_thread = None
        
        # Data storage for graphs
        self.cpu_history = []
        self.ram_history = []
        self.network_history = []
        self.max_history = 60  # Keep 60 data points
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create monitor widgets"""
        # Header
        header = ttk.Frame(self)
        header.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(header, text="← Back", command=self._on_back, width=10).pack(side="left", padx=5)
        ttk.Label(header, text="📊 System Monitor", font=("Segoe UI", 16, "bold")).pack(side="left", padx=10)
        
        # Control buttons
        self.monitor_btn = ttk.Button(
            header,
            text="▶ Start Monitoring",
            command=self._toggle_monitoring,
            width=18
        )
        self.monitor_btn.pack(side="right", padx=5)
        
        # Main content with scrollbar
        canvas = tk.Canvas(self, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Overview cards
        overview_frame = ttk.Frame(scrollable_frame)
        overview_frame.pack(fill="x", padx=10, pady=5)
        
        # CPU Card
        self.cpu_card = self._create_metric_card(overview_frame, "💻 CPU Usage", "0%")
        self.cpu_card.pack(side="left", fill="both", expand=True, padx=5)
        
        # RAM Card
        self.ram_card = self._create_metric_card(overview_frame, "🧠 RAM Usage", "0%")
        self.ram_card.pack(side="left", fill="both", expand=True, padx=5)
        
        # Disk Card
        self.disk_card = self._create_metric_card(overview_frame, "💾 Disk Usage", "0%")
        self.disk_card.pack(side="left", fill="both", expand=True, padx=5)
        
        # Network Card
        self.network_card = self._create_metric_card(overview_frame, "🌐 Network", "0 KB/s")
        self.network_card.pack(side="left", fill="both", expand=True, padx=5)
        
        # Detailed sections
        # CPU Details
        cpu_frame = ttk.LabelFrame(scrollable_frame, text="CPU Information", padding=10)
        cpu_frame.pack(fill="x", padx=10, pady=5)
        
        self.cpu_details = ttk.Label(cpu_frame, text="", font=("Consolas", 9), justify="left")
        self.cpu_details.pack(anchor="w")
        
        # CPU Graph
        self.cpu_graph_canvas = tk.Canvas(cpu_frame, height=100, bg="white")
        self.cpu_graph_canvas.pack(fill="x", pady=5)
        
        # RAM Details
        ram_frame = ttk.LabelFrame(scrollable_frame, text="Memory Information", padding=10)
        ram_frame.pack(fill="x", padx=10, pady=5)
        
        self.ram_details = ttk.Label(ram_frame, text="", font=("Consolas", 9), justify="left")
        self.ram_details.pack(anchor="w")
        
        # RAM Graph
        self.ram_graph_canvas = tk.Canvas(ram_frame, height=100, bg="white")
        self.ram_graph_canvas.pack(fill="x", pady=5)
        
        # Disk Details
        disk_frame = ttk.LabelFrame(scrollable_frame, text="Disk Information", padding=10)
        disk_frame.pack(fill="x", padx=10, pady=5)
        
        self.disk_tree = ttk.Treeview(
            disk_frame,
            columns=("device", "mountpoint", "total", "used", "free", "percent"),
            show="headings",
            height=5
        )
        
        self.disk_tree.heading("device", text="Device")
        self.disk_tree.heading("mountpoint", text="Mount Point")
        self.disk_tree.heading("total", text="Total")
        self.disk_tree.heading("used", text="Used")
        self.disk_tree.heading("free", text="Free")
        self.disk_tree.heading("percent", text="Usage %")
        
        self.disk_tree.column("device", width=100)
        self.disk_tree.column("mountpoint", width=150)
        self.disk_tree.column("total", width=100)
        self.disk_tree.column("used", width=100)
        self.disk_tree.column("free", width=100)
        self.disk_tree.column("percent", width=80)
        
        self.disk_tree.pack(fill="x")
        
        # Network Details
        network_frame = ttk.LabelFrame(scrollable_frame, text="Network Information", padding=10)
        network_frame.pack(fill="x", padx=10, pady=5)
        
        self.network_details = ttk.Label(network_frame, text="", font=("Consolas", 9), justify="left")
        self.network_details.pack(anchor="w")
        
        # Network Graph
        self.network_graph_canvas = tk.Canvas(network_frame, height=100, bg="white")
        self.network_graph_canvas.pack(fill="x", pady=5)
        
        # Process List
        process_frame = ttk.LabelFrame(scrollable_frame, text="Top Processes (by CPU)", padding=10)
        process_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        process_tree_frame = ttk.Frame(process_frame)
        process_tree_frame.pack(fill="both", expand=True)
        
        process_scrollbar = ttk.Scrollbar(process_tree_frame)
        process_scrollbar.pack(side="right", fill="y")
        
        self.process_tree = ttk.Treeview(
            process_tree_frame,
            columns=("pid", "name", "cpu", "memory", "status"),
            show="headings",
            yscrollcommand=process_scrollbar.set,
            height=10
        )
        
        self.process_tree.heading("pid", text="PID")
        self.process_tree.heading("name", text="Name")
        self.process_tree.heading("cpu", text="CPU %")
        self.process_tree.heading("memory", text="Memory %")
        self.process_tree.heading("status", text="Status")
        
        self.process_tree.column("pid", width=80)
        self.process_tree.column("name", width=250)
        self.process_tree.column("cpu", width=80)
        self.process_tree.column("memory", width=100)
        self.process_tree.column("status", width=100)
        
        self.process_tree.pack(side="left", fill="both", expand=True)
        process_scrollbar.config(command=self.process_tree.yview)
        
        # System Info
        info_frame = ttk.LabelFrame(scrollable_frame, text="System Information", padding=10)
        info_frame.pack(fill="x", padx=10, pady=5)
        
        self.system_info = ttk.Label(info_frame, text="", font=("Consolas", 9), justify="left")
        self.system_info.pack(anchor="w")
        
        # Pack scrollable content
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Bind mouse wheel
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        
        # Status bar
        self.status_label = ttk.Label(self, text="Ready - Monitoring stopped", relief="sunken")
        self.status_label.pack(fill="x", padx=10, pady=5)
        
        # Load initial system info
        self._update_system_info()
    
    def _create_metric_card(self, parent, title: str, value: str) -> ttk.Frame:
        """Create a metric card"""
        card = ttk.Frame(parent, relief="raised", borderwidth=2)
        card_inner = ttk.Frame(card)
        card_inner.pack(fill="both", expand=True, padx=15, pady=15)
        
        title_label = ttk.Label(card_inner, text=title, font=("Segoe UI", 10))
        title_label.pack()
        
        value_label = ttk.Label(card_inner, text=value, font=("Segoe UI", 24, "bold"))
        value_label.pack(pady=5)
        
        # Store references
        card.title_label = title_label
        card.value_label = value_label
        
        return card
    
    def _toggle_monitoring(self):
        """Toggle system monitoring"""
        if self.monitoring:
            self._stop_monitoring()
        else:
            self._start_monitoring()
    
    def _start_monitoring(self):
        """Start monitoring system"""
        self.monitoring = True
        self.monitor_btn.config(text="⏸ Stop Monitoring")
        self.status_label.config(text="Monitoring system...")
        
        # Start monitor thread
        self.monitor_thread = threading.Thread(target=self._monitor_system, daemon=True)
        self.monitor_thread.start()
    
    def _stop_monitoring(self):
        """Stop monitoring system"""
        self.monitoring = False
        self.monitor_btn.config(text="▶ Start Monitoring")
        self.status_label.config(text="Monitoring stopped")
    
    def _monitor_system(self):
        """Monitor system in background thread"""
        last_net_io = psutil.net_io_counters()
        
        while self.monitoring:
            try:
                # CPU
                cpu_percent = psutil.cpu_percent(interval=1)
                self.cpu_history.append(cpu_percent)
                if len(self.cpu_history) > self.max_history:
                    self.cpu_history.pop(0)
                
                # RAM
                ram = psutil.virtual_memory()
                self.ram_history.append(ram.percent)
                if len(self.ram_history) > self.max_history:
                    self.ram_history.pop(0)
                
                # Network
                net_io = psutil.net_io_counters()
                bytes_sent = net_io.bytes_sent - last_net_io.bytes_sent
                bytes_recv = net_io.bytes_recv - last_net_io.bytes_recv
                network_speed = (bytes_sent + bytes_recv) / 1024  # KB/s
                self.network_history.append(network_speed)
                if len(self.network_history) > self.max_history:
                    self.network_history.pop(0)
                last_net_io = net_io
                
                # Disk
                disk = psutil.disk_usage('/')
                
                # Update UI
                self.after(0, self._update_ui, cpu_percent, ram, disk, network_speed)
                
            except Exception as e:
                print(f"Monitor error: {e}")
            
            time.sleep(1)
    
    def _update_ui(self, cpu_percent, ram, disk, network_speed):
        """Update UI with new data"""
        # Update cards
        self.cpu_card.value_label.config(text=f"{cpu_percent:.1f}%")
        self.ram_card.value_label.config(text=f"{ram.percent:.1f}%")
        self.disk_card.value_label.config(text=f"{disk.percent:.1f}%")
        self.network_card.value_label.config(text=f"{network_speed:.1f} KB/s")
        
        # Update CPU details
        cpu_count = psutil.cpu_count()
        cpu_freq = psutil.cpu_freq()
        cpu_text = f"Physical Cores: {psutil.cpu_count(logical=False)}\n"
        cpu_text += f"Logical Cores: {cpu_count}\n"
        if cpu_freq:
            cpu_text += f"Frequency: {cpu_freq.current:.2f} MHz (Max: {cpu_freq.max:.2f} MHz)"
        self.cpu_details.config(text=cpu_text)
        
        # Update RAM details
        ram_text = f"Total: {self._format_bytes(ram.total)}\n"
        ram_text += f"Available: {self._format_bytes(ram.available)}\n"
        ram_text += f"Used: {self._format_bytes(ram.used)} ({ram.percent:.1f}%)\n"
        ram_text += f"Free: {self._format_bytes(ram.free)}"
        self.ram_details.config(text=ram_text)
        
        # Update disk info
        self.disk_tree.delete(*self.disk_tree.get_children())
        for partition in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                self.disk_tree.insert("", "end", values=(
                    partition.device,
                    partition.mountpoint,
                    self._format_bytes(usage.total),
                    self._format_bytes(usage.used),
                    self._format_bytes(usage.free),
                    f"{usage.percent:.1f}%"
                ))
            except:
                pass
        
        # Update network details
        net_io = psutil.net_io_counters()
        net_text = f"Bytes Sent: {self._format_bytes(net_io.bytes_sent)}\n"
        net_text += f"Bytes Received: {self._format_bytes(net_io.bytes_recv)}\n"
        net_text += f"Packets Sent: {net_io.packets_sent:,}\n"
        net_text += f"Packets Received: {net_io.packets_recv:,}"
        self.network_details.config(text=net_text)
        
        # Update process list
        self._update_process_list()
        
        # Update graphs
        self._draw_graph(self.cpu_graph_canvas, self.cpu_history, "CPU %", "#2196F3")
        self._draw_graph(self.ram_graph_canvas, self.ram_history, "RAM %", "#4CAF50")
        self._draw_graph(self.network_graph_canvas, self.network_history, "Network KB/s", "#FF9800")
        
        # Update status
        uptime = datetime.now() - datetime.fromtimestamp(psutil.boot_time())
        self.status_label.config(text=f"Monitoring... | Uptime: {str(uptime).split('.')[0]}")
    
    def _update_process_list(self):
        """Update top processes list"""
        self.process_tree.delete(*self.process_tree.get_children())
        
        # Get all processes
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'status']):
            try:
                processes.append(proc.info)
            except:
                pass
        
        # Sort by CPU usage
        processes.sort(key=lambda x: x.get('cpu_percent', 0), reverse=True)
        
        # Show top 20
        for proc in processes[:20]:
            self.process_tree.insert("", "end", values=(
                proc.get('pid', 'N/A'),
                proc.get('name', 'N/A')[:40],
                f"{proc.get('cpu_percent', 0):.1f}%",
                f"{proc.get('memory_percent', 0):.1f}%",
                proc.get('status', 'N/A')
            ))
    
    def _draw_graph(self, canvas, data, label, color):
        """Draw a simple line graph"""
        canvas.delete("all")
        
        if not data:
            return
        
        width = canvas.winfo_width()
        height = canvas.winfo_height()
        
        if width <= 1:
            width = 800
        if height <= 1:
            height = 100
        
        # Draw background grid
        for i in range(0, 101, 25):
            y = height - (i / 100 * height)
            canvas.create_line(0, y, width, y, fill="#e0e0e0", dash=(2, 2))
            canvas.create_text(5, y, text=f"{i}%", anchor="w", fill="#666", font=("Arial", 8))
        
        # Draw data line
        if len(data) > 1:
            points = []
            step = width / (self.max_history - 1)
            
            for i, value in enumerate(data):
                x = i * step
                y = height - (value / 100 * height)
                points.extend([x, y])
            
            if len(points) >= 4:
                canvas.create_line(points, fill=color, width=2, smooth=True)
        
        # Draw label
        canvas.create_text(width - 5, 5, text=label, anchor="ne", fill="#333", font=("Arial", 10, "bold"))
    
    def _update_system_info(self):
        """Update static system information"""
        import platform
        
        info_text = f"System: {platform.system()} {platform.release()}\n"
        info_text += f"Machine: {platform.machine()}\n"
        info_text += f"Processor: {platform.processor()}\n"
        info_text += f"Python: {platform.python_version()}\n"
        
        boot_time = datetime.fromtimestamp(psutil.boot_time())
        info_text += f"Boot Time: {boot_time.strftime('%Y-%m-%d %H:%M:%S')}"
        
        self.system_info.config(text=info_text)
    
    def _format_bytes(self, bytes_value):
        """Format bytes to human readable format"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_value < 1024.0:
                return f"{bytes_value:.2f} {unit}"
            bytes_value /= 1024.0
        return f"{bytes_value:.2f} PB"
    
    def _on_back(self):
        """Handle back button"""
        self._stop_monitoring()
        self.app.show_dashboard()


# Made with Bob