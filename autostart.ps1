# =============================
# 🧠 ModelFactory Auto-Start
# =============================

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

function Show-Toast(\) {
    \ = New-Object System.Windows.Forms.NotifyIcon
    \.Icon = [System.Drawing.SystemIcons]::Information
    \.BalloonTipTitle = "ModelFactory"
    \.BalloonTipText  = \
    \.Visible = \True
    \.ShowBalloonTip(5000)
    Start-Sleep -Seconds 6
    \.Dispose()
}

Set-Location "C:\Projects\ModelFactory"
Write-Host "🚀 Checking Docker status..."

# Start Docker if not running
\ = Get-Service com.docker.service -ErrorAction SilentlyContinue
if (-not \ -or \.Status -ne 'Running') {
    Write-Host "🐋 Starting Docker Desktop..."
    Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    Start-Sleep -Seconds 40
} else {
    Write-Host "✅ Docker already running."
}

# Launch stack
Write-Host "🔧 Starting ModelFactory containers..."
docker compose -f "C:\Projects\ModelFactory\docker-compose.yml" up -d --build

Start-Sleep -Seconds 12

# Verify MinIO dataset
docker exec -it modelfactory-minio-1 /bin/sh -c "
mc alias set local http://localhost:9000 minioadmin minioadmin123 >/dev/null 2>&1
mc ls local/ai-coding-datasets || echo '⚠️ Bucket not yet created.'
"

Show-Toast '✅ ModelFactory is now running!  (Frontend: http://localhost:3000)'
