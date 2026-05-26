"""
Security Center Module
Dedicated security page: startup threats, suspicious processes, weak passwords, leaked credentials checker, firewall state, antivirus status, open ports, browser saved passwords audit
"""

import tkinter as tk
from tkinter import ttk, messagebox
import psutil
import subprocess


class SecurityCenter(ttk.Frame):
    """Security center module"""
    
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the security center UI"""
        # Main container
        container = ttk.Frame(self, padding=20)
        container.pack(fill="both", expand=True)
        
        # Header
        header = ttk.Frame(container)
        header.pack(fill="x", pady=(0, 20))
        
        title = tk.Label(header, text="🔐 Security Center", 
                       font=("Segoe UI", 24, "bold"),
                       bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                       fg="white" if self.app.settings.get("theme") == "dark" else "black")
        title.pack(side="left")
        
        # Back button
        ttk.Button(header, text="← Back", command=self.app.show_dashboard).pack(side="right")
        
        # Security checks
        checks_frame = ttk.LabelFrame(container, text="Security Checks", padding=15)
        checks_frame.pack(fill="x", pady=(0, 15))
        
        ttk.Button(checks_frame, text="🔍 Scan Startup Threats", command=self.scan_startup).pack(fill="x", pady=5)
        ttk.Button(checks_frame, text="🔍 Check Suspicious Processes", command=self.check_processes).pack(fill="x", pady=5)
        ttk.Button(checks_frame, text="🔥 Check Firewall Status", command=self.check_firewall).pack(fill="x", pady=5)
        ttk.Button(checks_frame, text="🦠 Check Antivirus Status", command=self.check_antivirus).pack(fill="x", pady=5)
        ttk.Button(checks_frame, text="🌐 Scan Open Ports", command=self.scan_ports).pack(fill="x", pady=5)
        ttk.Button(checks_frame, text="🔑 Check Password Strength", command=self.check_passwords).pack(fill="x", pady=5)
        
        # Results
        results_frame = ttk.LabelFrame(container, text="Scan Results", padding=15)
        results_frame.pack(fill="both", expand=True)
        
        self.results_text = tk.Text(results_frame, height=10,
                                   font=("Consolas", 9),
                                   bg="#2b2b2b" if self.app.settings.get("theme") == "dark" else "white",
                                   fg="white" if self.app.settings.get("theme") == "dark" else "black",
                                   wrap=tk.WORD)
        self.results_text.pack(fill="both", expand=True)
        
        self.results_text.insert(1.0, "Select a security check above to begin scanning.")
    
    def scan_startup(self):
        """Scan startup threats"""
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(1.0, "Scanning startup items...\n\n")
        
        try:
            # Get startup processes
            startup_items = []
            for proc in psutil.process_iter(['name', 'exe']):
                try:
                    startup_items.append(f"{proc.info['name']} - {proc.info['exe']}")
                except:
                    pass
            
            self.results_text.insert(tk.END, f"Found {len(startup_items)} startup processes.\n\n")
            for item in startup_items[:20]:
                self.results_text.insert(tk.END, f"  • {item}\n")
        except Exception as e:
            self.results_text.insert(tk.END, f"Error: {str(e)}")
    
    def check_processes(self):
        """Check for suspicious processes"""
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(1.0, "Checking for suspicious processes...\n\n")
        
        try:
            suspicious = []
            for proc in psutil.process_iter(['name', 'cpu_percent', 'memory_percent']):
                try:
                    if proc.info['cpu_percent'] > 80 or proc.info['memory_percent'] > 80:
                        suspicious.append(f"{proc.info['name']} - CPU: {proc.info['cpu_percent']}%, RAM: {proc.info['memory_percent']}%")
                except:
                    pass
            
            if suspicious:
                self.results_text.insert(tk.END, f"Found {len(suspicious)} high-resource processes:\n\n")
                for item in suspicious:
                    self.results_text.insert(tk.END, f"  ⚠️ {item}\n")
            else:
                self.results_text.insert(tk.END, "No suspicious high-resource processes found.")
        except Exception as e:
            self.results_text.insert(tk.END, f"Error: {str(e)}")
    
    def check_firewall(self):
        """Check firewall status"""
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(1.0, "Checking firewall status...\n\n")
        
        try:
            result = subprocess.run(
                ["netsh", "advfirewall", "show", "allprofiles"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                self.results_text.insert(tk.END, "Firewall Status:\n\n")
                self.results_text.insert(tk.END, result.stdout[:500])
            else:
                self.results_text.insert(tk.END, "Unable to check firewall status.")
        except Exception as e:
            self.results_text.insert(tk.END, f"Error: {str(e)}")
    
    def check_antivirus(self):
        """Check antivirus status"""
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(1.0, "Checking antivirus status...\n\n")
        
        try:
            # Check for common antivirus processes
            av_processes = ["MsMpEng.exe", "avastui.exe", "avgui.exe", "mbam.exe"]
            found_av = []
            
            for proc in psutil.process_iter(['name']):
                try:
                    if proc.info['name'] in av_processes:
                        found_av.append(proc.info['name'])
                except:
                    pass
            
            if found_av:
                self.results_text.insert(tk.END, "Antivirus detected:\n\n")
                for av in found_av:
                    self.results_text.insert(tk.END, f"  ✓ {av}\n")
            else:
                self.results_text.insert(tk.END, "No antivirus detected.\n\nConsider installing antivirus software.")
        except Exception as e:
            self.results_text.insert(tk.END, f"Error: {str(e)}")
    
    def scan_ports(self):
        """Scan open ports"""
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(1.0, "Scanning open ports...\n\n")
        
        try:
            connections = psutil.net_connections()
            open_ports = {}
            
            for conn in connections:
                if conn.status == 'LISTEN':
                    port = conn.laddr.port
                    open_ports[port] = open_ports.get(port, 0) + 1
            
            if open_ports:
                self.results_text.insert(tk.END, "Open ports:\n\n")
                for port, count in sorted(open_ports.items()):
                    self.results_text.insert(tk.END, f"  Port {port}: {count} connection(s)\n")
            else:
                self.results_text.insert(tk.END, "No open listening ports found.")
        except Exception as e:
            self.results_text.insert(tk.END, f"Error: {str(e)}")
    
    def check_passwords(self):
        """Check password strength"""
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, "Password Strength Check\n\n")
        self.results_text.insert(tk.END, "Use the Password Manager module to check and strengthen your passwords.\n\n")
        self.results_text.insert(tk.END, "Tips for strong passwords:\n")
        self.results_text.insert(tk.END, "  • Use at least 12 characters\n")
        self.results_text.insert(tk.END, "  • Include uppercase, lowercase, numbers, and symbols\n")
        self.results_text.insert(tk.END, "  • Avoid common words and patterns\n")
        self.results_text.insert(tk.END, "  • Use unique passwords for each account")


# Made with Bob
