# Once a second: GPU memory (MB) of the whole adapter and of the java process, dedicated (512 MB carve-out) vs shared (system RAM).
#   powershell -File gpumem.ps1 <out.csv> <seconds>
param([string]$Out, [int]$Seconds)
"t,adapter_dedicated_mb,adapter_shared_mb,java_dedicated_mb,java_shared_mb,free_mb" | Set-Content $Out
$end = (Get-Date).AddSeconds($Seconds)
while ((Get-Date) -lt $end) {
  $jp = (Get-Process javaw -ErrorAction SilentlyContinue | Sort-Object WorkingSet64 -Descending | Select-Object -First 1).Id
  $s = (Get-Counter '\GPU Adapter Memory(*)\Dedicated Usage', '\GPU Adapter Memory(*)\Shared Usage', '\GPU Process Memory(*)\Dedicated Usage', '\GPU Process Memory(*)\Shared Usage' -ErrorAction SilentlyContinue).CounterSamples
  $sum = { param($path, $pid_) ($s | Where-Object { $_.Path -like $path -and ($null -eq $pid_ -or $_.InstanceName -like "pid_${pid_}_*") } | Measure-Object CookedValue -Sum).Sum / 1MB }
  $free = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1KB
  "{0:HH:mm:ss},{1:F0},{2:F0},{3:F0},{4:F0},{5:F0}" -f (Get-Date), (& $sum '*adapter memory*dedicated usage' $null), (& $sum '*adapter memory*shared usage' $null), (& $sum '*process memory*dedicated usage' $jp), (& $sum '*process memory*shared usage' $jp), $free | Add-Content $Out
}
