@echo off
setlocal
set "CM_ROOT=%~dp0"
if "%CM_ROOT:~-1%"=="\" set "CM_ROOT=%CM_ROOT:~0,-1%"

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$ErrorActionPreference = 'Stop';" ^
  "$root = $env:CM_ROOT;" ^
  "$vbsName = ([string][char]0x542F) + ([string][char]0x52A8) + ' Column math.vbs';" ^
  "$vbsPath = Join-Path $root $vbsName;" ^
  "if (-not (Test-Path -LiteralPath $vbsPath)) { throw ('Launcher script not found: ' + $vbsPath) };" ^
  "$assetsDir = Join-Path $root 'fused_math_app\assets';" ^
  "$srcDll = Join-Path $assetsDir 'column_math_icon.dll';" ^
  "$srcIco = Join-Path $assetsDir 'column_math_234.ico';" ^
  "$iconDir = Join-Path $env:LOCALAPPDATA 'ColumnMath';" ^
  "New-Item -ItemType Directory -Force -Path $iconDir | Out-Null;" ^
  "if (Test-Path -LiteralPath $srcDll) { $iconDst = Join-Path $iconDir 'column_math_icon.dll'; Copy-Item -Force -LiteralPath $srcDll -Destination $iconDst } elseif (Test-Path -LiteralPath $srcIco) { $iconDst = Join-Path $iconDir 'column_math_234.ico'; Copy-Item -Force -LiteralPath $srcIco -Destination $iconDst } else { throw ('Icon file not found in: ' + $assetsDir) };" ^
  "$desktop = [Environment]::GetFolderPath('Desktop');" ^
  "$lnkPath = Join-Path $desktop 'Column math.lnk';" ^
  "if (Test-Path -LiteralPath $lnkPath) { Remove-Item -Force -LiteralPath $lnkPath };" ^
  "$wsh = New-Object -ComObject WScript.Shell;" ^
  "$sc = $wsh.CreateShortcut($lnkPath);" ^
  "$sc.TargetPath = Join-Path $env:SystemRoot 'System32\wscript.exe';" ^
  "$sc.Arguments = '\"' + $vbsPath + '\"';" ^
  "$sc.WorkingDirectory = $root;" ^
  "$sc.IconLocation = $iconDst + ',0';" ^
  "$sc.Save();" ^
  "Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public class CmShellNotify { [DllImport(\"shell32.dll\")] public static extern void SHChangeNotify(int e, int f, IntPtr a, IntPtr b); }';" ^
  "[CmShellNotify]::SHChangeNotify(0x08000000, 0x0000, [IntPtr]::Zero, [IntPtr]::Zero);" ^
  "Write-Host ('[OK] Desktop shortcut created: ' + $lnkPath) -ForegroundColor Green;" ^
  "Write-Host ('[OK] Icon cached at: ' + $iconDst) -ForegroundColor Green;"

if errorlevel 1 (
  echo.
  echo [ERROR] Failed to create desktop shortcut.
)
echo.
pause
