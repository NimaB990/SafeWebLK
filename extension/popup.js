document.getElementById("checkBtn").addEventListener("click", async () => {
    const [tab] = await chrome.tabs.query({active: true, currentWindow: true});
    
    // Show loading animation
    showLoading(true);
    clearResult();
    
    // Update button state
    const btn = document.getElementById("checkBtn");
    btn.disabled = true;
    btn.innerHTML = '⏳ Analyzing...';

    // Capture screenshot
    chrome.tabs.captureVisibleTab(null, {format: "png"}, function(dataUrl) {
        // Send POST to Flask API
        fetch("http://127.0.0.1:5000/analyze", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({
                url: tab.url,
                screenshot: dataUrl.split(",")[1]  // remove 'data:image/png;base64,'
            })
        })
        .then(res => res.json())
        .then(data => {
            showLoading(false);
            displayResults(data, tab.url);
        })
        .catch(err => {
            showLoading(false);
            displayError("Unable to connect to SafeWebLK server. Please ensure the backend is running.");
            console.error(err);
        })
        .finally(() => {
            // Reset button
            btn.disabled = false;
            btn.innerHTML = '🔍 Analyze Website';
        });
    });
});

function showLoading(show) {
    const loading = document.getElementById("loading");
    if (show) {
        loading.classList.add("active");
    } else {
        loading.classList.remove("active");
    }
}

function clearResult() {
    const result = document.getElementById("result");
    result.innerHTML = "";
    result.className = ""; // Remove any risk classes
}

function displayResults(data, url) {
    const result = document.getElementById("result");
    
    // Get confidence percentage
    const confidencePercent = Math.round((data.confidence_score || 0) * 100);
    
    // Determine risk level and styling with enhanced logic
    let riskClass = "";
    let statusIcon = "";
    let riskMessage = "";
    
    // Enhanced risk assessment based on final_risk and confidence
    if (data.final_risk === "LOW RISK") {
        riskClass = "risk-low";
        if (confidencePercent >= 80) {
            statusIcon = "✅";
            riskMessage = `This website is SAFE (${confidencePercent}% confidence)`;
        } else if (confidencePercent >= 60) {
            statusIcon = "✅";
            riskMessage = `This website appears to be SAFE (${confidencePercent}% confidence)`;
        } else {
            statusIcon = "✅";
            riskMessage = `This website is likely SAFE (${confidencePercent}% confidence)`;
        }
    } else if (data.final_risk === "MEDIUM RISK") {
        riskClass = "risk-medium";
        if (confidencePercent >= 75) {
            statusIcon = "⚠️";
            riskMessage = `This website shows SUSPICIOUS activity (${confidencePercent}% confidence)`;
        } else if (confidencePercent >= 50) {
            statusIcon = "⚠️";
            riskMessage = `This website has QUESTIONABLE elements (${confidencePercent}% confidence)`;
        } else {
            statusIcon = "⚠️";
            riskMessage = `This website requires CAUTION (${confidencePercent}% confidence)`;
        }
    } else if (data.final_risk === "HIGH RISK") {
        riskClass = "risk-high";
        if (confidencePercent >= 85) {
            statusIcon = "🚨";
            riskMessage = `DANGER: This website is likely MALICIOUS (${confidencePercent}% confidence)`;
        } else if (confidencePercent >= 70) {
            statusIcon = "🚨";
            riskMessage = `WARNING: This website may be DANGEROUS (${confidencePercent}% confidence)`;
        } else {
            statusIcon = "🚨";
            riskMessage = `ALERT: This website poses potential RISKS (${confidencePercent}% confidence)`;
        }
    } else if (data.final_risk === "CRITICAL RISK") {
        riskClass = "risk-high";
        statusIcon = "🚨";
        riskMessage = `CRITICAL ALERT: This website is HIGHLY DANGEROUS (${confidencePercent}% confidence)`;
    } else {
        // Fallback for unknown risk levels
        riskClass = "risk-medium";
        statusIcon = "❓";
        riskMessage = `Analysis inconclusive (${confidencePercent}% confidence)`;
    }
    
    // Add whitelisted domain override
    if (data.is_whitelisted && data.final_risk !== "CRITICAL RISK") {
        riskClass = "risk-low";
        statusIcon = "🛡️";
        riskMessage = `This is a TRUSTED domain (${confidencePercent}% confidence)`;
    }
    
    // Build detailed result display
    let resultHTML = `
        <div class="analysis-header">
            <div class="status-icon">${statusIcon}</div>
            <strong>${riskMessage}</strong>
            <div style="float: right;">
                <button onclick="clearResults()" style="background: #dc3545; color: white; border: none; padding: 4px 8px; border-radius: 3px; font-size: 11px; cursor: pointer;">✖ Close</button>
            </div>
        </div>
        <br><br>
        
        <strong>🌐 URL Analysis:</strong> ${data.url_risk === 1 ? '🚨 Phishing Detected' : '✅ Legitimate'}<br>
        <strong>👁️ Visual Analysis:</strong> ${data.visual_risk}<br>
        <strong>🎯 Confidence:</strong> ${confidencePercent}%<br>
        <strong>🔍 Final Assessment:</strong> ${data.final_risk}<br>
    `;
    
    // Add additional details
    if (data.is_whitelisted) {
        resultHTML += `<br>🛡️ <em>This domain is whitelisted (trusted)</em>`;
    }
    
    if (data.legit_visual_matches || data.phishing_visual_matches) {
        const totalMatches = (data.legit_visual_matches || 0) + (data.phishing_visual_matches || 0);
        resultHTML += `<br>📊 <em>Visual matches found: ${totalMatches}</em>`;
    }
    
    // Show domain for reference
    try {
        const domain = new URL(url).hostname;
        resultHTML += `<br><br>🌍 <small>Analyzed: ${domain}</small>`;
    } catch (e) {
        // Invalid URL
    }
    
    // Add timestamp and analysis persistence indicator
    const timestamp = new Date().toLocaleTimeString();
    resultHTML += `<br><small>📅 Analyzed at: ${timestamp}</small>`;
    resultHTML += `<br><br><div style="background: #e8f4fd; padding: 8px; border-radius: 4px; font-size: 12px;">💡 <strong>Note:</strong> This report stays visible until you close it or analyze another site</div>`;
    
    result.innerHTML = resultHTML;
    result.classList.add(riskClass);
    result.classList.add("fade-in");
}

function displayError(message) {
    const result = document.getElementById("result");
    result.innerHTML = `
        <div class="status-icon">❌</div>
        <strong>Connection Error</strong><br><br>
        ${message}<br><br>
        <small>💡 Make sure the SafeWebLK backend server is running on port 5000</small>
    `;
    result.classList.add("risk-medium");
    result.classList.add("fade-in");
}

function clearResults() {
    const result = document.getElementById("result");
    result.innerHTML = "";
    result.className = "";
}

// Check server status on popup load
async function checkServerStatus() {
    try {
        const response = await fetch('http://127.0.0.1:5000/health', {
            method: 'GET',
            signal: AbortSignal.timeout(3000)
        });
        return response.ok;
    } catch (error) {
        return false;
    }
}

// Show server status and instructions
async function displayServerStatus() {
    const serverRunning = await checkServerStatus();
    const statusDiv = document.createElement('div');
    statusDiv.className = 'server-status';
    const serverControls = document.getElementById('serverControls');
    
    if (serverRunning) {
        statusDiv.innerHTML = '🟢 <small>Backend Connected</small>';
        statusDiv.style.color = '#4CAF50';
        serverControls.style.display = 'none'; // Hide server controls when running
    } else {
        statusDiv.innerHTML = `
            <div style="color: #ff6b6b; margin-bottom: 10px;">🔴 Backend Offline</div>
            <div style="font-size: 12px; background: #f8f9fa; padding: 8px; border-radius: 4px; margin-bottom: 10px;">
                💡 <strong>Quick Start Options:</strong><br>
                Use the buttons below or manually run <code>start_safeweb.bat</code>
            </div>
        `;
        
        // Show server control buttons when offline
        serverControls.style.display = 'block';
        
        // Disable analyze button when server is offline
        const checkBtn = document.getElementById('checkBtn');
        checkBtn.disabled = true;
        checkBtn.innerHTML = '❌ Server Required';
        checkBtn.title = 'Please start the backend server first';
    }
    
    // Insert status at top of container
    const container = document.querySelector('.container');
    container.insertBefore(statusDiv, container.firstChild);
}

// Initialize popup
document.addEventListener('DOMContentLoaded', function() {
    console.log('SafeWebLK Extension loaded');
    displayServerStatus();
    
    // Server control button handlers
    document.getElementById('startServerBtn').addEventListener('click', function() {
        const btn = this;
        const originalText = btn.innerHTML;
        
        // Update button state
        btn.disabled = true;
        btn.innerHTML = '⏳ Starting...';
        
        const result = document.getElementById('result');
        
        // Create a comprehensive auto-start batch file
        const batchContent = `@echo off
title SafeWebLK Auto-Start System
color 0A

echo ╔═══════════════════════════════════════╗
echo ║        SafeWebLK Auto-Starter         ║
echo ╚═══════════════════════════════════════╝
echo.

set "FOUND=0"

echo [INFO] Searching for SafeWebLK installation...
echo.

REM Check D:\fun Projects\SafeWebLK first (most likely location)
if exist "D:\\fun Projects\\SafeWebLK\\start_safeweb.bat" (
    echo [SUCCESS] Found start_safeweb.bat in D:\\fun Projects\\SafeWebLK
    cd /d "D:\\fun Projects\\SafeWebLK"
    echo [INFO] Starting SafeWebLK server...
    start "SafeWebLK-Server" cmd /k "title SafeWebLK Backend Server && echo SafeWebLK Server Starting... && call start_safeweb.bat"
    set "FOUND=1"
    goto :success
)

if exist "D:\\fun Projects\\SafeWebLK\\backend\\app.py" (
    echo [SUCCESS] Found Flask app in D:\\fun Projects\\SafeWebLK\\backend
    cd /d "D:\\fun Projects\\SafeWebLK\\backend"
    echo [INFO] Starting Flask server directly...
    start "SafeWebLK-Server" cmd /k "title SafeWebLK Backend Server && echo Flask Server Starting... && python app.py"
    set "FOUND=1"
    goto :success
)

REM Check user directories
for %%D in ("%USERPROFILE%\\Downloads\\SafeWebLK" "%USERPROFILE%\\Desktop\\SafeWebLK" "%USERPROFILE%\\Documents\\SafeWebLK") do (
    if exist "%%D\\start_safeweb.bat" (
        echo [SUCCESS] Found start_safeweb.bat in %%D
        cd /d "%%D"
        start "SafeWebLK-Server" cmd /k "title SafeWebLK Backend Server && echo SafeWebLK Server Starting... && call start_safeweb.bat"
        set "FOUND=1"
        goto :success
    )
    if exist "%%D\\backend\\app.py" (
        echo [SUCCESS] Found Flask app in %%D\\backend
        cd /d "%%D\\backend"
        start "SafeWebLK-Server" cmd /k "title SafeWebLK Backend Server && echo Flask Server Starting... && python app.py"
        set "FOUND=1"
        goto :success
    )
)

REM If nothing found
if %FOUND%==0 (
    echo [ERROR] SafeWebLK installation not found!
    echo.
    echo Searched locations:
    echo   - D:\\fun Projects\\SafeWebLK
    echo   - %USERPROFILE%\\Downloads\\SafeWebLK
    echo   - %USERPROFILE%\\Desktop\\SafeWebLK
    echo   - %USERPROFILE%\\Documents\\SafeWebLK
    echo.
    echo [SOLUTION] Please:
    echo   1. Navigate to your SafeWebLK folder
    echo   2. Double-click start_safeweb.bat
    echo   3. OR place this file in SafeWebLK directory and run again
    echo.
    pause
    exit /b 1
)

:success
echo.
echo [SUCCESS] SafeWebLK server is starting!
echo [INFO] A new command window should have opened
echo [INFO] Wait for "Running on http://127.0.0.1:5000" message
echo [INFO] Keep the server window open while using the extension
echo [INFO] This window will close automatically
echo.
timeout /t 5 /nobreak >nul
exit /b 0`;

        // Create and download the batch file
        const blob = new Blob([batchContent], { type: 'application/octet-stream' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'SafeWebLK_AutoStart.bat';
        a.style.display = 'none';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        
        // Show instructions
        result.innerHTML = `
            <div class="status-icon">📥</div>
            <strong>Auto-Start File Downloaded!</strong><br><br>
            
            <div style="background: #e3f2fd; padding: 12px; border-radius: 6px; margin: 10px 0; text-align: left;">
                <strong>📋 Next Steps:</strong><br>
                1️⃣ Check your <strong>Downloads folder</strong><br>
                2️⃣ Run <code>SafeWebLK_AutoStart.bat</code><br>
                3️⃣ Wait for server to start<br>
                4️⃣ Return here and click Analyze!
            </div>
            
            <div style="background: #f8f9fa; padding: 10px; border-radius: 4px; font-size: 12px;">
                💡 <strong>The auto-start file will:</strong><br>
                • Automatically find your SafeWebLK installation<br>
                • Start the backend server in a new window<br>
                • Work from any location on your computer
            </div>
            
            <div style="margin-top: 15px;">
                🔄 <em>Checking server status every 5 seconds...</em>
            </div>
        `;
        result.classList.add('risk-low', 'fade-in');
        
        // Start monitoring for server
        let attempts = 0;
        const maxAttempts = 24; // 2 minutes of checking
        
        const serverCheck = setInterval(async () => {
            attempts++;
            try {
                const checkResponse = await fetch('http://127.0.0.1:5000/health', {
                    method: 'GET',
                    signal: AbortSignal.timeout(2000)
                });
                
                if (checkResponse.ok) {
                    clearInterval(serverCheck);
                    result.innerHTML = `
                        <div class="status-icon">✅</div>
                        <strong>Server Connected Successfully!</strong><br><br>
                        🟢 SafeWebLK backend is now running<br>
                        🔍 Extension is ready for website analysis<br><br>
                        <small>Refreshing popup in 3 seconds...</small>
                    `;
                    
                    setTimeout(() => {
                        location.reload();
                    }, 3000);
                    return;
                }
            } catch (e) {
                // Still waiting
            }
            
            // Update progress every 20 seconds
            if (attempts % 4 === 0) {
                const timeWaited = Math.floor(attempts * 5 / 60);
                result.innerHTML = `
                    <div class="status-icon">⏳</div>
                    <strong>Waiting for Server...</strong><br><br>
                    🕐 Waiting: ${timeWaited} minute(s)<br>
                    📁 Did you run the downloaded file?<br><br>
                    <div style="font-size: 12px; background: #fff3cd; padding: 8px; border-radius: 4px;">
                        ⚠️ If server hasn't started, try running start_safeweb.bat manually
                    </div>
                `;
            }
            
            if (attempts >= maxAttempts) {
                clearInterval(serverCheck);
                result.innerHTML = `
                    <div class="status-icon">⏰</div>
                    <strong>Server Start Timeout</strong><br><br>
                    <div style="background: #f8f9fa; padding: 12px; border-radius: 6px; text-align: left;">
                        <strong>Manual Start Required:</strong><br><br>
                        1️⃣ Find your SafeWebLK folder<br>
                        2️⃣ Double-click <code>start_safeweb.bat</code><br>
                        3️⃣ Wait for "Running on http://127.0.0.1:5000"<br>
                        4️⃣ Click refresh button below
                    </div>
                    <div style="margin-top: 15px;">
                        <button onclick="location.reload()" style="padding: 8px 16px; background: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer;">
                            🔄 Check Server Status
                        </button>
                    </div>
                `;
                result.classList.remove('risk-low');
                result.classList.add('risk-medium');
            }
        }, 5000); // Check every 5 seconds
        
        // Reset button
        setTimeout(() => {
            btn.disabled = false;
            btn.innerHTML = originalText;
        }, 3000);
    });
    
    document.getElementById('openFolderBtn').addEventListener('click', function() {
        // Show folder navigation instructions
        const result = document.getElementById('result');
        result.innerHTML = `
            <div class="status-icon">📁</div>
            <strong>Find SafeWebLK Folder</strong><br><br>
            
            <div style="text-align: left; background: #f8f9fa; padding: 12px; border-radius: 6px; margin: 10px 0;">
                <strong>🗂️ Check these common locations:</strong><br><br>
                
                <strong>📂 Most Likely:</strong><br>
                • <code>D:\\fun Projects\\SafeWebLK\\</code><br><br>
                
                <strong>📂 User Folders:</strong><br>
                • <code>Downloads\\SafeWebLK\\</code><br>
                • <code>Desktop\\SafeWebLK\\</code><br>
                • <code>Documents\\SafeWebLK\\</code><br><br>
                
                <strong>🎯 Look for these files:</strong><br>
                • <code>start_safewb.bat</code> (main startup)<br>
                • <code>backend\\app.py</code> (Flask server)<br>
                • <code>extension\\</code> (this extension)<br><br>
                
                <strong>✅ Once found:</strong><br>
                Double-click <code>start_safeweb.bat</code> to start the server!
            </div>
        `;
        result.classList.add('risk-medium', 'fade-in');
    });
    
    // Check server status every 10 seconds
    setInterval(() => {
        // Only refresh if no analysis results are currently displayed
        const result = document.getElementById('result');
        const hasAnalysisResults = result && result.innerHTML.includes('Final Assessment');
        
        if (!hasAnalysisResults) {
            location.reload(); // Only refresh to update server status
        }
    }, 10000);
});