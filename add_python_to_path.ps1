# ============================================================================
# Add Python to System PATH - Comic Book Sorter (PowerShell)
# ============================================================================
# This script adds the Python installation directory to the system PATH
# so you can run "python" from any command prompt without the full path.
# 
# REQUIRES ADMINISTRATOR PRIVILEGES
# Right-click PowerShell and select "Run as administrator", then run this script
# ============================================================================

Write-Host ""
Write-Host "========================================================================"
Write-Host "  Adding Python to System PATH"
Write-Host "========================================================================"
Write-Host ""

# Detect Python installation path
$pythonPath = "C:\Users\ryair\AppData\Local\Python\bin"

# Check if Python exists at this path
if (-not (Test-Path "$pythonPath\python.exe")) {
    Write-Host "ERROR: Python not found at $pythonPath" -ForegroundColor Red
    Write-Host "Please update `$pythonPath in this script to match your installation."
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "Found Python at: $pythonPath"
Write-Host ""

# Check if running as administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "ERROR: This script requires administrator privileges." -ForegroundColor Red
    Write-Host "Right-click PowerShell and select 'Run as administrator', then run this script again."
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

# Get current system PATH
$currentPath = [Environment]::GetEnvironmentVariable("Path", "Machine")

# Check if Python is already in PATH
if ($currentPath -like "*$pythonPath*") {
    Write-Host "Python is already in system PATH!" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Test with: python --version"
    Write-Host ""
} else {
    # Add Python to system PATH
    Write-Host "Adding to system PATH..."
    $newPath = $currentPath + ";" + $pythonPath
    [Environment]::SetEnvironmentVariable("Path", $newPath, "Machine")
    
    Write-Host ""
    Write-Host "SUCCESS! Python has been added to system PATH." -ForegroundColor Green
    Write-Host ""
    Write-Host "IMPORTANT: You must restart your command prompt for changes to take effect." -ForegroundColor Yellow
    Write-Host "Close all cmd/PowerShell windows and open a new one."
    Write-Host ""
    Write-Host "After restarting, test with: python --version"
    Write-Host ""
}

Read-Host "Press Enter to exit"
