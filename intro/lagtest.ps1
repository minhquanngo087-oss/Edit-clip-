# Helpers for the Minecraft + OBS lag test (dot-source it: . .\lagtest.ps1).
#   Snap <png>        screenshot of the primary screen
#   Focus <title>     bring the window whose title contains <title> to the front
#   Key <vk> [ms]     tap a key (or hold it for ms); Down/Up <vk> hold and release
#   Mouse <dx> <dy>   relative mouse move (turns the camera while the cursor is grabbed)
#   Perf <csv> <sec>  every 2 s: CPU, free RAM, paging, javaw/OBS memory, GPU 3D + video-encode load
Add-Type -AssemblyName System.Drawing, System.Windows.Forms
Add-Type @'
using System; using System.Runtime.InteropServices;
public class W {
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, int dx, int dy, uint d, UIntPtr extra);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern uint MapVirtualKey(uint code, uint mapType);
  [DllImport("user32.dll")] public static extern short VkKeyScan(char ch);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, System.Text.StringBuilder s, int n);
}
'@
[void][W]::SetProcessDPIAware()   # the screen is scaled 150%: without this Snap only captures the top-left 1280x800
function FrontTitle { $sb = New-Object System.Text.StringBuilder 256; [void][W]::GetWindowText([W]::GetForegroundWindow(), $sb, 256); $sb.ToString() }
function Snap($path) {
  $b = [System.Windows.Forms.SystemInformation]::PrimaryMonitorSize; $bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
  $g = [System.Drawing.Graphics]::FromImage($bmp); $g.CopyFromScreen(0, 0, 0, 0, $bmp.Size); $bmp.Save($path); $g.Dispose(); $bmp.Dispose()
}
function Focus($title) {
  # Windows refuses SetForegroundWindow while another app owns the keyboard; a tap on Alt lifts that lock. Retry until the game is in front.
  $p = Get-Process | Where-Object { $_.MainWindowTitle -like "*$title*" } | Select-Object -First 1
  if (-not $p) { return "no window '$title'" }
  for ($k = 0; $k -lt 6; $k++) {
    [W]::keybd_event(0x12, 0, 0, [UIntPtr]::Zero); [W]::keybd_event(0x12, 0, 2, [UIntPtr]::Zero)
    [void][W]::ShowWindow($p.MainWindowHandle, 9); [void][W]::SetForegroundWindow($p.MainWindowHandle); Start-Sleep -Milliseconds 500
    if ((FrontTitle) -like "*$title*") { break }
  }
  FrontTitle
}
function Down($vk) { [W]::keybd_event([byte]$vk, [byte][W]::MapVirtualKey($vk, 0), 0, [UIntPtr]::Zero) }
function Up($vk)   { [W]::keybd_event([byte]$vk, [byte][W]::MapVirtualKey($vk, 0), 2, [UIntPtr]::Zero) }
function Key($vk, $ms = 60) { Down $vk; Start-Sleep -Milliseconds $ms; Up $vk }
function TypeText($text) {
  foreach ($c in $text.ToCharArray()) {
    $r = [W]::VkKeyScan($c); $vk = $r -band 0xFF; $sh = ($r -shr 8) -band 1
    if ($sh) { Down 0x10 }; Key $vk 35; if ($sh) { Up 0x10 }; Start-Sleep -Milliseconds 55
  }
}
function Mouse($dx, $dy) { [W]::mouse_event(1, $dx, $dy, 0, [UIntPtr]::Zero) }   # MOUSEEVENTF_MOVE
function Perf($csv, $sec) {
  "t,cpu_pct,free_mb,pages_per_s,java_ws_mb,java_cpu_pct,obs_cpu_pct,gpu3d_java,gpu3d_total,gpu_enc_total,cpu_perf_pct" | Set-Content $csv
  $n = [Environment]::ProcessorCount; $end = (Get-Date).AddSeconds($sec)
  while ((Get-Date) -lt $end) {
    $jp = (Get-Process javaw -ErrorAction SilentlyContinue | Sort-Object WorkingSet64 -Descending | Select-Object -First 1)
    $op = (Get-Process obs64 -ErrorAction SilentlyContinue | Select-Object -First 1)
    $c = (Get-Counter '\Processor(_Total)\% Processor Time', '\Memory\Available MBytes', '\Memory\Pages/sec', '\GPU Engine(*)\Utilization Percentage', '\Processor Information(_Total)\% Processor Performance' -ErrorAction SilentlyContinue).CounterSamples
    $cpu = ($c | Where-Object Path -like '*processor(_total)*').CookedValue; $free = ($c | Where-Object Path -like '*available mbytes*').CookedValue
    $pg = ($c | Where-Object Path -like '*pages/sec*').CookedValue; $perfp = ($c | Where-Object Path -like '*processor performance*').CookedValue; $gpu = $c | Where-Object Path -like '*gpu engine*'
    $g3j = if ($jp) { ($gpu | Where-Object { $_.InstanceName -like "pid_$($jp.Id)_*engtype_3D" } | Measure-Object CookedValue -Sum).Sum } else { 0 }
    $g3t = ($gpu | Where-Object { $_.InstanceName -like '*engtype_3D' } | Measure-Object CookedValue -Sum).Sum
    $ge = ($gpu | Where-Object { $_.InstanceName -like '*engtype_VideoEncode' } | Measure-Object CookedValue -Sum).Sum
    $jc = if ($jp) { (Get-Counter "\Process(javaw*)\% Processor Time" -ErrorAction SilentlyContinue).CounterSamples | Measure-Object CookedValue -Sum | ForEach-Object { $_.Sum / $n } } else { 0 }
    $oc = if ($op) { (Get-Counter "\Process(obs64*)\% Processor Time" -ErrorAction SilentlyContinue).CounterSamples | Measure-Object CookedValue -Sum | ForEach-Object { $_.Sum / $n } } else { 0 }
    ('{0:HH:mm:ss},{1:F0},{2:F0},{3:F0},{4},{5:F0},{6:F0},{7:F0},{8:F0},{9:F0},{10:F0}' -f (Get-Date), $cpu, $free, $pg, $(if ($jp) { [int]($jp.WorkingSet64 / 1MB) } else { 0 }), $jc, $oc, $g3j, $g3t, $ge, $perfp) | Add-Content $csv
  }
}

function Perf1($csv, $sec) {
  "t,pages,page_reads,page_writes,avail_mb,java_faults,java_cpu,defender_cpu,total_cpu" | Set-Content $csv
  $paths = '\Memory\Pages/sec', '\Memory\Page Reads/sec', '\Memory\Page Writes/sec', '\Memory\Available MBytes', '\Process(javaw*)\Page Faults/sec', '\Process(javaw*)\% Processor Time', '\Process(MsMpEng*)\% Processor Time', '\Processor(_Total)\% Processor Time'
  Get-Counter -Counter $paths -SampleInterval 1 -MaxSamples $sec -ErrorAction SilentlyContinue | ForEach-Object {
    $s = $_.CounterSamples; $v = { param($p) ($s | Where-Object Path -like $p | Measure-Object CookedValue -Sum).Sum }
    ('{0:HH:mm:ss},{1:F0},{2:F0},{3:F0},{4:F0},{5:F0},{6:F0},{7:F0},{8:F0}' -f $_.Timestamp, (& $v '*\pages/sec'), (& $v '*page reads/sec'), (& $v '*page writes/sec'), (& $v '*available mbytes'), (& $v '*javaw*page faults/sec'), (& $v '*javaw*% processor time'), (& $v '*msmpeng*% processor time'), (& $v '*_total)\% processor time')) | Add-Content $csv
  }
}
