"""
Network Tools Module
Ping, IP info, and basic port scanner
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING
import socket
import subprocess
import platform
import threading
import re

if TYPE_CHECKING:
    from main import ToolkitApp


class NetworkTools(ttk.Frame):
    """Network utilities and tools"""
    
    def __init__(self, parent, app: 'ToolkitApp'):
        """
        Initialize network tools
        
        Args:
            parent: Parent widget
            app: Main application instance
        """
        super().__init__(parent)
        self.app = app
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create network tools widgets"""
        # Header
        header = ttk.Frame(self)
        header.pack(fill="x", padx=10, pady=10)
        
        back_btn = ttk.Button(header, text="← Back", command=self.app.show_dashboard, width=10)
        back_btn.pack(side="left")
        
        title_label = ttk.Label(header, text="🌐 Network Tools", font=("Segoe UI", 16, "bold"))
        title_label.pack(side="left", padx=20)
        
        # Notebook for different tools
        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Ping tool tab
        ping_frame = ttk.Frame(notebook, padding=20)
        notebook.add(ping_frame, text="📡 Ping")
        self._create_ping_tool(ping_frame)
        
        # IP info tab
        ip_frame = ttk.Frame(notebook, padding=20)
        notebook.add(ip_frame, text="🔍 IP Info")
        self._create_ip_info(ip_frame)
        
        # Port scanner tab
        port_frame = ttk.Frame(notebook, padding=20)
        notebook.add(port_frame, text="🔌 Port Scanner")
        self._create_port_scanner(port_frame)
    
    def _create_ping_tool(self, parent):
        """Create ping tool interface"""
        ttk.Label(parent, text="Ping Host", font=("Segoe UI", 12, "bold")).pack(pady=(0, 10))
        
        # Input
        input_frame = ttk.LabelFrame(parent, text="Target", padding=15)
        input_frame.pack(fill="x", pady=(0, 20))
        
        input_inner = ttk.Frame(input_frame)
        input_inner.pack(fill="x")
        
        ttk.Label(input_inner, text="Host:").pack(side="left", padx=(0, 5))
        self.ping_host_var = tk.StringVar(value="google.com")
        ttk.Entry(input_inner, textvariable=self.ping_host_var, width=30).pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        ttk.Label(input_inner, text="Count:").pack(side="left", padx=(10, 5))
        self.ping_count_var = tk.IntVar(value=4)
        ttk.Spinbox(input_inner, from_=1, to=20, textvariable=self.ping_count_var, width=10).pack(side="left")
        
        # Ping button
        self.ping_btn = ttk.Button(parent, text="📡 Ping", command=self._ping_host, width=15)
        self.ping_btn.pack(pady=10)
        
        # Results
        results_frame = ttk.LabelFrame(parent, text="Results", padding=15)
        results_frame.pack(fill="both", expand=True)
        
        self.ping_text = tk.Text(results_frame, height=15, width=70, state="disabled", font=("Courier", 9))
        scrollbar = ttk.Scrollbar(results_frame, command=self.ping_text.yview)
        self.ping_text.configure(yscrollcommand=scrollbar.set)
        
        self.ping_text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def _ping_host(self):
        """Ping a host"""
        host = self.ping_host_var.get().strip()
        count = self.ping_count_var.get()
        
        if not host:
            messagebox.showwarning("Input Required", "Please enter a host to ping")
            return
        
        self.ping_btn.config(state="disabled")
        self.ping_text.config(state="normal")
        self.ping_text.delete("1.0", tk.END)
        self.ping_text.insert("1.0", f"Pinging {host}...\n\n")
        self.ping_text.config(state="disabled")
        
        # Run ping in thread
        thread = threading.Thread(target=self._ping_thread, args=(host, count), daemon=True)
        thread.start()
    
    def _ping_thread(self, host: str, count: int):
        """Ping in background thread"""
        try:
            # Build ping command based on OS
            param = '-n' if platform.system().lower() == 'windows' else '-c'
            command = ['ping', param, str(count), host]
            
            # Execute ping
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            output = result.stdout + result.stderr
            
            # Update UI
            self.after(0, lambda: self._display_ping_result(output))
            
        except subprocess.TimeoutExpired:
            self.after(0, lambda: self._display_ping_result("Ping timed out"))
        except Exception as e:
            self.after(0, lambda: self._display_ping_result(f"Error: {str(e)}"))
        finally:
            self.after(0, lambda: self.ping_btn.config(state="normal"))
    
    def _display_ping_result(self, output: str):
        """Display ping results"""
        self.ping_text.config(state="normal")
        self.ping_text.delete("1.0", tk.END)
        self.ping_text.insert("1.0", output)
        self.ping_text.config(state="disabled")
    
    def _create_ip_info(self, parent):
        """Create IP info interface"""
        ttk.Label(parent, text="IP Information", font=("Segoe UI", 12, "bold")).pack(pady=(0, 10))
        
        # Get info button
        ttk.Button(parent, text="🔍 Get IP Info", command=self._get_ip_info, width=15).pack(pady=10)
        
        # Results
        results_frame = ttk.LabelFrame(parent, text="Network Information", padding=15)
        results_frame.pack(fill="both", expand=True, pady=(0, 20))
        
        self.ip_text = tk.Text(results_frame, height=15, width=70, state="disabled", font=("Courier", 10))
        scrollbar = ttk.Scrollbar(results_frame, command=self.ip_text.yview)
        self.ip_text.configure(yscrollcommand=scrollbar.set)
        
        self.ip_text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Lookup frame
        lookup_frame = ttk.LabelFrame(parent, text="Hostname Lookup", padding=15)
        lookup_frame.pack(fill="x")
        
        lookup_inner = ttk.Frame(lookup_frame)
        lookup_inner.pack(fill="x")
        
        ttk.Label(lookup_inner, text="Host:").pack(side="left", padx=(0, 5))
        self.lookup_var = tk.StringVar()
        ttk.Entry(lookup_inner, textvariable=self.lookup_var, width=30).pack(side="left", fill="x", expand=True, padx=(0, 5))
        ttk.Button(lookup_inner, text="Lookup", command=self._lookup_host, width=12).pack(side="left")
        
        self.lookup_result_label = ttk.Label(lookup_frame, text="", font=("Segoe UI", 9))
        self.lookup_result_label.pack(anchor="w", pady=(10, 0))
    
    def _get_ip_info(self):
        """Get local IP information"""
        self.ip_text.config(state="normal")
        self.ip_text.delete("1.0", tk.END)
        
        try:
            # Hostname
            hostname = socket.gethostname()
            self.ip_text.insert("1.0", f"Hostname: {hostname}\n\n")
            
            # Local IP
            local_ip = socket.gethostbyname(hostname)
            self.ip_text.insert(tk.END, f"Local IP: {local_ip}\n\n")
            
            # All addresses
            self.ip_text.insert(tk.END, "All Network Interfaces:\n")
            self.ip_text.insert(tk.END, "-" * 50 + "\n")
            
            # Get all addresses (simplified)
            try:
                addrs = socket.getaddrinfo(hostname, None)
                seen = set()
                for addr in addrs:
                    ip = addr[4][0]
                    if ip not in seen:
                        seen.add(ip)
                        self.ip_text.insert(tk.END, f"  {ip}\n")
            except:
                pass
            
            self.ip_text.insert(tk.END, "\n" + "=" * 50 + "\n\n")
            self.ip_text.insert(tk.END, "Note: Public IP detection requires internet connection.\n")
            self.ip_text.insert(tk.END, "Use online services to check your public IP.\n")
            
        except Exception as e:
            self.ip_text.insert("1.0", f"Error getting IP info: {str(e)}\n")
        
        self.ip_text.config(state="disabled")
    
    def _lookup_host(self):
        """Lookup hostname"""
        host = self.lookup_var.get().strip()
        
        if not host:
            messagebox.showwarning("Input Required", "Please enter a hostname or IP")
            return
        
        try:
            # Try to resolve hostname
            ip = socket.gethostbyname(host)
            self.lookup_result_label.config(text=f"✓ Resolved: {ip}", foreground="green")
        except socket.gaierror:
            self.lookup_result_label.config(text="✗ Could not resolve hostname", foreground="red")
        except Exception as e:
            self.lookup_result_label.config(text=f"✗ Error: {str(e)}", foreground="red")
    
    def _create_port_scanner(self, parent):
        """Create port scanner interface"""
        ttk.Label(parent, text="Port Scanner", font=("Segoe UI", 12, "bold")).pack(pady=(0, 5))
        ttk.Label(parent, text="⚠️ Warning: Only scan hosts you own or have permission to scan", foreground="orange").pack(pady=(0, 20))
        
        # Input
        input_frame = ttk.LabelFrame(parent, text="Scan Configuration", padding=15)
        input_frame.pack(fill="x", pady=(0, 20))
        
        # Host
        host_frame = ttk.Frame(input_frame)
        host_frame.pack(fill="x", pady=5)
        ttk.Label(host_frame, text="Host:", width=12).pack(side="left")
        self.scan_host_var = tk.StringVar(value="127.0.0.1")
        ttk.Entry(host_frame, textvariable=self.scan_host_var, width=30).pack(side="left", fill="x", expand=True)
        
        # Port range
        port_frame = ttk.Frame(input_frame)
        port_frame.pack(fill="x", pady=5)
        ttk.Label(port_frame, text="Port Range:", width=12).pack(side="left")
        self.port_start_var = tk.IntVar(value=1)
        ttk.Entry(port_frame, textvariable=self.port_start_var, width=10).pack(side="left", padx=(0, 5))
        ttk.Label(port_frame, text="to").pack(side="left", padx=5)
        self.port_end_var = tk.IntVar(value=1024)
        ttk.Entry(port_frame, textvariable=self.port_end_var, width=10).pack(side="left", padx=(5, 0))
        
        # Scan button
        self.scan_btn = ttk.Button(parent, text="🔌 Scan Ports", command=self._scan_ports, width=15)
        self.scan_btn.pack(pady=10)
        
        # Progress
        self.scan_progress_var = tk.StringVar(value="")
        ttk.Label(parent, textvariable=self.scan_progress_var, font=("Segoe UI", 9)).pack(pady=5)
        
        # Results
        results_frame = ttk.LabelFrame(parent, text="Open Ports", padding=15)
        results_frame.pack(fill="both", expand=True)
        
        self.port_text = tk.Text(results_frame, height=12, width=70, state="disabled", font=("Courier", 9))
        scrollbar = ttk.Scrollbar(results_frame, command=self.port_text.yview)
        self.port_text.configure(yscrollcommand=scrollbar.set)
        
        self.port_text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def _scan_ports(self):
        """Scan ports on host"""
        host = self.scan_host_var.get().strip()
        start_port = self.port_start_var.get()
        end_port = self.port_end_var.get()
        
        if not host:
            messagebox.showwarning("Input Required", "Please enter a host to scan")
            return
        
        if start_port < 1 or end_port > 65535 or start_port > end_port:
            messagebox.showerror("Invalid Range", "Port range must be between 1-65535 and start <= end")
            return
        
        if end_port - start_port > 1000:
            if not messagebox.askyesno("Large Range", "Scanning more than 1000 ports may take a while. Continue?"):
                return
        
        self.scan_btn.config(state="disabled")
        self.port_text.config(state="normal")
        self.port_text.delete("1.0", tk.END)
        self.port_text.insert("1.0", f"Scanning {host} ports {start_port}-{end_port}...\n\n")
        self.port_text.config(state="disabled")
        
        # Scan in thread
        thread = threading.Thread(target=self._scan_ports_thread, args=(host, start_port, end_port), daemon=True)
        thread.start()
    
    def _scan_ports_thread(self, host: str, start: int, end: int):
        """Scan ports in background thread"""
        open_ports = []
        total_ports = end - start + 1
        
        try:
            for port in range(start, end + 1):
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(0.5)
                    result = sock.connect_ex((host, port))
                    sock.close()
                    
                    if result == 0:
                        open_ports.append(port)
                        self.after(0, lambda p=port: self._add_open_port(p))
                    
                    # Update progress
                    progress = ((port - start + 1) / total_ports) * 100
                    self.after(0, lambda p=progress: self.scan_progress_var.set(f"Progress: {p:.1f}%"))
                    
                except:
                    pass
            
            # Finish
            self.after(0, lambda: self._finish_scan(len(open_ports)))
            
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Error", f"Scan failed: {str(e)}"))
        finally:
            self.after(0, lambda: self.scan_btn.config(state="normal"))
    
    def _add_open_port(self, port: int):
        """Add open port to results"""
        self.port_text.config(state="normal")
        
        # Get service name if known
        try:
            service = socket.getservbyport(port)
        except:
            service = "unknown"
        
        self.port_text.insert(tk.END, f"Port {port:5d} - OPEN  ({service})\n")
        self.port_text.config(state="disabled")
        self.port_text.see(tk.END)
    
    def _finish_scan(self, count: int):
        """Finish port scan"""
        self.port_text.config(state="normal")
        self.port_text.insert(tk.END, f"\n{'='*50}\n")
        self.port_text.insert(tk.END, f"Scan complete. Found {count} open port(s).\n")
        self.port_text.config(state="disabled")
        self.scan_progress_var.set("Complete!")

# Made with Bob
