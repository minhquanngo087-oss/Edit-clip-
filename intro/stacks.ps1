# Every ~second: jstack the game and keep the top of the Render thread and Server thread stacks (+ how many threads are RUNNABLE).
#   powershell -File stacks.ps1 <javaw pid> <out file> <seconds>
param([int]$ProcId, [string]$Out, [int]$Seconds)
$jstack = "$env:APPDATA\PrismLauncher\java\java-runtime-gamma\bin\jstack.exe"
$end = (Get-Date).AddSeconds($Seconds)
Add-Content $Out "=== START pid=$ProcId"
while ((Get-Date) -lt $end) {
  $t = Get-Date -Format "HH:mm:ss.fff"
  $dump = (& $jstack $ProcId 2>&1) -join "`n"
  if ($dump -notmatch '"Render thread"') { Add-Content $Out "=== $t ERR no Render thread in jstack output: $($dump.Substring(0, [Math]::Min(200, $dump.Length)))"; Start-Sleep -Seconds 1; continue }
  $blocks = $dump -split "(?m)^\s*$"
  $run = ([regex]::Matches($dump, "java.lang.Thread.State: RUNNABLE")).Count
  $keep = $blocks | Where-Object { $_ -match '^\s*"(Render thread|Server thread)"' } | ForEach-Object { ($_ -split "`n" | Select-Object -First 16) -join "`n" }
  Add-Content $Out "=== $t runnable=$run`n$($keep -join "`n--`n")"
}
