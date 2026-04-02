# Stop Script for Cinema Map Project

Write-Host "Stopping Cinema Map Project..." -ForegroundColor Yellow

# Function to kill process by port
function Stop-ProcessByPort {
    param([int]$Port, [string]$Name)
    
    # Get all processes listening on this port
    $connections = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue
    
    if ($connections) {
        # Get unique PIDs associated with this port
        $pidsToKill = $connections | Select-Object -ExpandProperty OwningProcess -Unique
        
        foreach ($procId in $pidsToKill) {
            # Skip system processes just in case
            if ($procId -gt 4) {
                $process = Get-Process -Id $procId -ErrorAction SilentlyContinue
                if ($process) {
                    Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue
                    Write-Host "Stopped $Name (Port $Port, PID $procId)" -ForegroundColor Green
                }
            }
        }
    }
    else {
        Write-Host "$Name (Port $Port) is not running" -ForegroundColor Gray
    }
}

# Stop Backend (Port 8001)
Stop-ProcessByPort -Port 8001 -Name "Django Backend"

# Stop Frontend (Port 5173)
Stop-ProcessByPort -Port 5173 -Name "Vite Frontend"

Write-Host "Done. Services stopped." -ForegroundColor Cyan
Start-Sleep -Seconds 2
