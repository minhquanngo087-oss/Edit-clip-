# One complete lag run: fresh world -> launch Minecraft -> fly straight for $Seconds while OBS records -> save all measurements.
#   powershell -File lagrun.ps1 -Label baseline [-JvmExtra "-Xmx4096M ..."] [-Seconds 100]
# Output in tmp_b/lag/<Label>_*: gc log, perf csv, OBS recording path. Run lag_analyze.py afterwards.
param([string]$Label = "run", [string]$JvmExtra = $env:LAG_JVM, [int]$Seconds = 100, [switch]$NoObs)   # -NoObs: OBS closed, freezes measured by fpsgrab.py screen grabs   # flags come via $env:LAG_JVM: a value starting with '-' is read as a parameter name
$here = Split-Path -Parent $MyInvocation.MyCommand.Path; . "$here\lagtest.ps1"
$T = "$here\tmp_b\lag"; New-Item -ItemType Directory -Force $T | Out-Null
$py = "$here\..\..\.venv\Scripts\python.exe"
$I = "$env:APPDATA\PrismLauncher\instances\Lucky World Invasion"; $M = if (Test-Path "$I\minecraft") { "$I\minecraft" } else { "$I\.minecraft" }

if ((Get-CimInstance Win32_Battery).BatteryStatus -eq 1) { "ABORT: laptop is on battery (BatteryStatus=1), plug the charger in first"; return }   # battery runs are not comparable
Get-Process javaw, prismlauncher -ErrorAction SilentlyContinue | Stop-Process -Force; Start-Sleep -Seconds 4
& $py -I "$here\prep_world.py"
Remove-Item "$T\${Label}_gc.log", "$T\${Label}_perf.csv" -ErrorAction SilentlyContinue
if ($NoObs) { Get-Process obs64 -ErrorAction SilentlyContinue | Stop-Process -Force }
if (-not $NoObs -and -not (Get-Process obs64 -ErrorAction SilentlyContinue)) {
  Start-Process "C:\Program Files\obs-studio\bin\64bit\obs64.exe" -WorkingDirectory "C:\Program Files\obs-studio\bin\64bit" -ArgumentList '--minimize-to-tray', '--disable-shutdown-check'; Start-Sleep -Seconds 10
}
$launch = Get-Date
# Prism splits JvmArgs on spaces, so the GC log must live in a path without spaces; it is copied next to the other files afterwards
Remove-Item "C:\Users\Public\lag_${Label}_gc.log" -ErrorAction SilentlyContinue
& $py -I "$here\setcfg.py" jvm "$JvmExtra -Xlog:gc:file=C:/Users/Public/lag_${Label}_gc.log:uptime,level,tags" | Out-Null
Start-Process "$env:LOCALAPPDATA\Programs\PrismLauncher\prismlauncher.exe" -ArgumentList '-l', '"Lucky World Invasion"', '-w', 'LagTest'
# record the real java command line (flags applied?) and the JVM start time (GC log uses uptime)
$jw = $null; for ($k = 0; $k -lt 60 -and -not $jw; $k++) { Start-Sleep -Seconds 2; $jw = Get-CimInstance Win32_Process -Filter "Name='javaw.exe'" | Sort-Object WorkingSetSize -Descending | Select-Object -First 1 }
if ($jw) { "start=$($jw.CreationDate.ToString('HH:mm:ss'))`n$($jw.CommandLine)" | Set-Content "$T\${Label}_java.txt" }
# the integrated server never prints 'Done'; the player joining is logged as 'logged in with entity'
$log = "$M\logs\latest.log"; $ready = $false
while (((Get-Date) - $launch).TotalSeconds -lt 600) {
  Start-Sleep -Seconds 5
  if ((Test-Path $log) -and (Get-Item $log).LastWriteTime -gt $launch -and (Select-String -Path $log -Pattern 'logged in with entity' -Quiet)) { $ready = $true; break }
}
if (-not $ready) { "FAILED: world not ready after 10 min"; return }
"world ready after {0:N0}s" -f ((Get-Date) - $launch).TotalSeconds
Start-Sleep -Seconds 25                                    # let the first chunks and the window settle
Focus 'Lucky World' | Out-Null; Start-Sleep -Seconds 1
if ((FrontTitle) -notlike '*Lucky World*') { "ABORT: front window is '$(FrontTitle)'"; return }
Key 0x72 80; Start-Sleep -Milliseconds 500                 # F3: fps + GPU counter on screen (read back from the recording)
$vids = "C:\Users\acer\Videos\OTA"; $before = @(Get-ChildItem $vids -Filter *.mp4 | Select-Object -ExpandProperty Name)
Start-Process powershell -WindowStyle Hidden -ArgumentList '-NoProfile', '-Command', ". '$here\lagtest.ps1'; Perf '$T\${Label}_perf.csv' $($Seconds + 12)"
Start-Process powershell -WindowStyle Hidden -ArgumentList '-NoProfile', '-Command', ". '$here\lagtest.ps1'; Perf1 '$T\${Label}_perf1.csv' $($Seconds + 12)"
Start-Process powershell -WindowStyle Hidden -ArgumentList '-NoProfile', '-File', "`"$here\gpumem.ps1`"", "`"$T\${Label}_gpumem.csv`"", ($Seconds + 12)
$jp = (Get-Process javaw -ErrorAction SilentlyContinue | Sort-Object WorkingSet64 -Descending | Select-Object -First 1).Id
Remove-Item "$T\${Label}_stacks.txt" -ErrorAction SilentlyContinue
Start-Process powershell -WindowStyle Hidden -ArgumentList '-NoProfile', '-File', "`"$here\stacks.ps1`"", $jp, "`"$T\${Label}_stacks.txt`"", ($Seconds + 8)   # paths hold spaces: quote them
Start-Sleep -Seconds 2
if ($NoObs) { Start-Process $py -WindowStyle Hidden -ArgumentList '-I', "`"$here\fpsgrab.py`"", "`"$T\${Label}_grab.txt`"", ($Seconds + 3) } else { Key 0x78 }   # F9: OBS records
Start-Sleep -Seconds 3
$t0 = Get-Date; $ok = $true; Down 0x57                     # fly forward
for ($i = 1; ((Get-Date) - $t0).TotalSeconds -lt $Seconds; $i++) {
  if ((FrontTitle) -notlike '*Lucky World*') { "ABORT at step ${i}: front window is '$(FrontTitle)'"; $ok = $false; break }
  if ($i % 4 -eq 0) { Mouse $(if ($i % 8 -eq 0) { -300 } else { 300 }) 0 }   # slalom so we do not leave the loaded area in a straight line
  Start-Sleep -Milliseconds 1000
}
Up 0x57; if (-not $NoObs) { Key 0x78 }; Start-Sleep -Seconds 5   # stop recording
$new = Get-ChildItem $vids -Filter *.mp4 | Where-Object { $before -notcontains $_.Name } | Select-Object -First 1
if ($new) { $new.FullName | Set-Content "$T\${Label}_video.txt" }
"run '$Label' done ok=$ok video=$(if ($new) { $new.Name } else { 'NONE' }) at $(Get-Date -Format HH:mm:ss)"
Get-Process javaw -ErrorAction SilentlyContinue | Stop-Process -Force   # world is a throw-away copy
Start-Sleep -Seconds 2; Copy-Item "C:\Users\Public\lag_${Label}_gc.log" "$T\${Label}_gc.log" -ErrorAction SilentlyContinue
