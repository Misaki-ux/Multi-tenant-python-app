"""
Universal Converter Module
Unit, currency, color, and base number converter
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import TYPE_CHECKING
import math
from PIL import Image
import os

if TYPE_CHECKING:
    from main import ToolkitApp

from core.settings import CURRENCY_RATES, UNIT_CONVERSIONS


class UniversalConverter(ttk.Frame):
    """Universal converter for multiple types"""
    
    def __init__(self, parent, app: 'ToolkitApp'):
        """
        Initialize converter
        
        Args:
            parent: Parent widget
            app: Main application instance
        """
        super().__init__(parent)
        self.app = app
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create converter widgets"""
        # Header
        header = ttk.Frame(self)
        header.pack(fill="x", padx=10, pady=10)
        
        back_btn = ttk.Button(header, text="← Back", command=self.app.show_dashboard, width=10)
        back_btn.pack(side="left")
        
        title_label = ttk.Label(header, text="🔄 Universal Converter", font=("Segoe UI", 16, "bold"))
        title_label.pack(side="left", padx=20)
        
        # Notebook for different converter types
        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Unit converter tab
        unit_frame = ttk.Frame(notebook, padding=20)
        notebook.add(unit_frame, text="📏 Unit Converter")
        self._create_unit_converter(unit_frame)
        
        # Currency converter tab
        currency_frame = ttk.Frame(notebook, padding=20)
        notebook.add(currency_frame, text="💱 Currency")
        self._create_currency_converter(currency_frame)
        
        # Color converter tab
        color_frame = ttk.Frame(notebook, padding=20)
        notebook.add(color_frame, text="🎨 Color")
        self._create_color_converter(color_frame)
        
        # Base converter tab
        base_frame = ttk.Frame(notebook, padding=20)
        notebook.add(base_frame, text="🔢 Number Base")
        self._create_base_converter(base_frame)

        # Image converter tab
        image_frame = ttk.Frame(notebook, padding=20)
        notebook.add(image_frame, text="🖼️ Image Converter")
        self._create_image_converter(image_frame)
    
    def _create_unit_converter(self, parent):
        """Create unit converter interface"""
        # Category selection
        category_frame = ttk.Frame(parent)
        category_frame.pack(fill="x", pady=(0, 20))
        
        ttk.Label(category_frame, text="Category:", font=("Segoe UI", 11, "bold")).pack(side="left", padx=(0, 10))
        
        self.unit_category_var = tk.StringVar(value="length")
        categories = [
            ("Length", "length"),
            ("Weight", "weight"),
            ("Temperature", "temperature"),
            ("Area", "area"),
            ("Volume", "volume"),
            ("Speed", "speed"),
            ("Data Size", "data")
        ]
        
        for label, value in categories:
            ttk.Radiobutton(
                category_frame,
                text=label,
                variable=self.unit_category_var,
                value=value,
                command=self._update_unit_options
            ).pack(side="left", padx=5)
        
        # Conversion frame
        convert_frame = ttk.Frame(parent)
        convert_frame.pack(fill="both", expand=True)
        
        # From section
        from_frame = ttk.LabelFrame(convert_frame, text="From", padding=15)
        from_frame.pack(fill="x", pady=10)
        
        self.unit_from_var = tk.StringVar()
        self.unit_from_value = tk.StringVar(value="1")
        
        ttk.Label(from_frame, text="Value:").pack(anchor="w")
        ttk.Entry(from_frame, textvariable=self.unit_from_value, font=("Segoe UI", 12)).pack(fill="x", pady=5)
        
        ttk.Label(from_frame, text="Unit:").pack(anchor="w", pady=(10, 0))
        self.unit_from_combo = ttk.Combobox(from_frame, textvariable=self.unit_from_var, state="readonly")
        self.unit_from_combo.pack(fill="x", pady=5)
        
        # Convert button
        ttk.Button(convert_frame, text="⬇ Convert ⬇", command=self._convert_unit).pack(pady=10)
        
        # To section
        to_frame = ttk.LabelFrame(convert_frame, text="To", padding=15)
        to_frame.pack(fill="x", pady=10)
        
        self.unit_to_var = tk.StringVar()
        self.unit_to_value = tk.StringVar()
        
        ttk.Label(to_frame, text="Unit:").pack(anchor="w")
        self.unit_to_combo = ttk.Combobox(to_frame, textvariable=self.unit_to_var, state="readonly")
        self.unit_to_combo.pack(fill="x", pady=5)
        
        ttk.Label(to_frame, text="Result:").pack(anchor="w", pady=(10, 0))
        result_entry = ttk.Entry(to_frame, textvariable=self.unit_to_value, font=("Segoe UI", 12, "bold"), state="readonly")
        result_entry.pack(fill="x", pady=5)
        
        # Initialize
        self._update_unit_options()
    
    def _update_unit_options(self):
        """Update unit dropdown options based on category"""
        category = self.unit_category_var.get()
        units = list(UNIT_CONVERSIONS.get(category, {}).keys())
        
        # Format unit names
        formatted_units = [u.replace("_", " ").title() for u in units]
        
        self.unit_from_combo['values'] = formatted_units
        self.unit_to_combo['values'] = formatted_units
        
        if formatted_units:
            self.unit_from_combo.current(0)
            self.unit_to_combo.current(min(1, len(formatted_units) - 1))
    
    def _convert_unit(self):
        """Perform unit conversion"""
        try:
            value = float(self.unit_from_value.get())
            category = self.unit_category_var.get()
            from_unit = self.unit_from_var.get().lower().replace(" ", "_")
            to_unit = self.unit_to_var.get().lower().replace(" ", "_")
            
            if category == "temperature":
                result = self._convert_temperature(value, from_unit, to_unit)
            else:
                # Convert to base unit, then to target unit
                conversions = UNIT_CONVERSIONS[category]
                base_value = value * conversions[from_unit]
                result = base_value / conversions[to_unit]
            
            self.unit_to_value.set(f"{result:.6f}".rstrip('0').rstrip('.'))
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number")
        except Exception as e:
            messagebox.showerror("Error", f"Conversion failed: {str(e)}")
    
    def _convert_temperature(self, value: float, from_unit: str, to_unit: str) -> float:
        """Convert temperature between units"""
        # Convert to Celsius first
        if from_unit == "celsius":
            celsius = value
        elif from_unit == "fahrenheit":
            celsius = (value - 32) * 5/9
        elif from_unit == "kelvin":
            celsius = value - 273.15
        else:
            celsius = value
        
        # Convert from Celsius to target
        if to_unit == "celsius":
            return celsius
        elif to_unit == "fahrenheit":
            return celsius * 9/5 + 32
        elif to_unit == "kelvin":
            return celsius + 273.15
        else:
            return celsius
    
    def _create_currency_converter(self, parent):
        """Create currency converter interface"""
        ttk.Label(parent, text="Offline Currency Converter", font=("Segoe UI", 12, "bold")).pack(pady=(0, 10))
        ttk.Label(parent, text="(Using cached exchange rates)", font=("Segoe UI", 9), foreground="gray").pack(pady=(0, 20))
        
        # From section
        from_frame = ttk.LabelFrame(parent, text="From", padding=15)
        from_frame.pack(fill="x", pady=10)
        
        self.currency_from_var = tk.StringVar(value="USD")
        self.currency_from_value = tk.StringVar(value="100")
        
        ttk.Label(from_frame, text="Amount:").pack(anchor="w")
        ttk.Entry(from_frame, textvariable=self.currency_from_value, font=("Segoe UI", 12)).pack(fill="x", pady=5)
        
        ttk.Label(from_frame, text="Currency:").pack(anchor="w", pady=(10, 0))
        currency_from_combo = ttk.Combobox(from_frame, textvariable=self.currency_from_var, state="readonly")
        currency_from_combo['values'] = list(CURRENCY_RATES.keys())
        currency_from_combo.pack(fill="x", pady=5)
        
        # Convert button
        ttk.Button(parent, text="⬇ Convert ⬇", command=self._convert_currency).pack(pady=10)
        
        # To section
        to_frame = ttk.LabelFrame(parent, text="To", padding=15)
        to_frame.pack(fill="x", pady=10)
        
        self.currency_to_var = tk.StringVar(value="EUR")
        self.currency_to_value = tk.StringVar()
        
        ttk.Label(to_frame, text="Currency:").pack(anchor="w")
        currency_to_combo = ttk.Combobox(to_frame, textvariable=self.currency_to_var, state="readonly")
        currency_to_combo['values'] = list(CURRENCY_RATES.keys())
        currency_to_combo.pack(fill="x", pady=5)
        
        ttk.Label(to_frame, text="Result:").pack(anchor="w", pady=(10, 0))
        ttk.Entry(to_frame, textvariable=self.currency_to_value, font=("Segoe UI", 12, "bold"), state="readonly").pack(fill="x", pady=5)
        
        # Exchange rate info
        self.exchange_rate_label = ttk.Label(parent, text="", font=("Segoe UI", 9), foreground="gray")
        self.exchange_rate_label.pack(pady=10)
    
    def _convert_currency(self):
        """Perform currency conversion"""
        try:
            amount = float(self.currency_from_value.get())
            from_currency = self.currency_from_var.get()
            to_currency = self.currency_to_var.get()
            
            # Convert via USD
            from_rate = CURRENCY_RATES[from_currency]
            to_rate = CURRENCY_RATES[to_currency]
            
            usd_amount = amount / from_rate
            result = usd_amount * to_rate
            
            self.currency_to_value.set(f"{result:.2f}")
            
            # Show exchange rate
            rate = to_rate / from_rate
            self.exchange_rate_label.config(text=f"1 {from_currency} = {rate:.4f} {to_currency}")
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid amount")
        except Exception as e:
            messagebox.showerror("Error", f"Conversion failed: {str(e)}")
    
    def _create_color_converter(self, parent):
        """Create color converter interface"""
        ttk.Label(parent, text="Color Format Converter", font=("Segoe UI", 12, "bold")).pack(pady=(0, 20))
        
        # Input frame
        input_frame = ttk.LabelFrame(parent, text="Input", padding=15)
        input_frame.pack(fill="x", pady=10)
        
        # HEX input
        hex_frame = ttk.Frame(input_frame)
        hex_frame.pack(fill="x", pady=5)
        ttk.Label(hex_frame, text="HEX:", width=8).pack(side="left")
        self.hex_var = tk.StringVar(value="#FF5733")
        ttk.Entry(hex_frame, textvariable=self.hex_var).pack(side="left", fill="x", expand=True, padx=5)
        ttk.Button(hex_frame, text="Convert", command=lambda: self._convert_color("hex")).pack(side="left")
        
        # RGB input
        rgb_frame = ttk.Frame(input_frame)
        rgb_frame.pack(fill="x", pady=5)
        ttk.Label(rgb_frame, text="RGB:", width=8).pack(side="left")
        self.rgb_r_var = tk.StringVar(value="255")
        self.rgb_g_var = tk.StringVar(value="87")
        self.rgb_b_var = tk.StringVar(value="51")
        ttk.Entry(rgb_frame, textvariable=self.rgb_r_var, width=8).pack(side="left", padx=2)
        ttk.Entry(rgb_frame, textvariable=self.rgb_g_var, width=8).pack(side="left", padx=2)
        ttk.Entry(rgb_frame, textvariable=self.rgb_b_var, width=8).pack(side="left", padx=2)
        ttk.Button(rgb_frame, text="Convert", command=lambda: self._convert_color("rgb")).pack(side="left", padx=5)
        
        # HSL input
        hsl_frame = ttk.Frame(input_frame)
        hsl_frame.pack(fill="x", pady=5)
        ttk.Label(hsl_frame, text="HSL:", width=8).pack(side="left")
        self.hsl_h_var = tk.StringVar(value="9")
        self.hsl_s_var = tk.StringVar(value="100")
        self.hsl_l_var = tk.StringVar(value="60")
        ttk.Entry(hsl_frame, textvariable=self.hsl_h_var, width=8).pack(side="left", padx=2)
        ttk.Entry(hsl_frame, textvariable=self.hsl_s_var, width=8).pack(side="left", padx=2)
        ttk.Entry(hsl_frame, textvariable=self.hsl_l_var, width=8).pack(side="left", padx=2)
        ttk.Button(hsl_frame, text="Convert", command=lambda: self._convert_color("hsl")).pack(side="left", padx=5)
        
        # Output frame
        output_frame = ttk.LabelFrame(parent, text="Output", padding=15)
        output_frame.pack(fill="x", pady=10)
        
        self.color_output_text = tk.Text(output_frame, height=6, width=40, state="disabled")
        self.color_output_text.pack(fill="x")
        
        # Color preview
        preview_frame = ttk.LabelFrame(parent, text="Preview", padding=15)
        preview_frame.pack(fill="x", pady=10)
        
        self.color_preview = tk.Canvas(preview_frame, height=100, bg="#FF5733")
        self.color_preview.pack(fill="x")
        
        # Initial conversion
        self._convert_color("hex")
    
    def _convert_color(self, from_format: str):
        """Convert color between formats"""
        try:
            if from_format == "hex":
                hex_color = self.hex_var.get().strip()
                if not hex_color.startswith("#"):
                    hex_color = "#" + hex_color
                r, g, b = self._hex_to_rgb(hex_color)
            elif from_format == "rgb":
                r = int(self.rgb_r_var.get())
                g = int(self.rgb_g_var.get())
                b = int(self.rgb_b_var.get())
            elif from_format == "hsl":
                h = float(self.hsl_h_var.get())
                s = float(self.hsl_s_var.get())
                l = float(self.hsl_l_var.get())
                r, g, b = self._hsl_to_rgb(h, s, l)
            else:
                return
            
            # Update all formats
            hex_color = self._rgb_to_hex(r, g, b)
            h, s, l = self._rgb_to_hsl(r, g, b)
            
            # Update output
            self.color_output_text.config(state="normal")
            self.color_output_text.delete("1.0", tk.END)
            self.color_output_text.insert("1.0", f"HEX: {hex_color}\n")
            self.color_output_text.insert(tk.END, f"RGB: rgb({r}, {g}, {b})\n")
            self.color_output_text.insert(tk.END, f"HSL: hsl({h:.0f}, {s:.0f}%, {l:.0f}%)\n")
            self.color_output_text.insert(tk.END, f"\nDecimal: {r * 65536 + g * 256 + b}\n")
            self.color_output_text.config(state="disabled")
            
            # Update preview
            self.color_preview.config(bg=hex_color)
            
            # Update input fields
            self.hex_var.set(hex_color)
            self.rgb_r_var.set(str(r))
            self.rgb_g_var.set(str(g))
            self.rgb_b_var.set(str(b))
            self.hsl_h_var.set(f"{h:.0f}")
            self.hsl_s_var.set(f"{s:.0f}")
            self.hsl_l_var.set(f"{l:.0f}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Invalid color format: {str(e)}")
    
    def _hex_to_rgb(self, hex_color: str) -> tuple:
        """Convert HEX to RGB"""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    def _rgb_to_hex(self, r: int, g: int, b: int) -> str:
        """Convert RGB to HEX"""
        return f"#{r:02x}{g:02x}{b:02x}".upper()
    
    def _rgb_to_hsl(self, r: int, g: int, b: int) -> tuple:
        """Convert RGB to HSL"""
        r_norm, g_norm, b_norm = r / 255, g / 255, b / 255
        max_c = max(r_norm, g_norm, b_norm)
        min_c = min(r_norm, g_norm, b_norm)
        l = (max_c + min_c) / 2
        
        if max_c == min_c:
            h = s = 0
        else:
            d = max_c - min_c
            s = d / (2 - max_c - min_c) if l > 0.5 else d / (max_c + min_c)
            
            if max_c == r_norm:
                h = (g_norm - b_norm) / d + (6 if g_norm < b_norm else 0)
            elif max_c == g_norm:
                h = (b_norm - r_norm) / d + 2
            else:
                h = (r_norm - g_norm) / d + 4
            h /= 6
        
        return h * 360, s * 100, l * 100
    
    def _hsl_to_rgb(self, h: float, s: float, l: float) -> tuple:
        """Convert HSL to RGB"""
        h, s, l = h / 360, s / 100, l / 100
        
        if s == 0:
            r = g = b = l
        else:
            def hue_to_rgb(p, q, t):
                if t < 0: t += 1
                if t > 1: t -= 1
                if t < 1/6: return p + (q - p) * 6 * t
                if t < 1/2: return q
                if t < 2/3: return p + (q - p) * (2/3 - t) * 6
                return p
            
            q = l * (1 + s) if l < 0.5 else l + s - l * s
            p = 2 * l - q
            r = hue_to_rgb(p, q, h + 1/3)
            g = hue_to_rgb(p, q, h)
            b = hue_to_rgb(p, q, h - 1/3)
        
        return int(r * 255), int(g * 255), int(b * 255)
    
    def _create_base_converter(self, parent):
        """Create number base converter interface"""
        ttk.Label(parent, text="Number Base Converter", font=("Segoe UI", 12, "bold")).pack(pady=(0, 20))
        
        # Input
        input_frame = ttk.LabelFrame(parent, text="Input", padding=15)
        input_frame.pack(fill="x", pady=10)
        
        input_inner = ttk.Frame(input_frame)
        input_inner.pack(fill="x")
        
        ttk.Label(input_inner, text="Value:").pack(side="left", padx=(0, 5))
        self.base_input_var = tk.StringVar(value="255")
        ttk.Entry(input_inner, textvariable=self.base_input_var, font=("Segoe UI", 12)).pack(side="left", fill="x", expand=True, padx=5)
        
        ttk.Label(input_inner, text="Base:").pack(side="left", padx=(10, 5))
        self.base_from_var = tk.StringVar(value="10")
        base_from_combo = ttk.Combobox(input_inner, textvariable=self.base_from_var, state="readonly", width=12)
        base_from_combo['values'] = ["2 (Binary)", "8 (Octal)", "10 (Decimal)", "16 (Hexadecimal)"]
        base_from_combo.current(2)
        base_from_combo.pack(side="left")
        
        # Convert button
        ttk.Button(parent, text="⬇ Convert ⬇", command=self._convert_base).pack(pady=10)
        
        # Output
        output_frame = ttk.LabelFrame(parent, text="Output", padding=15)
        output_frame.pack(fill="x", pady=10)
        
        self.base_output_text = tk.Text(output_frame, height=8, width=40, state="disabled", font=("Courier", 10))
        self.base_output_text.pack(fill="x")
        
        # Initial conversion
        self._convert_base()
    
    def _convert_base(self):
        """Convert number between bases"""
        try:
            input_value = self.base_input_var.get().strip()
            from_base = int(self.base_from_var.get().split()[0])
            
            # Convert to decimal first
            decimal_value = int(input_value, from_base)
            
            # Convert to all bases
            binary = bin(decimal_value)[2:]
            octal = oct(decimal_value)[2:]
            hexadecimal = hex(decimal_value)[2:].upper()
            
            # Update output
            self.base_output_text.config(state="normal")
            self.base_output_text.delete("1.0", tk.END)
            self.base_output_text.insert("1.0", f"Binary (Base 2):\n  {binary}\n\n")
            self.base_output_text.insert(tk.END, f"Octal (Base 8):\n  {octal}\n\n")
            self.base_output_text.insert(tk.END, f"Decimal (Base 10):\n  {decimal_value}\n\n")
            self.base_output_text.insert(tk.END, f"Hexadecimal (Base 16):\n  {hexadecimal}\n")
            self.base_output_text.config(state="disabled")
            
        except ValueError:
            messagebox.showerror("Error", "Invalid number for the selected base")
        except Exception as e:
            messagebox.showerror("Error", f"Conversion failed: {str(e)}")

    def _create_image_converter(self, parent):
        """Create image format converter interface"""
        ttk.Label(parent, text="Image Format Converter", font=("Segoe UI", 12, "bold")).pack(pady=(0, 20))
        
        self.img_conv_file = tk.StringVar(value="No file selected")
        ttk.Button(parent, text="📁 Select Source Image", command=self._select_conv_image).pack(pady=5)
        ttk.Label(parent, textvariable=self.img_conv_file, foreground="gray").pack(pady=5)
        
        ttk.Label(parent, text="Target Format:").pack(pady=(15, 5))
        self.target_fmt_var = tk.StringVar(value="PNG")
        fmt_combo = ttk.Combobox(parent, textvariable=self.target_fmt_var, state="readonly")
        fmt_combo['values'] = ["PNG", "JPEG", "WEBP", "ICO", "BMP"]
        fmt_combo.pack(pady=5)
        
        ttk.Button(parent, text="🔄 Convert Image", style="Accent.TButton", command=self._convert_image_fmt).pack(pady=20)

    def _select_conv_image(self):
        file = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg *.webp *.bmp *.ico")])
        if file:
            self.img_conv_path = file
            self.img_conv_file.set(os.path.basename(file))

    def _convert_image_fmt(self):
        if not hasattr(self, 'img_conv_path'):
            messagebox.showwarning("No File", "Please select an image first.")
            return
            
        target_ext = self.target_fmt_var.get().lower()
        if target_ext == "jpeg": target_ext = "jpg"
        
        save_path = filedialog.asksaveasfilename(
            defaultextension=f".{target_ext}",
            filetypes=[(self.target_fmt_var.get(), f"*.{target_ext}")]
        )
        
        if save_path:
            try:
                with Image.open(self.img_conv_path) as img:
                    if target_ext in ["jpg", "jpeg"] and img.mode in ("RGBA", "P"):
                        img = img.convert("RGB")
                    img.save(save_path)
                messagebox.showinfo("Success", f"Image converted to {self.target_fmt_var.get()}")
            except Exception as e:
                messagebox.showerror("Error", f"Conversion failed: {e}")

# Made with Bob
