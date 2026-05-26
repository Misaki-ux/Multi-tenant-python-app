"""
Audit Logs Viewer Module
Allows users to view and filter audit logs
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime
from core.audit_logs import AuditLogManager


class AuditViewer(ttk.Frame):
    """Audit logs viewer UI"""
    
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.audit_logger = AuditLogManager()
        
        self._setup_ui()
        self._load_logs()
    
    def _setup_ui(self):
        """Setup the audit viewer UI"""
        # Main container
        container = ttk.Frame(self, padding=20)
        container.pack(fill="both", expand=True)
        
        # Header
        header = ttk.Frame(container)
        header.pack(fill="x", pady=(0, 20))
        
        title = tk.Label(header, text="📋 Audit Logs", 
                       font=("Segoe UI", 24, "bold"),
                       bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                       fg="white" if self.app.settings.get("theme") == "dark" else "black")
        title.pack(side="left")
        
        # Back button
        back_btn = ttk.Button(header, text="← Back", command=self.app.show_dashboard)
        back_btn.pack(side="right")
        
        # Filters
        filter_frame = ttk.LabelFrame(container, text="Filters", padding=15)
        filter_frame.pack(fill="x", pady=(0, 15))
        
        # Username filter
        user_frame = ttk.Frame(filter_frame)
        user_frame.pack(fill="x", pady=5)
        
        tk.Label(user_frame, text="Username:",
                bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                fg="white" if self.app.settings.get("theme") == "dark" else "black").pack(side="left", padx=(0, 5))
        
        self.username_var = tk.StringVar()
        ttk.Entry(user_frame, textvariable=self.username_var, width=20).pack(side="left", padx=5)
        
        # Event type filter
        event_frame = ttk.Frame(filter_frame)
        event_frame.pack(fill="x", pady=5)
        
        tk.Label(event_frame, text="Event Type:",
                bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                fg="white" if self.app.settings.get("theme") == "dark" else "black").pack(side="left", padx=(0, 5))
        
        self.event_type_var = tk.StringVar(value="All")
        event_types = ["All"] + list(AuditLogManager.EVENT_TYPES.keys())
        ttk.OptionMenu(event_frame, self.event_type_var, "All", *event_types).pack(side="left", padx=5)
        
        # Date range
        date_frame = ttk.Frame(filter_frame)
        date_frame.pack(fill="x", pady=5)
        
        tk.Label(date_frame, text="From:",
                bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                fg="white" if self.app.settings.get("theme") == "dark" else "black").pack(side="left", padx=(0, 5))
        
        self.start_date_var = tk.StringVar()
        ttk.Entry(date_frame, textvariable=self.start_date_var, width=15).pack(side="left", padx=5)
        
        tk.Label(date_frame, text="To:",
                bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                fg="white" if self.app.settings.get("theme") == "dark" else "black").pack(side="left", padx=(10, 5))
        
        self.end_date_var = tk.StringVar()
        ttk.Entry(date_frame, textvariable=self.end_date_var, width=15).pack(side="left", padx=5)
        
        # Filter buttons
        btn_frame = ttk.Frame(filter_frame)
        btn_frame.pack(fill="x", pady=10)
        
        ttk.Button(btn_frame, text="🔍 Apply Filters", 
                 command=self.apply_filters).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="🔄 Reset", 
                 command=self.reset_filters).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="📤 Export", 
                 command=self.export_logs).pack(side="left", padx=5)
        
        # Statistics
        stats_frame = ttk.LabelFrame(container, text="Statistics", padding=15)
        stats_frame.pack(fill="x", pady=(0, 15))
        
        self.stats_label = tk.Label(stats_frame, text="Loading statistics...",
                                   font=("Segoe UI", 9),
                                   bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                                   fg="white" if self.app.settings.get("theme") == "dark" else "black")
        self.stats_label.pack(side="left")
        
        # Logs list
        list_frame = ttk.LabelFrame(container, text="Audit Logs", padding=15)
        list_frame.pack(fill="both", expand=True)
        
        # Treeview for logs
        columns = ("timestamp", "event", "username", "success")
        self.logs_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        
        self.logs_tree.heading("timestamp", text="Timestamp")
        self.logs_tree.heading("event", text="Event")
        self.logs_tree.heading("username", text="Username")
        self.logs_tree.heading("success", text="Success")
        
        self.logs_tree.column("timestamp", width=180)
        self.logs_tree.column("event", width=200)
        self.logs_tree.column("username", width=150)
        self.logs_tree.column("success", width=80)
        
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.logs_tree.yview)
        self.logs_tree.configure(yscrollcommand=scrollbar.set)
        
        self.logs_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Log details
        details_frame = ttk.LabelFrame(container, text="Log Details", padding=15)
        details_frame.pack(fill="both", expand=True, pady=(15, 0))
        
        self.details_text = tk.Text(details_frame, height=6, 
                                   font=("Consolas", 9),
                                   bg="#2b2b2b" if self.app.settings.get("theme") == "dark" else "white",
                                   fg="white" if self.app.settings.get("theme") == "dark" else "black",
                                   wrap=tk.WORD)
        self.details_text.pack(fill="both", expand=True)
        
        # Bind selection
        self.logs_tree.bind("<<TreeviewSelect>>", self.on_log_select)
    
    def _load_logs(self):
        """Load logs based on current filters"""
        username = self.username_var.get() or None
        event_type = self.event_type_var.get()
        if event_type == "All":
            event_type = None
        
        start_date = self.start_date_var.get() or None
        end_date = self.end_date_var.get() or None
        
        logs = self.audit_logger.get_logs(
            username=username,
            event_type=event_type,
            start_date=start_date,
            end_date=end_date,
            limit=500
        )
        
        # Clear current list
        for item in self.logs_tree.get_children():
            self.logs_tree.delete(item)
        
        # Add logs to treeview
        for log in logs:
            timestamp = log.get("timestamp", "")[:19]
            event_name = log.get("event_name", log.get("event_type", ""))
            username = log.get("username", "")
            success = "✓" if log.get("success", True) else "✗"
            
            self.logs_tree.insert("", "end", values=(timestamp, event_name, username, success))
        
        # Update statistics
        self._update_statistics()
    
    def _update_statistics(self):
        """Update statistics display"""
        stats = self.audit_logger.get_statistics()
        
        stats_text = f"Total Logs: {stats['total_logs']} | " \
                    f"Successful: {stats['successful_events']} | " \
                    f"Failed: {stats['failed_events']} | " \
                    f"Unique Users: {len(stats['by_user'])}"
        
        self.stats_label.config(text=stats_text)
    
    def apply_filters(self):
        """Apply filters and reload logs"""
        self._load_logs()
    
    def reset_filters(self):
        """Reset all filters"""
        self.username_var.set("")
        self.event_type_var.set("All")
        self.start_date_var.set("")
        self.end_date_var.set("")
        self._load_logs()
    
    def on_log_select(self, event):
        """Handle log selection"""
        selection = self.logs_tree.selection()
        
        if not selection:
            return
        
        item = selection[0]
        values = self.logs_tree.item(item, "values")
        
        # Get full log details
        username = self.username_var.get() or None
        event_type = self.event_type_var.get()
        if event_type == "All":
            event_type = None
        
        logs = self.audit_logger.get_logs(
            username=username,
            event_type=event_type,
            limit=500
        )
        
        # Find the selected log
        timestamp = values[0]
        for log in logs:
            if log.get("timestamp", "").startswith(timestamp):
                details = f"""Timestamp: {log.get('timestamp', '')}
Event Type: {log.get('event_type', '')}
Event Name: {log.get('event_name', '')}
Username: {log.get('username', '')}
IP Address: {log.get('ip_address', '')}
Success: {log.get('success', True)}

Details:
{json.dumps(log.get('details', {}), indent=2)}
"""
                self.details_text.delete(1.0, tk.END)
                self.details_text.insert(1.0, details)
                break
    
    def export_logs(self):
        """Export filtered logs to file"""
        username = self.username_var.get() or None
        event_type = self.event_type_var.get()
        if event_type == "All":
            event_type = None
        
        start_date = self.start_date_var.get() or None
        end_date = self.end_date_var.get() or None
        
        # Ask for export location
        export_path = filedialog.asksaveasfilename(
            title="Export Audit Logs",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialfile=f"audit_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )
        
        if not export_path:
            return
        
        # Export logs
        success, message = self.audit_logger.export_logs(
            export_path,
            username=username,
            event_type=event_type,
            start_date=start_date,
            end_date=end_date
        )
        
        if success:
            messagebox.showinfo("Success", message)
        else:
            messagebox.showerror("Error", message)


import json

# Made with Bob
