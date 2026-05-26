"""
Dev Toolbox Module
Developer tools: JSON formatter, regex tester, JWT decoder, Base64 tools, API tester, webhook inspector, SQL formatter, Docker panel, SSH manager
"""

import tkinter as tk
from tkinter import ttk, messagebox
import json
import base64
import re


class DevToolbox(ttk.Frame):
    """Developer toolbox module"""
    
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the dev toolbox UI"""
        # Main container
        container = ttk.Frame(self, padding=20)
        container.pack(fill="both", expand=True)
        
        # Header
        header = ttk.Frame(container)
        header.pack(fill="x", pady=(0, 20))
        
        title = tk.Label(header, text="🧰 Dev Toolbox", 
                       font=("Segoe UI", 24, "bold"),
                       bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                       fg="white" if self.app.settings.get("theme") == "dark" else "black")
        title.pack(side="left")
        
        # Back button
        ttk.Button(header, text="← Back", command=self.app.show_dashboard).pack(side="right")
        
        # Tool selection
        tools_frame = ttk.LabelFrame(container, text="Developer Tools", padding=15)
        tools_frame.pack(fill="x", pady=(0, 15))
        
        ttk.Button(tools_frame, text="📋 JSON Formatter", command=self.open_json_formatter).pack(fill="x", pady=5)
        ttk.Button(tools_frame, text="🔍 Regex Tester", command=self.open_regex_tester).pack(fill="x", pady=5)
        ttk.Button(tools_frame, text="🔑 Base64 Tools", command=self.open_base64_tools).pack(fill="x", pady=5)
        ttk.Button(tools_frame, text="🌐 API Tester", command=self.open_api_tester).pack(fill="x", pady=5)
        
        # Tool area
        self.tool_frame = ttk.LabelFrame(container, text="Tool Area", padding=15)
        self.tool_frame.pack(fill="both", expand=True)
        
        self.tool_label = tk.Label(self.tool_frame, text="Select a tool above to begin",
                                  font=("Segoe UI", 12),
                                  bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                                  fg="white" if self.app.settings.get("theme") == "dark" else "black")
        self.tool_label.pack(expand=True)
    
    def open_json_formatter(self):
        """Open JSON formatter tool"""
        self._clear_tool_frame()
        
        # Input
        input_label = tk.Label(self.tool_frame, text="Input JSON:",
                              bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                              fg="white" if self.app.settings.get("theme") == "dark" else "black")
        input_label.pack(anchor="w")
        
        self.json_input = tk.Text(self.tool_frame, height=8,
                                 font=("Consolas", 9),
                                 bg="#2b2b2b" if self.app.settings.get("theme") == "dark" else "white",
                                 fg="white" if self.app.settings.get("theme") == "dark" else "black")
        self.json_input.pack(fill="x", pady=5)
        
        # Buttons
        btn_frame = tk.Frame(self.tool_frame, bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0")
        btn_frame.pack(fill="x", pady=5)
        
        ttk.Button(btn_frame, text="Format", command=self.format_json).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Minify", command=self.minify_json).pack(side="left", padx=5)
        
        # Output
        output_label = tk.Label(self.tool_frame, text="Output:",
                               bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                               fg="white" if self.app.settings.get("theme") == "dark" else "black")
        output_label.pack(anchor="w", pady=(10, 0))
        
        self.json_output = tk.Text(self.tool_frame, height=8,
                                  font=("Consolas", 9),
                                  bg="#2b2b2b" if self.app.settings.get("theme") == "dark" else "white",
                                  fg="white" if self.app.settings.get("theme") == "dark" else "black")
        self.json_output.pack(fill="both", expand=True)
    
    def format_json(self):
        """Format JSON"""
        try:
            input_text = self.json_input.get(1.0, tk.END).strip()
            data = json.loads(input_text)
            formatted = json.dumps(data, indent=2)
            self.json_output.delete(1.0, tk.END)
            self.json_output.insert(1.0, formatted)
        except Exception as e:
            messagebox.showerror("Error", f"Invalid JSON: {str(e)}")
    
    def minify_json(self):
        """Minify JSON"""
        try:
            input_text = self.json_input.get(1.0, tk.END).strip()
            data = json.loads(input_text)
            minified = json.dumps(data, separators=(',', ':'))
            self.json_output.delete(1.0, tk.END)
            self.json_output.insert(1.0, minified)
        except Exception as e:
            messagebox.showerror("Error", f"Invalid JSON: {str(e)}")
    
    def open_regex_tester(self):
        """Open regex tester tool"""
        self._clear_tool_frame()
        
        # Pattern input
        pattern_label = tk.Label(self.tool_frame, text="Regex Pattern:",
                                bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                                fg="white" if self.app.settings.get("theme") == "dark" else "black")
        pattern_label.pack(anchor="w")
        
        self.regex_pattern = ttk.Entry(self.tool_frame)
        self.regex_pattern.pack(fill="x", pady=5)
        
        # Test string
        test_label = tk.Label(self.tool_frame, text="Test String:",
                             bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                             fg="white" if self.app.settings.get("theme") == "dark" else "black")
        test_label.pack(anchor="w")
        
        self.regex_test = tk.Text(self.tool_frame, height=5,
                                 font=("Consolas", 9),
                                 bg="#2b2b2b" if self.app.settings.get("theme") == "dark" else "white",
                                 fg="white" if self.app.settings.get("theme") == "dark" else "black")
        self.regex_test.pack(fill="x", pady=5)
        
        # Test button
        ttk.Button(self.tool_frame, text="Test", command=self.test_regex).pack(pady=5)
        
        # Results
        self.regex_results = tk.Text(self.tool_frame, height=5,
                                    font=("Consolas", 9),
                                    bg="#2b2b2b" if self.app.settings.get("theme") == "dark" else "white",
                                    fg="white" if self.app.settings.get("theme") == "dark" else "black")
        self.regex_results.pack(fill="both", expand=True)
    
    def test_regex(self):
        """Test regex pattern"""
        try:
            pattern = self.regex_pattern.get()
            test_string = self.regex_test.get(1.0, tk.END)
            
            matches = re.finditer(pattern, test_string)
            results = []
            
            for match in matches:
                results.append(f"Match: '{match.group()}' at position {match.start()}-{match.end()}")
            
            if results:
                self.regex_results.delete(1.0, tk.END)
                self.regex_results.insert(1.0, "\n".join(results))
            else:
                self.regex_results.delete(1.0, tk.END)
                self.regex_results.insert(1.0, "No matches found")
        except Exception as e:
            messagebox.showerror("Error", f"Invalid regex: {str(e)}")
    
    def open_base64_tools(self):
        """Open Base64 tools"""
        self._clear_tool_frame()
        
        # Input
        input_label = tk.Label(self.tool_frame, text="Input Text:",
                              bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                              fg="white" if self.app.settings.get("theme") == "dark" else "black")
        input_label.pack(anchor="w")
        
        self.base64_input = tk.Text(self.tool_frame, height=5,
                                    font=("Consolas", 9),
                                    bg="#2b2b2b" if self.app.settings.get("theme") == "dark" else "white",
                                    fg="white" if self.app.settings.get("theme") == "dark" else "black")
        self.base64_input.pack(fill="x", pady=5)
        
        # Buttons
        btn_frame = tk.Frame(self.tool_frame, bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0")
        btn_frame.pack(fill="x", pady=5)
        
        ttk.Button(btn_frame, text="Encode", command=self.encode_base64).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Decode", command=self.decode_base64).pack(side="left", padx=5)
        
        # Output
        output_label = tk.Label(self.tool_frame, text="Output:",
                               bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                               fg="white" if self.app.settings.get("theme") == "dark" else "black")
        output_label.pack(anchor="w", pady=(10, 0))
        
        self.base64_output = tk.Text(self.tool_frame, height=5,
                                     font=("Consolas", 9),
                                     bg="#2b2b2b" if self.app.settings.get("theme") == "dark" else "white",
                                     fg="white" if self.app.settings.get("theme") == "dark" else "black")
        self.base64_output.pack(fill="both", expand=True)
    
    def encode_base64(self):
        """Encode to Base64"""
        try:
            input_text = self.base64_input.get(1.0, tk.END).strip()
            encoded = base64.b64encode(input_text.encode()).decode()
            self.base64_output.delete(1.0, tk.END)
            self.base64_output.insert(1.0, encoded)
        except Exception as e:
            messagebox.showerror("Error", f"Encoding failed: {str(e)}")
    
    def decode_base64(self):
        """Decode from Base64"""
        try:
            input_text = self.base64_input.get(1.0, tk.END).strip()
            decoded = base64.b64decode(input_text).decode()
            self.base64_output.delete(1.0, tk.END)
            self.base64_output.insert(1.0, decoded)
        except Exception as e:
            messagebox.showerror("Error", f"Decoding failed: {str(e)}")
    
    def open_api_tester(self):
        """Open API tester tool"""
        self._clear_tool_frame()
        
        tk.Label(self.tool_frame, text="API Tester - Coming Soon",
                font=("Segoe UI", 12),
                bg="#212121" if self.app.settings.get("theme") == "dark" else "#f0f0f0",
                fg="white" if self.app.settings.get("theme") == "dark" else "black").pack(expand=True)
    
    def _clear_tool_frame(self):
        """Clear tool frame"""
        for widget in self.tool_frame.winfo_children():
            widget.destroy()


# Made with Bob
