"""
Macro System Module
Keyboard shortcuts to run scripts or apps - configurable by user
Examples: Ctrl+Alt+1 → Clean + optimize RAM, Ctrl+Alt+2 → Launch gaming profile
"""

import tkinter as tk
from tkinter import ttk, messagebox
import json
from pathlib import Path


class MacroSystem(ttk.Frame):
    """Macro system module for keyboard shortcuts"""
    
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.macros = []
        self._setup_ui()
        self._load_macros()
    
    def _setup_ui(self):
        """Setup the macro system UI"""
        # Main container
        container = ttk.Frame(self, padding=20)
        container.pack(fill="both", expand=True)
        
        # Header
        header = ttk.Frame(container)
        header.pack(fill="x", pady=(0, 20))
        
        title = tk.Label(header, text="⌨️ Macro System", 
                       font=("Segoe UI", 24, "bold"),
                       bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                       fg="white" if self.app.settings.get("theme") == "dark" else "black")
        title.pack(side="left")
        
        # Back button
        ttk.Button(header, text="← Back", command=self.app.show_dashboard).pack(side="right")
        
        # Add macro button
        add_frame = ttk.LabelFrame(container, text="Create New Macro", padding=15)
        add_frame.pack(fill="x", pady=(0, 15))
        
        ttk.Button(add_frame, text="➕ Add Macro", command=self.add_macro).pack(fill="x", pady=5)
        
        # Macro list
        list_frame = ttk.LabelFrame(container, text="Saved Macros", padding=15)
        list_frame.pack(fill="both", expand=True)
        
        self.macro_list = tk.Listbox(list_frame, 
                                    font=("Consolas", 9),
                                    bg="#2b2b2b" if self.app.settings.get("theme") == "dark" else "white",
                                    fg="white" if self.app.settings.get("theme") == "dark" else "black")
        self.macro_list.pack(fill="both", expand=True)
        
        # Controls
        controls_frame = ttk.Frame(container)
        controls_frame.pack(fill="x", pady=10)
        
        ttk.Button(controls_frame, text="▶️ Test Macro", command=self.test_macro).pack(side="left", padx=5)
        ttk.Button(controls_frame, text="🗑️ Delete", command=self.delete_macro).pack(side="left", padx=5)
        ttk.Button(controls_frame, text="💾 Save All", command=self.save_macros).pack(side="left", padx=5)
    
    def _load_macros(self):
        """Load macros from file"""
        try:
            macros_file = Path("data") / "macros.json"
            if macros_file.exists():
                with open(macros_file, "r") as f:
                    self.macros = json.load(f)
                    self._update_macro_list()
        except Exception as e:
            print(f"Error loading macros: {e}")
    
    def _update_macro_list(self):
        """Update macro list display"""
        self.macro_list.delete(0, tk.END)
        for macro in self.macros:
            shortcut = macro.get("shortcut", "Unknown")
            action = macro.get("action", "Unknown")
            self.macro_list.insert(tk.END, f"{shortcut} → {action}")
    
    def add_macro(self):
        """Add a new macro"""
        dialog = tk.Toplevel(self.app.root)
        dialog.title("Add Macro")
        dialog.geometry("400x300")
        
        # Center the window
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f"{width}x{height}+{x}+{y}")
        
        bg = "#2b2b2b" if self.app.settings.get("theme") == "dark" else "white"
        fg = "white" if self.app.settings.get("theme") == "dark" else "black"
        
        tk.Label(dialog, text="Macro Name:", bg=bg, fg=fg).pack(pady=5)
        name_entry = ttk.Entry(dialog)
        name_entry.pack(fill="x", padx=10)
        
        tk.Label(dialog, text="Shortcut (e.g., Ctrl+Alt+1):", bg=bg, fg=fg).pack(pady=5)
        shortcut_entry = ttk.Entry(dialog)
        shortcut_entry.pack(fill="x", padx=10)
        
        tk.Label(dialog, text="Action/Script:", bg=bg, fg=fg).pack(pady=5)
        action_entry = ttk.Entry(dialog)
        action_entry.pack(fill="x", padx=10)
        
        def save():
            name = name_entry.get()
            shortcut = shortcut_entry.get()
            action = action_entry.get()
            
            if name and shortcut and action:
                self.macros.append({
                    "name": name,
                    "shortcut": shortcut,
                    "action": action
                })
                self._update_macro_list()
                dialog.destroy()
                messagebox.showinfo("Success", f"Macro '{name}' added!")
            else:
                messagebox.showerror("Error", "Please fill all fields")
        
        ttk.Button(dialog, text="Save", command=save).pack(pady=10)
    
    def test_macro(self):
        """Test selected macro"""
        selection = self.macro_list.curselection()
        if selection:
            index = selection[0]
            macro = self.macros[index]
            messagebox.showinfo("Test Macro", f"Would execute: {macro['action']}\n\n"
                               f"Shortcut: {macro['shortcut']}")
        else:
            messagebox.showwarning("Warning", "Please select a macro to test")
    
    def delete_macro(self):
        """Delete selected macro"""
        selection = self.macro_list.curselection()
        if selection:
            index = selection[0]
            del self.macros[index]
            self._update_macro_list()
            messagebox.showinfo("Deleted", "Macro deleted")
        else:
            messagebox.showwarning("Warning", "Please select a macro to delete")
    
    def save_macros(self):
        """Save macros to file"""
        try:
            macros_file = Path("data") / "macros.json"
            macros_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(macros_file, "w") as f:
                json.dump(self.macros, f, indent=2)
            
            messagebox.showinfo("Saved", "Macros saved successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save macros: {str(e)}")


# Made with Bob
