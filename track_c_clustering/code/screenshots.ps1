# Takes the screenshots of the Track C runs from real console windows. Windows only.
#
#   powershell -File track_c_clustering\code\screenshots.ps1
#   powershell -File track_c_clustering\code\screenshots.ps1 -Only run_c4_cluster_profiles
#
# run_all does not call this script, because it needs a desktop. Each console
# picture shows a command, as cmd.exe echoes it, and everything it printed.
# -Python is the folder with python.exe, relative to the repository root.

param([string[]]$Only, [string]$Python = '.venv\Scripts')

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$pythonFolder = (Resolve-Path (Join-Path $root $Python)).Path
$figures = Join-Path $root 'track_c_clustering\figures'

Add-Type -AssemblyName System.Drawing
Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System;
using System.Drawing;
using System.Runtime.InteropServices;

public static class WindowPicture {
    [StructLayout(LayoutKind.Sequential)] public struct Rect { public int Left, Top, Right, Bottom; }
    [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
    [DllImport("user32.dll")] static extern bool PrintWindow(IntPtr window, IntPtr target, uint flags);
    [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr window, out Rect rect);
    [DllImport("dwmapi.dll")] static extern int DwmGetWindowAttribute(IntPtr window, int name, out Rect rect, int size);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern IntPtr FindWindow(string type, string title);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)]
    public static extern IntPtr FindWindowEx(IntPtr parent, IntPtr after, string type, string title);

    // Saves the visible part of a window, or only one of its child windows.
    public static void Save(IntPtr window, IntPtr child, string path) {
        Rect all, part;
        GetWindowRect(window, out all);
        if (child == IntPtr.Zero) DwmGetWindowAttribute(window, 9, out part, Marshal.SizeOf(typeof(Rect)));
        else GetWindowRect(child, out part);
        using (var picture = new Bitmap(all.Right - all.Left, all.Bottom - all.Top)) {
            using (var graphics = Graphics.FromImage(picture)) {
                IntPtr target = graphics.GetHdc();
                bool done = PrintWindow(window, target, 2);
                graphics.ReleaseHdc(target);
                if (!done) throw new InvalidOperationException("The window could not be drawn");
            }
            var area = new Rectangle(part.Left - all.Left, part.Top - all.Top, part.Right - part.Left, part.Bottom - part.Top);
            using (var visible = picture.Clone(area, picture.PixelFormat)) visible.Save(path);
        }
    }
}
'@
[void][WindowPicture]::SetProcessDPIAware()

function Save-ConsolePicture([string]$Name, [string]$Module, [int]$Lines, [int]$Columns = 120) {
    $title = "Track C $Name"
    $batch = Join-Path $env:TEMP "$Name.cmd"
    @"
@mode con cols=$Columns lines=$Lines
@color F0
@cd /d "$root"
@path $pythonFolder;%PATH%
@set PYTHONWARNINGS=ignore
@prompt 464`$G`$S
@cls
python -m $Module
@title $title
@pause >nul
"@ | Out-File $batch -Encoding ascii
    $console = Start-Process conhost.exe -ArgumentList "cmd.exe /c `"$batch`"" -PassThru
    $window = [IntPtr]::Zero
    $limit = (Get-Date).AddMinutes(5)
    while ($window -eq [IntPtr]::Zero) {
        if ((Get-Date) -gt $limit) { throw "$Module did not finish within five minutes" }
        Start-Sleep -Milliseconds 300
        $window = [WindowPicture]::FindWindow('ConsoleWindowClass', $title)
    }
    Start-Sleep -Milliseconds 700
    [WindowPicture]::Save($window, [IntPtr]::Zero, (Join-Path $figures "$Name.png"))
    Stop-Process -Id $console.Id
    Remove-Item $batch
    "Wrote track_c_clustering/figures/$Name.png"
}

$consoles = @(
    @{ Name = 'run_c1_representation'; Module = 'track_c_clustering.code.representation'; Lines = 16 },
    @{ Name = 'run_c2_cluster_grid'; Module = 'track_c_clustering.code.cluster_grid'; Lines = 38 },
    @{ Name = 'run_c3_strategy_stability'; Module = 'track_c_clustering.code.strategy_stability'; Lines = 48 },
    @{ Name = 'run_c4_cluster_profiles'; Module = 'track_c_clustering.code.cluster_profiles'; Lines = 48; Columns = 200 },
    @{ Name = 'run_c5_shared_errors'; Module = 'track_c_clustering.code.shared_errors'; Lines = 40; Columns = 135 },
    @{ Name = 'run_c6_error_profiles'; Module = 'track_c_clustering.code.error_profiles'; Lines = 60; Columns = 135 }
)
foreach ($console in $consoles) {
    if (-not $Only -or $Only -contains $console.Name) { Save-ConsolePicture @console }
}
