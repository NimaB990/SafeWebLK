// SafeWebLK Background Service Worker

// Check if server is running
async function checkServerStatus() {
    try {
        const response = await fetch('http://127.0.0.1:5000/health', {
            method: 'GET',
            signal: AbortSignal.timeout(2000) // 2 second timeout
        });
        return response.ok;
    } catch (error) {
        return false;
    }
}

// Listen for messages from popup
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === 'checkServer') {
        checkServerStatus().then(isRunning => {
            sendResponse({ serverRunning: isRunning });
        });
        return true; // Will respond asynchronously
    }
    
    if (request.action === 'startServer') {
        attemptServerStart().then(result => {
            sendResponse(result);
        });
        return true; // Will respond asynchronously
    }
});

// Attempt to start the server using various methods
async function attemptServerStart() {
    console.log('Attempting to start SafeWebLK server...');
    
    // Method 1: Try to open the startup file via file:// protocol
    try {
        // This won't work directly due to security restrictions, 
        // but we can try to trigger it indirectly
        chrome.tabs.create({
            url: 'file:///d:/fun%20Projects/SafeWebLK/start_safeweb.bat',
            active: false
        });
    } catch (e) {
        console.log('File protocol attempt failed:', e);
    }
    
    // Method 2: Try to create a new tab with instructions and auto-download
    try {
        const instructionsUrl = createInstructionsDataUrl();
        chrome.tabs.create({
            url: instructionsUrl,
            active: true
        });
        return { success: true, method: 'instructions' };
    } catch (e) {
        console.log('Instructions tab failed:', e);
    }
    
    return { success: false, error: 'All startup methods failed' };
}

// Create a data URL with startup instructions and download link
function createInstructionsDataUrl() {
    const html = `
<!DOCTYPE html>
<html>
<head>
    <title>SafeWebLK Server Startup</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
        .container { background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); max-width: 600px; margin: 0 auto; }
        .header { text-align: center; color: #2196F3; margin-bottom: 30px; }
        .step { background: #e3f2fd; padding: 15px; margin: 15px 0; border-radius: 6px; border-left: 4px solid #2196F3; }
        .warning { background: #fff3cd; padding: 15px; margin: 15px 0; border-radius: 6px; border-left: 4px solid #ffc107; }
        code { background: #f8f9fa; padding: 2px 6px; border-radius: 3px; font-family: monospace; }
        .btn { background: #4CAF50; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; margin: 5px; }
        .btn:hover { background: #45a049; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 SafeWebLK Server Startup</h1>
            <p>Follow these steps to start the backend server</p>
        </div>
        
        <div class="step">
            <h3>🔍 Step 1: Locate SafeWebLK Folder</h3>
            <p>Find your SafeWebLK folder in one of these common locations:</p>
            <ul>
                <li><code>D:\\fun Projects\\SafeWebLK\\</code></li>
                <li><code>C:\\Users\\[YourName]\\SafeWebLK\\</code></li>
                <li><code>Desktop\\SafeWebLK\\</code></li>
                <li><code>Downloads\\SafeWebLK\\</code></li>
            </ul>
        </div>
        
        <div class="step">
            <h3>🚀 Step 2: Start the Server</h3>
            <p><strong>Easy Method:</strong></p>
            <ol>
                <li>Double-click <code>start_safeweb.bat</code> in your SafeWebLK folder</li>
                <li>Wait for "Flask server" message in the command window</li>
            </ol>
            <p><strong>Alternative Method:</strong></p>
            <ol>
                <li>Open Command Prompt</li>
                <li>Navigate to SafeWebLK/backend/</li>
                <li>Run: <code>python app.py</code></li>
            </ol>
        </div>
        
        <div class="warning">
            <h3>✅ Success Indicators</h3>
            <ul>
                <li>Command window shows "Running on http://127.0.0.1:5000"</li>
                <li>SafeWebLK extension popup shows "🟢 Backend Connected"</li>
                <li>Keep the command window open while using the extension</li>
            </ul>
        </div>
        
        <div style="text-align: center; margin-top: 30px;">
            <button class="btn" onclick="window.close()">Close This Tab</button>
            <button class="btn" onclick="location.reload()">Refresh Instructions</button>
        </div>
        
        <script>
            // Auto-refresh to check if server started
            setInterval(() => {
                fetch('http://127.0.0.1:5000/health')
                    .then(response => {
                        if (response.ok) {
                            document.body.innerHTML = '<div class="container"><div class="header"><h1>✅ Server Started!</h1><p>SafeWebLK backend is now running. You can close this tab and use the extension.</p><button class="btn" onclick="window.close()">Close Tab</button></div></div>';
                        }
                    })
                    .catch(() => {
                        // Server not ready yet
                    });
            }, 3000);
        </script>
    </div>
</body>
</html>`;
    
    return 'data:text/html;charset=utf-8,' + encodeURIComponent(html);
}

// Extension installation/update handler
chrome.runtime.onInstalled.addListener(() => {
    console.log('SafeWebLK Extension installed/updated');
});