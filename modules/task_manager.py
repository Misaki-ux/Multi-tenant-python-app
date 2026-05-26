"""
Task Manager Module
Kanban-style task organizer with priorities and due dates
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING
import uuid
from datetime import datetime, date

if TYPE_CHECKING:
    from main import ToolkitApp


class TaskManager(ttk.Frame):
    """Task management with Kanban board"""
    
    STATUSES = ["To Do", "In Progress", "Done"]
    PRIORITIES = ["Low", "Medium", "High"]
    
    def __init__(self, parent, app: 'ToolkitApp'):
        """
        Initialize task manager
        
        Args:
            parent: Parent widget
            app: Main application instance
        """
        super().__init__(parent)
        self.app = app
        self.vault = app.vault
        
        # Load tasks
        self.tasks_data = self.vault.load_encrypted_file("tasks.json") if self.vault else {}
        if "tasks" not in self.tasks_data:
            self.tasks_data = {"tasks": []}
        
        self._create_widgets()
        # Schedule refresh after widget creation is complete
        self.after(100, self._refresh_board)
    
    def _create_widgets(self):
        """Create task manager widgets"""
        # Header
        header = ttk.Frame(self)
        header.pack(fill="x", padx=10, pady=10)
        
        back_btn = ttk.Button(header, text="← Back", command=self.app.show_dashboard, width=10)
        back_btn.pack(side="left")
        
        title_label = ttk.Label(header, text="✅ Task Manager", font=("Segoe UI", 16, "bold"))
        title_label.pack(side="left", padx=20)
        
        add_btn = ttk.Button(header, text="+ New Task", command=self._show_add_dialog, width=12)
        add_btn.pack(side="right")
        
        # Kanban board
        board_frame = ttk.Frame(self)
        board_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Create columns for each status
        self.columns = {}
        for i, status in enumerate(self.STATUSES):
            column = self._create_column(board_frame, status)
            column.grid(row=0, column=i, sticky="nsew", padx=5)
            board_frame.columnconfigure(i, weight=1)
        
        board_frame.rowconfigure(0, weight=1)
    
    def _create_column(self, parent, status: str) -> ttk.Frame:
        """Create a Kanban column"""
        column = ttk.Frame(parent, relief="raised", borderwidth=2)
        
        # Header
        header = ttk.Frame(column)
        header.pack(fill="x", padx=5, pady=5)
        
        # Status icon
        icons = {"To Do": "📋", "In Progress": "⚙️", "Done": "✅"}
        icon = icons.get(status, "")
        
        ttk.Label(header, text=f"{icon} {status}", font=("Segoe UI", 12, "bold")).pack()
        
        # Task count
        count_label = ttk.Label(header, text="0 tasks", font=("Segoe UI", 9), foreground="gray")
        count_label.pack()
        
        # Scrollable task list
        canvas = tk.Canvas(column, highlightthickness=0, width=300)
        scrollbar = ttk.Scrollbar(column, orient="vertical", command=canvas.yview)
        task_frame = ttk.Frame(canvas)
        
        canvas_window = canvas.create_window((0, 0), window=task_frame, anchor="nw", width=280)
        
        def on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
        
        def on_canvas_configure(event):
            canvas.itemconfig(canvas_window, width=event.width - 10)
        
        task_frame.bind("<Configure>", on_frame_configure)
        canvas.bind("<Configure>", on_canvas_configure)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        scrollbar.pack(side="right", fill="y")
        
        # Store references
        self.columns[status] = {
            "frame": column,
            "task_frame": task_frame,
            "count_label": count_label,
            "canvas": canvas
        }
        
        return column
    
    def _refresh_board(self):
        """Refresh Kanban board"""
        # Clear all columns
        for status, col in self.columns.items():
            for widget in col["task_frame"].winfo_children():
                widget.destroy()
        
        # Add tasks to columns
        for status in self.STATUSES:
            tasks = [t for t in self.tasks_data["tasks"] if t.get("status") == status]
            
            # Sort by priority and due date
            priority_order = {"High": 0, "Medium": 1, "Low": 2}
            tasks.sort(key=lambda t: (
                priority_order.get(t.get("priority", "Medium"), 1),
                t.get("due_date", "9999-12-31")
            ))
            
            for task in tasks:
                self._create_task_card(self.columns[status]["task_frame"], task)
            
            # Update count
            self.columns[status]["count_label"].config(text=f"{len(tasks)} task(s)")
    
    def _create_task_card(self, parent, task: dict):
        """Create a task card widget"""
        card = ttk.Frame(parent, relief="raised", borderwidth=1)
        card.pack(fill="x", padx=5, pady=5)
        
        card_inner = ttk.Frame(card, padding=10)
        card_inner.pack(fill="both", expand=True)
        
        # Priority indicator
        priority = task.get("priority", "Medium")
        priority_colors = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}
        priority_icon = priority_colors.get(priority, "⚪")
        
        # Title with priority
        title_frame = ttk.Frame(card_inner)
        title_frame.pack(fill="x")
        
        ttk.Label(
            title_frame,
            text=f"{priority_icon} {task.get('title', 'Untitled')}",
            font=("Segoe UI", 10, "bold"),
            wraplength=200
        ).pack(side="left", fill="x", expand=True)
        
        # Description
        desc = task.get("description", "")
        if desc:
            desc_label = ttk.Label(
                card_inner,
                text=desc[:100] + ("..." if len(desc) > 100 else ""),
                font=("Segoe UI", 9),
                wraplength=200,
                foreground="gray"
            )
            desc_label.pack(anchor="w", pady=(5, 0))
        
        # Due date
        due_date = task.get("due_date")
        if due_date:
            try:
                due = datetime.fromisoformat(due_date).date()
                today = date.today()
                days_left = (due - today).days
                
                if days_left < 0:
                    due_text = f"⚠️ Overdue by {abs(days_left)} day(s)"
                    due_color = "red"
                elif days_left == 0:
                    due_text = "📅 Due today"
                    due_color = "orange"
                elif days_left <= 3:
                    due_text = f"📅 Due in {days_left} day(s)"
                    due_color = "orange"
                else:
                    due_text = f"📅 Due: {due.strftime('%Y-%m-%d')}"
                    due_color = "gray"
                
                ttk.Label(
                    card_inner,
                    text=due_text,
                    font=("Segoe UI", 8),
                    foreground=due_color
                ).pack(anchor="w", pady=(5, 0))
            except:
                pass
        
        # Buttons
        btn_frame = ttk.Frame(card_inner)
        btn_frame.pack(fill="x", pady=(10, 0))
        
        ttk.Button(
            btn_frame,
            text="✏️",
            width=3,
            command=lambda t=task: self._edit_task(t)
        ).pack(side="left", padx=2)
        
        ttk.Button(
            btn_frame,
            text="🗑️",
            width=3,
            command=lambda t=task: self._delete_task(t)
        ).pack(side="left", padx=2)
        
        # Status change buttons
        current_status = task.get("status")
        if current_status != "Done":
            next_status = "In Progress" if current_status == "To Do" else "Done"
            ttk.Button(
                btn_frame,
                text="→",
                width=3,
                command=lambda t=task, s=next_status: self._change_status(t, s)
            ).pack(side="left", padx=2)
        
        if current_status != "To Do":
            prev_status = "To Do" if current_status == "In Progress" else "In Progress"
            ttk.Button(
                btn_frame,
                text="←",
                width=3,
                command=lambda t=task, s=prev_status: self._change_status(t, s)
            ).pack(side="left", padx=2)
    
    def _show_add_dialog(self):
        """Show add task dialog"""
        TaskDialog(self.app.root, self.app, None, self._on_task_saved)
    
    def _edit_task(self, task: dict):
        """Edit task"""
        TaskDialog(self.app.root, self.app, task, self._on_task_saved)
    
    def _delete_task(self, task: dict):
        """Delete task"""
        if not messagebox.askyesno("Confirm Delete", f"Delete task '{task.get('title')}'?"):
            return
        
        self.tasks_data["tasks"] = [t for t in self.tasks_data["tasks"] if t["id"] != task["id"]]
        
        if self.vault and self.vault.save_encrypted_file("tasks.json", self.tasks_data):
            self._refresh_board()
        else:
            messagebox.showerror("Error", "Failed to delete task")
    
    def _change_status(self, task: dict, new_status: str):
        """Change task status"""
        for t in self.tasks_data["tasks"]:
            if t["id"] == task["id"]:
                t["status"] = new_status
                t["modified"] = datetime.now().isoformat()
                break
        
        if self.vault and self.vault.save_encrypted_file("tasks.json", self.tasks_data):
            self._refresh_board()
        else:
            messagebox.showerror("Error", "Failed to update task")
    
    def _on_task_saved(self):
        """Callback when task is saved"""
        self._refresh_board()


class TaskDialog(tk.Toplevel):
    """Task add/edit dialog"""
    
    def __init__(self, parent, app: 'ToolkitApp', task: dict | None, callback):
        """
        Initialize task dialog
        
        Args:
            parent: Parent widget
            app: Main application instance
            task: Task to edit (None for new task)
            callback: Callback function after save
        """
        super().__init__(parent)
        self.app = app
        self.vault = app.vault
        self.task = task
        self.callback = callback
        
        self.title("Edit Task" if task else "New Task")
        self.geometry("500x450")
        self.resizable(False, False)
        
        self.transient(parent)
        self.grab_set()
        
        # Center the window
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")
        
        self._create_widgets()
        
        if task:
            self._load_task()
    
    def _create_widgets(self):
        """Create dialog widgets"""
        frame = ttk.Frame(self, padding=20)
        frame.pack(fill="both", expand=True)
        
        # Title
        ttk.Label(frame, text="Title*:").pack(anchor="w", pady=(0, 5))
        self.title_var = tk.StringVar()
        self.title_entry = ttk.Entry(frame, textvariable=self.title_var, font=("Segoe UI", 11))
        self.title_entry.pack(fill="x", pady=(0, 10))
        self.title_entry.focus()
        
        # Description
        ttk.Label(frame, text="Description:").pack(anchor="w", pady=(0, 5))
        self.desc_text = tk.Text(frame, height=6, wrap="word")
        self.desc_text.pack(fill="x", pady=(0, 10))
        
        # Priority
        ttk.Label(frame, text="Priority:").pack(anchor="w", pady=(0, 5))
        self.priority_var = tk.StringVar(value="Medium")
        priority_frame = ttk.Frame(frame)
        priority_frame.pack(fill="x", pady=(0, 10))
        
        for priority in TaskManager.PRIORITIES:
            ttk.Radiobutton(
                priority_frame,
                text=priority,
                variable=self.priority_var,
                value=priority
            ).pack(side="left", padx=5)
        
        # Status
        ttk.Label(frame, text="Status:").pack(anchor="w", pady=(0, 5))
        self.status_var = tk.StringVar(value="To Do")
        status_frame = ttk.Frame(frame)
        status_frame.pack(fill="x", pady=(0, 10))
        
        for status in TaskManager.STATUSES:
            ttk.Radiobutton(
                status_frame,
                text=status,
                variable=self.status_var,
                value=status
            ).pack(side="left", padx=5)
        
        # Due date
        ttk.Label(frame, text="Due Date (YYYY-MM-DD):").pack(anchor="w", pady=(0, 5))
        self.due_date_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.due_date_var).pack(fill="x", pady=(0, 10))
        
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=20)
        
        ttk.Button(btn_frame, text="💾 Save", command=self._save, width=15).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy, width=15).pack(side="left", padx=5)
    
    def _load_task(self):
        """Load task data into form"""
        if not self.task:
            return
        
        self.title_var.set(self.task.get("title", ""))
        
        desc = self.task.get("description", "")
        self.desc_text.insert("1.0", desc)
        
        self.priority_var.set(self.task.get("priority", "Medium"))
        self.status_var.set(self.task.get("status", "To Do"))
        self.due_date_var.set(self.task.get("due_date", ""))
    
    def _save(self):
        """Save task"""
        title = self.title_var.get().strip()
        
        if not title:
            messagebox.showwarning("Required", "Title is required")
            return
        
        description = self.desc_text.get("1.0", tk.END).strip()
        priority = self.priority_var.get()
        status = self.status_var.get()
        due_date = self.due_date_var.get().strip()
        
        # Validate due date
        if due_date:
            try:
                datetime.fromisoformat(due_date)
            except ValueError:
                messagebox.showerror("Invalid Date", "Due date must be in YYYY-MM-DD format")
                return
        
        # Load current tasks
        tasks_data = self.vault.load_encrypted_file("tasks.json") if self.vault else {}
        if "tasks" not in tasks_data:
            tasks_data = {"tasks": []}
        
        if self.task:
            # Update existing
            for t in tasks_data["tasks"]:
                if t["id"] == self.task["id"]:
                    t["title"] = title
                    t["description"] = description
                    t["priority"] = priority
                    t["status"] = status
                    t["due_date"] = due_date
                    t["modified"] = datetime.now().isoformat()
                    break
        else:
            # Create new
            task = {
                "id": str(uuid.uuid4()),
                "title": title,
                "description": description,
                "priority": priority,
                "status": status,
                "due_date": due_date,
                "created": datetime.now().isoformat(),
                "modified": datetime.now().isoformat()
            }
            tasks_data["tasks"].append(task)
        
        # Save
        if self.vault and self.vault.save_encrypted_file("tasks.json", tasks_data):
            messagebox.showinfo("Success", "Task saved successfully")
            self.callback()
            self.destroy()
        else:
            messagebox.showerror("Error", "Failed to save task")

# Made with Bob
