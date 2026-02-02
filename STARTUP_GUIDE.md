# SafeWebLK Auto-Startup Guide

## 🚀 Quick Start (Recommended)

### Option 1: Double-Click Start
1. **Navigate** to your SafeWebLK folder
2. **Double-click** `start_safeweb.bat`
3. **Wait** for "Flask server" message
4. **Use extension** - it will now work automatically!

### Option 2: Windows Startup (Auto-start with computer)
1. **Press** `Win + R`, type `shell:startup`, press Enter
2. **Copy** `autostart_safeweb.bat` to the startup folder
3. **Restart** your computer - SafeWebLK will auto-start!

## 🔍 How It Works Now

### Smart Detection
- ✅ **Green dot**: Backend is running - ready to analyze!
- 🔴 **Red dot**: Backend offline - follow quick start guide
- 🔄 **Auto-refresh**: Status updates every 10 seconds

### Extension Features
- **Smart Button**: Disabled when server is offline
- **Visual Status**: Always shows current backend status
- **Quick Instructions**: Built-in guide when server is needed
- **Auto-Analysis**: One-click website analysis when ready

## 🛠️ Troubleshooting

### Server Won't Start?
```bash
# Check if Python is installed
python --version

# Install missing packages
pip install flask flask-cors opencv-python numpy joblib scikit-learn tldextract
```

### Extension Shows "Offline"?
1. Ensure `start_safeweb.bat` is running
2. Check if you see "Flask server" message in terminal
3. Verify no antivirus is blocking port 5000
4. Try restarting the batch file

### Port Already in Use?
- Close any existing SafeWebLK processes
- Restart your computer
- Or modify `app.py` to use a different port

## 📋 File Overview

- `start_safeweb.bat` - Main startup script (Windows)
- `start_safeweb.sh` - Main startup script (Linux/Mac)  
- `autostart_safeweb.bat` - Windows startup automation
- `app.py` - Flask backend server
- Extension files - Browser extension with auto-detection

## ✨ New Features

- **Zero Manual Work**: No need to manually run `python app.py`
- **Status Monitoring**: Real-time server status in extension popup
- **Smart UI**: Extension adapts based on server availability  
- **Quick Setup**: One-click startup scripts
- **Auto-Startup**: Optional computer boot integration