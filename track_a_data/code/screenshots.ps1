# Takes the screenshots of Appendix C from real windows. Windows and Excel only.
#
#   powershell -File track_a_data\code\screenshots.ps1
#   powershell -File track_a_data\code\screenshots.ps1 -Only run_a3_quality
#
# run_all does not call this script, because it needs a desktop. Each console
# picture shows a command, as cmd.exe echoes it, and everything it printed.

param([string[]]$Only)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$figures = Join-Path $root 'track_a_data\figures'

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

function Save-ConsolePicture([string]$Name, [string]$Module, [int]$Lines, [string]$Options = '') {
    $title = "Track A $Name"
    $batch = Join-Path $env:TEMP "$Name.cmd"
    @"
@mode con cols=100 lines=$Lines
@color F0
@cd /d "$root"
@prompt 464`$G`$S
@cls
.venv\Scripts\python.exe -m $Module $Options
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
    "Wrote track_a_data/figures/$Name.png"
}

function Save-WorkbookPicture([string]$Name) {
    $excel = New-Object -ComObject Excel.Application
    try {
        $excel.Visible = $true
        $excel.WindowState = -4143
        $excel.Width = 900
        $excel.Height = 560
        $book = $excel.Workbooks.Open((Join-Path $root 'track_a_data\results\Data.xlsx'), 0, $true)
        foreach ($sheet in $book.Worksheets) {
            $used = $sheet.UsedRange
            '{0,-16}{1,8} rows {2,5} columns' -f $sheet.Name, ($used.Rows.Count - 1), $used.Columns.Count
        }
        $book.Worksheets.Item('modelling_data').Activate()
        Start-Sleep -Seconds 2
        $window = [IntPtr]$excel.Hwnd
        # Only the sheet: the title bar of Excel shows the name of the signed-in person.
        $sheetArea = [WindowPicture]::FindWindowEx($window, [IntPtr]::Zero, 'XLDESK', $null)
        if ($sheetArea -eq [IntPtr]::Zero) { throw 'The sheet area of Excel was not found' }
        [WindowPicture]::Save($window, $sheetArea, (Join-Path $figures "$Name.png"))
        $book.Close($false)
        "Wrote track_a_data/figures/$Name.png"
    } finally {
        $excel.Quit()
        [void][Runtime.InteropServices.Marshal]::ReleaseComObject($excel)
    }
}

$consoles = @(
    @{ Name = 'run_a1_dictionary'; Module = 'track_a_data.code.dictionary'; Lines = 30 },
    @{ Name = 'run_a2_exclusions'; Module = 'track_a_data.code.exclusions'; Lines = 18 },
    @{ Name = 'run_a3_quality'; Module = 'track_a_data.code.quality'; Lines = 20 },
    @{ Name = 'run_a4_effects'; Module = 'track_a_data.code.effects'; Lines = 34 },
    @{ Name = 'run_a5_stress'; Module = 'track_a_data.code.stress'; Lines = 47 },
    @{ Name = 'run_a6_delivery'; Module = 'track_a_data.code.delivery'; Lines = 12; Options = '--fresh' }
)
foreach ($console in $consoles) {
    if (-not $Only -or $Only -contains $console.Name) { Save-ConsolePicture @console }
}
if (-not $Only -or $Only -contains 'run_a6_workbook') { Save-WorkbookPicture 'run_a6_workbook' }
