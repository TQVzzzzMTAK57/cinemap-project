# Quick Start Script for Cinema Map Project

Write-Host "🎬 Cinema Map Project - Quick Start" -ForegroundColor Cyan
Write-Host "====================================`n" -ForegroundColor Cyan

# Check if backend is already running
$backendRunning = Get-NetTCPConnection -LocalPort 8001 -ErrorAction SilentlyContinue
if ($backendRunning) {
    Write-Host "✅ Backend already running on port 8001" -ForegroundColor Green
}
else {
    Write-Host "🚀 Starting Django backend..." -ForegroundColor Yellow
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\backend'; python manage.py runserver 8001"
    Start-Sleep -Seconds 3
    Write-Host "✅ Backend started on http://localhost:8001" -ForegroundColor Green
}

# Check if frontend is already running
$frontendRunning = Get-NetTCPConnection -LocalPort 5173 -ErrorAction SilentlyContinue
if ($frontendRunning) {
    Write-Host "✅ Frontend already running on port 5173" -ForegroundColor Green
}
else {
    Write-Host "🚀 Starting Vite frontend..." -ForegroundColor Yellow
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\frontend'; npm run dev"
    Start-Sleep -Seconds 5
    Write-Host "✅ Frontend started on http://localhost:5173" -ForegroundColor Green
}

Write-Host "`n✨ Application is ready!" -ForegroundColor Green
Write-Host "📍 Frontend: http://localhost:5173" -ForegroundColor Cyan
Write-Host "📍 Backend API: http://localhost:8001/api/cinemas/" -ForegroundColor Cyan
Write-Host "`n🌐 Opening browser..." -ForegroundColor Yellow

Start-Sleep -Seconds 2
Start-Process "http://localhost:5173"

Write-Host "`n✅ Done! The application should open in your browser." -ForegroundColor Green
Write-Host "Press any key to exit this script (servers will keep running)..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
