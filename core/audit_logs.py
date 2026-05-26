"""
Audit Logs System
Tracks important events: login, exports, deletions, script execution, vault access
"""

import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime


class AuditLog:
    """Represents a single audit log entry"""
    
    # Event types
    EVENT_TYPES = {
        "login": "User Login",
        "logout": "User Logout",
        "export": "Data Export",
        "delete": "Data Deletion",
        "script_execute": "Script Execution",
        "vault_access": "Vault Access",
        "role_change": "Role Change",
        "profile_change": "Profile Change",
        "permission_denied": "Permission Denied",
        "file_shred": "File Shredding",
        "settings_change": "Settings Change"
    }
    
    def __init__(self, event_type: str, username: str, details: Dict = None, 
                 ip_address: str = "localhost", success: bool = True):
        self.timestamp = datetime.now().isoformat()
        self.event_type = event_type
        self.event_name = self.EVENT_TYPES.get(event_type, event_type)
        self.username = username
        self.details = details or {}
        self.ip_address = ip_address
        self.success = success
    
    def to_dict(self) -> Dict:
        """Convert log entry to dictionary"""
        return {
            "timestamp": self.timestamp,
            "event_type": self.event_type,
            "event_name": self.event_name,
            "username": self.username,
            "details": self.details,
            "ip_address": self.ip_address,
            "success": self.success
        }


class AuditLogManager:
    """Manages audit logs for the application"""
    
    def __init__(self):
        self.logs_dir = Path("data") / "audit_logs"
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        
        # Current log file (monthly rotation)
        current_month = datetime.now().strftime("%Y-%m")
        self.current_log_file = self.logs_dir / f"audit_{current_month}.json"
        
        self._ensure_log_file()
    
    def _ensure_log_file(self):
        """Ensure current log file exists"""
        if not self.current_log_file.exists():
            self.current_log_file.write_text(json.dumps({"logs": []}, indent=2))
    
    def _load_logs(self) -> Dict:
        """Load logs from current file"""
        try:
            return json.loads(self.current_log_file.read_text())
        except Exception:
            return {"logs": []}
    
    def _save_logs(self, data: Dict) -> bool:
        """Save logs to current file"""
        try:
            self.current_log_file.write_text(json.dumps(data, indent=2))
            return True
        except Exception as e:
            print(f"Error saving audit logs: {e}")
            return False
    
    def log_event(self, event_type: str, username: str, details: Dict = None,
                  ip_address: str = "localhost", success: bool = True) -> bool:
        """
        Log an audit event
        
        Args:
            event_type: Type of event (login, export, delete, etc.)
            username: Username performing the action
            details: Additional event details
            ip_address: IP address of the user
            success: Whether the action was successful
            
        Returns:
            True if logged successfully
        """
        # Validate event type
        if event_type not in AuditLog.EVENT_TYPES:
            print(f"Warning: Unknown event type: {event_type}")
        
        # Create log entry
        log_entry = AuditLog(event_type, username, details, ip_address, success)
        
        # Load existing logs
        data = self._load_logs()
        
        # Add new log
        data["logs"].append(log_entry.to_dict())
        
        # Save
        return self._save_logs(data)
    
    def get_logs(self, username: str = None, event_type: str = None,
                 start_date: str = None, end_date: str = None,
                 limit: int = 100) -> List[Dict]:
        """
        Retrieve audit logs with optional filters
        
        Args:
            username: Filter by username
            event_type: Filter by event type
            start_date: Filter by start date (ISO format)
            end_date: Filter by end date (ISO format)
            limit: Maximum number of logs to return
            
        Returns:
            List of log entries
        """
        data = self._load_logs()
        logs = data.get("logs", [])
        
        # Apply filters
        filtered_logs = []
        
        for log in logs:
            # Username filter
            if username and log.get("username") != username:
                continue
            
            # Event type filter
            if event_type and log.get("event_type") != event_type:
                continue
            
            # Date range filter
            if start_date and log.get("timestamp", "") < start_date:
                continue
            
            if end_date and log.get("timestamp", "") > end_date:
                continue
            
            filtered_logs.append(log)
        
        # Sort by timestamp (newest first)
        filtered_logs.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        
        # Apply limit
        return filtered_logs[:limit]
    
    def get_logs_by_user(self, username: str, limit: int = 50) -> List[Dict]:
        """
        Get all logs for a specific user
        
        Args:
            username: Username to filter by
            limit: Maximum number of logs to return
            
        Returns:
            List of log entries for the user
        """
        return self.get_logs(username=username, limit=limit)
    
    def get_failed_logins(self, limit: int = 50) -> List[Dict]:
        """
        Get failed login attempts
        
        Args:
            limit: Maximum number of logs to return
            
        Returns:
            List of failed login attempts
        """
        return self.get_logs(event_type="login", success=False, limit=limit)
    
    def get_security_events(self, limit: int = 100) -> List[Dict]:
        """
        Get security-related events (failed logins, permission denied, etc.)
        
        Args:
            limit: Maximum number of logs to return
            
        Returns:
            List of security events
        """
        security_events = []
        
        for log in self.get_logs(limit=limit * 2):
            event_type = log.get("event_type", "")
            
            # Security-related events
            if event_type in ["login", "permission_denied", "role_change"]:
                if not log.get("success", True) or event_type in ["permission_denied", "role_change"]:
                    security_events.append(log)
        
        return security_events[:limit]
    
    def export_logs(self, export_path: str, username: str = None,
                    event_type: str = None, start_date: str = None,
                    end_date: str = None) -> tuple:
        """
        Export audit logs to a file
        
        Args:
            export_path: Path to export file
            username: Filter by username
            event_type: Filter by event type
            start_date: Filter by start date
            end_date: Filter by end date
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            logs = self.get_logs(username, event_type, start_date, end_date, limit=10000)
            
            export_file = Path(export_path)
            export_file.parent.mkdir(parents=True, exist_ok=True)
            
            export_data = {
                "export_date": datetime.now().isoformat(),
                "filters": {
                    "username": username,
                    "event_type": event_type,
                    "start_date": start_date,
                    "end_date": end_date
                },
                "total_logs": len(logs),
                "logs": logs
            }
            
            with open(export_file, 'w') as f:
                json.dump(export_data, f, indent=2)
            
            return True, f"Exported {len(logs)} log entries to {export_path}"
        except Exception as e:
            return False, f"Failed to export logs: {str(e)}"
    
    def clear_old_logs(self, months_to_keep: int = 12) -> tuple:
        """
        Clear audit logs older than specified months
        
        Args:
            months_to_keep: Number of months of logs to keep
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            cutoff_date = datetime.now().replace(day=1)
            
            # Go back months_to_keep months
            for _ in range(months_to_keep):
                if cutoff_date.month == 1:
                    cutoff_date = cutoff_date.replace(year=cutoff_date.year - 1, month=12)
                else:
                    cutoff_date = cutoff_date.replace(month=cutoff_date.month - 1)
            
            cutoff_iso = cutoff_date.isoformat()
            
            deleted_count = 0
            
            # Delete old log files
            for log_file in self.logs_dir.glob("audit_*.json"):
                if log_file != self.current_log_file:
                    # Extract month from filename
                    file_month = log_file.stem.split("_")[1]
                    
                    # Compare with cutoff
                    if file_month < cutoff_date.strftime("%Y-%m"):
                        log_file.unlink()
                        deleted_count += 1
            
            return True, f"Cleared {deleted_count} old log files (older than {months_to_keep} months)"
        except Exception as e:
            return False, f"Failed to clear old logs: {str(e)}"
    
    def get_statistics(self) -> Dict:
        """
        Get audit log statistics
        
        Returns:
            Dictionary with log statistics
        """
        logs = self.get_logs(limit=10000)
        
        stats = {
            "total_logs": len(logs),
            "by_event_type": {},
            "by_user": {},
            "failed_events": 0,
            "successful_events": 0
        }
        
        for log in logs:
            # Count by event type
            event_type = log.get("event_type", "unknown")
            stats["by_event_type"][event_type] = stats["by_event_type"].get(event_type, 0) + 1
            
            # Count by user
            username = log.get("username", "unknown")
            stats["by_user"][username] = stats["by_user"].get(username, 0) + 1
            
            # Count success/failure
            if log.get("success", True):
                stats["successful_events"] += 1
            else:
                stats["failed_events"] += 1
        
        return stats


# Made with Bob
