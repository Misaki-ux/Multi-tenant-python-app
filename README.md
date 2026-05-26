# 🔧 Multi-Tenant Desktop Toolkit

A comprehensive, production-ready, offline desktop application built with Python and Tkinter. Features multiple utility tools with secure multi-user support and encrypted data storage.

## ✨ Features
<img width="1328" height="756" alt="image" src="https://github.com/user-attachments/assets/c4c26671-5be7-4c30-8ab0-c5e657951103" />
<img width="1313" height="637" alt="image" src="https://github.com/user-attachments/assets/3f61bc89-d181-43e8-8c07-43edf87a25b2" />
<img width="1268" height="353" alt="image" src="https://github.com/user-attachments/assets/e46a58dc-8d4f-4d16-8432-52d163016fcc" />

### 🔐 Multi-Tenant System
- Secure user authentication with bcrypt password hashing
- Isolated data storage per user with AES-256 encryption
- Auto-lock after inactivity
- Multiple user profiles support

### 🛠️ Included Tools

1. **Password Manager** 🔐
   - AES-256 encrypted password vault
   - Password generator with customizable options
   - Password strength meter
   - One-click copy with auto-clear
   - Search and organize entries

2. **Universal Converter** 🔄
   - Unit converter (length, weight, temperature, area, volume, speed, data)
   - Currency converter (offline rates)
   - Color converter (HEX ↔ RGB ↔ HSL)
   - Number base converter (binary, octal, decimal, hexadecimal)

3. **System Cleaner** 🧹
   - Temporary files scanner and cleaner
   - Process manager with CPU/RAM monitoring
   - Selective process termination
   - Disk usage analyzer

4. **Notes & Snippets** 📝
   - Markdown-like note editor
   - Tag system for organization
   - Pin important notes
   - Full-text search

5. **File Hash Checker** 🔍
   - Compute MD5, SHA-1, SHA-256 hashes
   - Verify file integrity
   - Progress tracking for large files
   - Hash comparison tool

6. **Network Tools** 🌐
   - Ping utility with statistics
   - Local IP information
   - Hostname lookup
   - Port scanner (with warnings)

7. **Task Manager** ✅
   - Kanban-style board (To Do / In Progress / Done)
   - Priority levels (Low, Medium, High)
   - Due date tracking with overdue warnings
   - Task descriptions and notes

8. **Shortcut Launcher** 🚀
   - Execute scripts, apps, and commands
   - Organize shortcuts by categories
   - CLI arguments and environment variables support
   - Global hotkeys (configuration ready)
   - Import/export shortcuts

9. **File Encryption** 🔒
   - AES-256 encryption with PBKDF2 key derivation
   - Drag & drop support (optional)
   - Batch file processing
   - Password strength indicator
   - Keep or delete original files option

10. **OCR Text Extractor** 👁️
    - Extract text from images (PNG, JPG, BMP, TIFF)
    - Extract text from scanned PDFs
    - Screenshot capture and OCR
    - Batch processing for folders
    - Multiple language support
    - Requires Tesseract OCR

11. **Clipboard Manager** 📋
    - Real-time clipboard monitoring
    - Store up to 500 clipboard items
    - Search and filter history
    - Mark favorites
    - Export clipboard history
    - Copy back to clipboard

12. **System Monitor** 📊
    - Real-time CPU, RAM, Disk monitoring
    - Network usage tracking
    - Live graphs and statistics
    - Top processes by CPU usage
    - System information display
    - Uptime tracking

13. **Backup & Restore** 💾
    - Create compressed backups of all data
    - Selective backup (choose what to backup)
    - Restore from previous backups
    - Import/export backups
    - Automatic old backup cleanup
    - Backup metadata tracking

14. **Homeflix** 🎥 WIP - IN DEVELOPMENT ... 
    - Netflix-style interface for local video files
    - Scan and categorize local video libraries
    - Cast videos directly to network devices (Chromecast/Smart TVs)
    - Automatically discover network cast targets
    - Find and watch movie trailers instantly
    - USE https://{hostname}:8920 to connect to homeflix (jellyfin) (HTTPS) // https://192.168.1.18:8920

## 🚀 Installation

### Prerequisites
- Python 3.11 or higher
- Windows 10/11 (primary), macOS, or Linux

### Setup Steps

1. **Clone or download this repository**
   ```bash
   git clone <repository-url>
   cd Python-multi-tenant-app
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Optional: Install Tesseract OCR (for OCR Extractor)**
   - **Windows**: Download from [UB-Mannheim Tesseract](https://github.com/UB-Mannheim/tesseract/wiki)
   - **Linux**: `sudo apt-get install tesseract-ocr`
   - **macOS**: `brew install tesseract`

5. **Run the application**
   ```bash
   python main.py
   ```

## 📦 Dependencies

- **tkinter** - GUI framework (included with Python)
- **sv-ttk** - Modern theme for tkinter
- **Pillow** - Image processing
- **cryptography** - AES-256 encryption
- **bcrypt** - Password hashing
- **psutil** - System and process utilities
- **matplotlib** - Data visualization (optional)

## 🎨 User Interface

### Themes
- **Dark Mode** (default) - Easy on the eyes
- **Light Mode** - Classic appearance
- Toggle between themes in settings

### Accent Colors
Choose from 5 accent colors:
- 🔵 Blue (default)
- 🟣 Purple
- 🟢 Green
- 🟠 Orange
- 🔴 Red

## 🔒 Security Features

### Encryption
- **AES-256** encryption for all user data
- **PBKDF2** key derivation with 100,000 iterations
- Separate encryption keys per user
- Master password never stored in plain text

### Authentication
- **bcrypt** password hashing with salt
- Configurable auto-lock (1-60 minutes)
- Session management
- Secure logout

### Data Storage
```
data/
├── users.json              # User profiles (passwords hashed)
├── app_settings.json       # Application settings
└── {username}/             # Per-user encrypted data
    ├── passwords.json      # Password vault
    ├── notes.json          # Notes and snippets
    ├── tasks.json          # Task list
    └── user_settings.json  # User preferences
```

## 📖 Usage Guide

### First Time Setup

1. **Launch the application**
   ```bash
   python main.py
   ```

2. **Register a new user**
   - Click "Register" on the login screen
   - Enter username (3+ characters, alphanumeric)
   - Enter password (6+ characters)
   - Optionally add full name and email
   - Click "Register"

3. **Login**
   - Enter your username and password
   - Click "Login"

### Using the Tools

#### Password Manager
1. Click the Password Manager card on the dashboard
2. Click "+ Add" to create a new password entry
3. Fill in site, username, and password
4. Use the generator for strong passwords
5. Click "Save" to store securely
6. Click "Copy" to copy password to clipboard (auto-clears in 30s)

#### Universal Converter
1. Select the converter type (Unit, Currency, Color, or Base)
2. Enter the value to convert
3. Select source and target units
4. Click "Convert" to see results

#### System Cleaner
1. **Cache Cleaner**: Click "Scan" to find temp files, then "Clean" to remove
2. **Process Manager**: View running processes, filter by name, kill selected
3. **Disk Usage**: View disk space usage for all drives

#### Notes & Snippets
1. Click "+ New" to create a note
2. Enter title, tags (comma-separated), and content
3. Check "Pin this note" for important notes
4. Click "Save" to store
5. Use search to find notes by title, tags, or content

#### File Hash Checker
1. Click "Browse" to select a file
2. Choose hash algorithms (MD5, SHA-1, SHA-256)
3. Click "Compute Hashes"
4. Optionally verify against a known hash

#### Network Tools
1. **Ping**: Enter hostname, set count, click "Ping"
2. **IP Info**: Click "Get IP Info" for local network information
3. **Port Scanner**: Enter host and port range, click "Scan Ports"
   - ⚠️ Only scan hosts you own or have permission to scan

#### Task Manager
1. Click "+ New Task" to create a task
2. Enter title, description, priority, and due date
3. Tasks appear in "To Do" column
4. Use arrow buttons to move tasks between columns
5. Edit or delete tasks using the card buttons

#### Homeflix
1. Open the Homeflix app from the dashboard
2. Click **📁 Scan Folder** to add a directory of videos to your library
3. Click any video card to load it into the Hero Banner
4. Click **▶ Play Local** to play on your computer
5. Click **📺 Cast** to scan for network devices (like Chromecast) and cast the video directly to your TV
6. Click **🎬 Trailer** to instantly search for the movie trailer

### Settings

Access settings by clicking the ⚙️ icon in the dashboard header:

- **Appearance**: Change theme and accent color
- **Security**: Configure auto-lock timeout, change password
- **Account**: View account info, delete account
- **About**: View app version and features

## 🔧 Keyboard Shortcuts

- **Ctrl+L** - Lock session (when implemented)
- **Enter** - Submit forms
- **Escape** - Close dialogs (when implemented)

## 🐛 Troubleshooting

### Application won't start
- Ensure Python 3.11+ is installed: `python --version`
- Verify all dependencies are installed: `pip install -r requirements.txt`
- Check for error messages in the console

### Can't login
- Verify username and password are correct
- Check if `data/users.json` exists and is not corrupted
- Try registering a new user

### Data not saving
- Ensure the `data/` directory has write permissions
- Check disk space availability
- Verify the vault encryption is working (no error messages)

### Theme not applying
- Restart the application after changing theme
- Ensure `sv-ttk` is properly installed

## 🔄 Backup and Restore

### Backup Your Data
Simply copy the entire `data/` directory to a safe location:
```bash
# Windows
xcopy data backup\data /E /I

# macOS/Linux
cp -r data backup/data
```

### Restore Data
Copy the backed-up `data/` directory back to the application folder.

⚠️ **Important**: Keep backups secure as they contain encrypted data. The encryption key is derived from your master password.

## 🚧 Known Limitations

- **Offline Only**: No cloud sync or online features
- **Single Instance**: Run one instance per user at a time
- **Windows Primary**: Best tested on Windows, may have minor issues on macOS/Linux
- **No Mobile**: Desktop application only

## 🛣️ Future Enhancements

Potential features for future versions:
- [ ] Cloud backup integration
- [ ] Import/export functionality
- [ ] More converter types
- [ ] Advanced task filtering
- [ ] Customizable dashboard layout
- [ ] Plugin system for custom tools
- [ ] Dark/light theme auto-switch
- [ ] Biometric authentication support

## 📄 License

This project is provided as-is for educational and personal use.

## 🤝 Contributing

This is a standalone project. Feel free to fork and modify for your own use.

## ⚠️ Disclaimer

- **Security**: While this application uses industry-standard encryption, it's designed for personal use. For enterprise-level security, consult security professionals.
- **System Cleaner**: Use the system cleaner with caution. Always review what will be deleted before confirming.
- **Port Scanner**: Only scan networks and hosts you own or have explicit permission to scan. Unauthorized scanning may be illegal.
- **Data Loss**: Always maintain backups of important data. The developers are not responsible for any data loss.

## 📞 Support

For issues or questions:
1. Check the troubleshooting section above
2. Review the usage guide
3. Check console output for error messages

## 🎉 Acknowledgments

Built with:
- Python & Tkinter
- sv-ttk for modern theming
- cryptography library for encryption
- psutil for system utilities
- The open-source community

---

**Version**: 1.0.0  
**Last Updated**: 2024  
**Platform**: Windows, macOS, Linux  
**Python**: 3.11+

Enjoy your secure, offline desktop toolkit! 🚀
