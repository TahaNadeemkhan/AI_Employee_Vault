# setup_task_scheduler.ps1 - Setup Windows Task Scheduler for CEO Briefing
# Run as Administrator: powershell -ExecutionPolicy Bypass -File setup_task_scheduler.ps1

$VaultPath = "D:\piaic\AI_Employee_Vault"
$EnvFile = Join-Path $VaultPath ".env"
$TaskName = "AI-Employee-CEO-Briefing"
$Description = "Weekly Monday Morning CEO Briefing for AI Employee"

Write-Host "🔧 Setting up Windows Task Scheduler for CEO Briefing" -ForegroundColor Cyan
Write-Host "   Schedule: Every Monday at 8:00 AM"
Write-Host "   Vault: $VaultPath"
Write-Host ""

# Check if running as Administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")
if (-not $isAdmin) {
    Write-Host "❌ Error: This script must be run as Administrator" -ForegroundColor Red
    Write-Host "   Right-click PowerShell and 'Run as Administrator'" -ForegroundColor Yellow
    exit 1
}

# Check if task already exists
$existingTask = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
if ($existingTask) {
    Write-Host "⚠️  Task '$TaskName' already exists" -ForegroundColor Yellow
    $response = Read-Host "Replace existing task? (y/n)"
    if ($response -ne "y") {
        Write-Host "Setup cancelled." -ForegroundColor Yellow
        exit 0
    }
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    Write-Host "✅ Removed existing task" -ForegroundColor Green
}

# Create action - Run WSL with Claude Code and load .env
$action = New-ScheduledTaskAction `
    -Execute "wsl.exe" `
    -Argument "cd $VaultPath && if [ -f .env ]; then set -a; source .env; set +a; fi && claude --skill ceo-briefing" `
    -WorkingDirectory $VaultPath

# Create trigger - Every Monday at 8:00 AM
$trigger = New-ScheduledTaskTrigger `
    -Weekly `
    -DaysOfWeek Monday `
    -At 8:00AM

# Create settings
$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -RunOnlyIfNetworkAvailable `
    -MultipleInstances IgnoreNew

# Create principal (run as current user)
$principal = New-ScheduledTaskPrincipal `
    -UserId $env:USERNAME `
    -LogonType Interactive `
    -RunLevel Highest

# Register task
try {
    Register-ScheduledTask `
        -TaskName $TaskName `
        -Description $Description `
        -Action $action `
        -Trigger $trigger `
        -Settings $settings `
        -Principal $principal `
        -Force | Out-Null

    Write-Host "✅ Task Scheduler job created successfully!" -ForegroundColor Green
    Write-Host ""
    Write-Host "📅 Schedule: Every Monday at 8:00 AM" -ForegroundColor Cyan
    Write-Host "📁 Location: Task Scheduler Library > $TaskName" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "To verify:" -ForegroundColor Yellow
    Write-Host "  1. Open Task Scheduler (taskschd.msc)"
    Write-Host "  2. Find '$TaskName' in Task Scheduler Library"
    Write-Host "  3. Right-click > Run to test immediately"
    Write-Host ""
    Write-Host "To test manually:" -ForegroundColor Yellow
    Write-Host "  wsl cd $VaultPath && claude --skill ceo-briefing"
    Write-Host ""
    Write-Host "To remove:" -ForegroundColor Yellow
    Write-Host "  Task Scheduler > Right-click task > Delete"
    Write-Host "  Or run: Unregister-ScheduledTask -TaskName '$TaskName' -Confirm:`$false"
    Write-Host ""
    Write-Host "🎉 Setup complete!" -ForegroundColor Green
}
catch {
    Write-Host "❌ Error creating task: $_" -ForegroundColor Red
    exit 1
}
