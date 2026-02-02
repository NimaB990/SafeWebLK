# SafeWebLK 🛡️

A powerful phishing detection system that combines URL analysis and visual similarity detection to protect users from malicious websites. SafeWebLK uses machine learning and computer vision to identify potential phishing sites in real-time.

## 🚀 Features

- **Real-time URL Analysis**: ML-powered URL feature extraction and classification
- **Visual Similarity Detection**: Computer vision-based screenshot comparison
- **Browser Extension**: Seamless integration with web browsers
- **Flask Backend**: RESTful API for phishing detection
- **Multi-layer Protection**: Combines multiple detection methods for higher accuracy

## 📁 Project Structure

```
SafeWebLK/
├── backend/                 # Flask API server
│   ├── app.py              # Main Flask application
│   └── requirements.txt    # Python dependencies
├── extension/              # Browser extension
│   ├── manifest.json       # Extension manifest
│   ├── background.js       # Background script
│   ├── popup.html          # Extension popup UI
│   ├── popup.js            # Popup functionality
│   └── style.css           # Extension styling
├── ml/                     # Machine learning models
│   ├── datasets/           # Training datasets
│   ├── url_model/          # URL-based detection model
│   └── visual_model/       # Visual similarity detection
├── start_safeweb.bat       # Windows startup script
├── autostart_safeweb.bat   # Auto-startup script
└── quick_start.html        # User guide
```

## 🛠️ Installation

### Prerequisites

- Python 3.7+
- pip (Python package manager)
- Modern web browser (Chrome, Firefox, Edge)

### Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/SafeWebLK.git
   cd SafeWebLK
   ```

2. **Start the backend server**
   ```bash
   # On Windows
   start_safeweb.bat
   
   # Manual start
   cd backend
   pip install -r requirements.txt
   python app.py
   ```

3. **Install browser extension**
   - Open your browser's extension manager
   - Enable "Developer mode"
   - Click "Load unpacked" and select the `extension` folder

## 🔧 Usage

1. **Start the Backend**: Run `start_safeweb.bat` to launch the Flask server
2. **Browse Safely**: The extension will automatically analyze URLs as you browse
3. **Check Results**: View risk assessments in the extension popup

## 🧠 How It Works

### URL Analysis
- Extracts features from URLs (length, special characters, domain age, etc.)
- Uses trained ML model to classify URLs as legitimate or suspicious

### Visual Detection
- Takes screenshots of suspected phishing sites
- Compares visual similarity with known legitimate sites
- Uses ORB feature detection for image comparison

### Risk Assessment
- Combines URL and visual analysis results
- Provides confidence scores and recommendations
- Maintains whitelist of trusted domains

## 📊 API Endpoints

- `POST /analyze` - Analyze a URL for phishing indicators
- `POST /screenshot` - Take and analyze webpage screenshot
- `GET /health` - Check server status

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🔒 Security

This tool is designed to enhance web security but should not be the only line of defense. Always practice safe browsing habits and keep your software updated.

## 📧 Support

For support and questions, please open an issue on GitHub.

---

**Made with ❤️ for a safer web experience**