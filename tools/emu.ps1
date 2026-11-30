param(
    [Parameter(Mandatory)][ValidateSet('start', 'stop', 'status', 'ready')][string]$Command,
    [string]$Cue,
    [switch]$Visible
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$folder = Join-Path $root 'work\emulator\duckstation'
$exe = Join-Path $folder 'duckstation-qt-x64-ReleaseLTCG.exe'
$processName = [IO.Path]::GetFileNameWithoutExtension($exe)
$projectEmulators = Get-Process -Name $processName -ErrorAction SilentlyContinue |
    Where-Object { $_.Path -eq $exe -and !$_.HasExited }

if ($Command -eq 'status') {
    $projectEmulators | Select-Object Id, Path, MainWindowTitle
    return
}
if ($Command -eq 'ready') {
    $debugPort = if ($env:EBER_GDB_PORT) { [int]$env:EBER_GDB_PORT } else { 24643 }
    $readyWatch = [Diagnostics.Stopwatch]::StartNew()
    do {
        $runningInstances = @(Get-Process -Name $processName -ErrorAction SilentlyContinue |
            Where-Object { $_.Path -eq $exe -and !$_.HasExited })
        $debugListeners = @(Get-NetTCPConnection -LocalPort $debugPort -State Listen -ErrorAction SilentlyContinue |
            Where-Object { $_.OwningProcess -in $runningInstances.Id })
        if ($debugListeners.Count) {
            Write-Output "Project GDB ready on port $debugPort (PID $($debugListeners[0].OwningProcess))."
            return
        }
        Start-Sleep -Milliseconds 250
    } while ($readyWatch.Elapsed.TotalSeconds -lt 60)
    throw "No project process with a listening GDB port $debugPort was observed within sixty seconds."
}
if ($Command -eq 'stop') {
    foreach ($projectEmulator in $projectEmulators) {
        try {
            if (!$projectEmulator.HasExited) {
                Stop-Process -Id $projectEmulator.Id -ErrorAction Stop
            }
            if (!$projectEmulator.WaitForExit(10000)) {
                throw 'The project emulator did not exit within ten seconds.'
            }
        } finally {
            $projectEmulator.Dispose()
        }
    }
    return
}
if ($projectEmulators) { throw 'The Eberouge test instance is already running.' }
if (!$Cue) { $Cue = Join-Path $root 'Eberouge (Japan) (Disc 1).cue' }
$Cue = (Resolve-Path -LiteralPath $Cue).Path
$settingsPath = Join-Path $folder 'settings.ini'
if (!(Test-Path -LiteralPath $settingsPath)) {
    throw 'Install the portable DuckStation and copy tools/duckstation.ini to settings.ini.'
}
$port = if ($env:EBER_GDB_PORT) { [int]$env:EBER_GDB_PORT } else { 24643 }
if ($port -lt 1024 -or $port -gt 65535) { throw 'Invalid EBER_GDB_PORT.' }
$settings = Get-Content -LiteralPath $settingsPath -Raw
$settings = $settings -replace '(?m)^GDBServerPort\s*=\s*\d+\s*$', "GDBServerPort = $port"
$settings = $settings -replace '(?m)^OutputMuted\s*=\s*\S+', 'OutputMuted = true'
$settings = $settings -replace '(?m)^OutputVolume\s*=\s*\d+', 'OutputVolume = 0'
$settings = $settings -replace '(?m)^FastForwardVolume\s*=\s*\d+', 'FastForwardVolume = 0'
Set-Content -LiteralPath $settingsPath -Encoding ascii -NoNewline -Value $settings
$bootArgs = @('-batch', '-nofullscreen', '--', ('"' + $Cue + '"'))
if ($Visible) {
    Start-Process -FilePath $exe -WorkingDirectory $folder -ArgumentList $bootArgs -PassThru
} else {
    Start-Process -FilePath $exe -WorkingDirectory $folder -ArgumentList $bootArgs -WindowStyle Hidden -PassThru
}
