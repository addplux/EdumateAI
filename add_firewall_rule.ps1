# Add Windows Firewall Rule for Python Backend Server
# Run this script as Administrator

Write-Host "Adding Windows Firewall rule for Python Backend Server (Port 8000)..." -ForegroundColor Cyan

try {
    # Add firewall rule for port 8000
    New-NetFirewallRule `
        -DisplayName "Python Backend Server - Port 8000" `
        -Direction Inbound `
        -LocalPort 8000 `
        -Protocol TCP `
        -Action Allow `
        -Profile Any `
        -Enabled True
    
    Write-Host "✅ Firewall rule added successfully!" -ForegroundColor Green
    Write-Host ""
    Write-Host "You can now access the backend from the network at:" -ForegroundColor Yellow
    Write-Host "  http://192.168.8.101:8000" -ForegroundColor White
    Write-Host ""
    Write-Host "Test the connection with:" -ForegroundColor Yellow
    Write-Host "  curl http://192.168.8.101:8000/health" -ForegroundColor White
    
} catch {
    Write-Host "❌ Failed to add firewall rule: $_" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please run this script as Administrator:" -ForegroundColor Yellow
    Write-Host "  1. Right-click PowerShell" -ForegroundColor White
    Write-Host "  2. Select 'Run as Administrator'" -ForegroundColor White
    Write-Host "  3. Run: .\add_firewall_rule.ps1" -ForegroundColor White
    exit 1
}
