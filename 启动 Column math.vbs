Option Explicit
Dim fso, sh, rootDir, launcherPy, pyCmd
Set fso = CreateObject("Scripting.FileSystemObject")
Set sh = CreateObject("WScript.Shell")

rootDir = fso.GetParentFolderName(WScript.ScriptFullName)
launcherPy = fso.BuildPath(rootDir, "fused_math_app\launcher.py")

' 优先静默调用 pythonw.exe，完全不弹出黑色终端窗口
On Error Resume Next
sh.Run "pythonw.exe """ & launcherPy & """", 0, False
If Err.Number <> 0 Then
    Err.Clear
    sh.Run "python.exe """ & launcherPy & """", 0, False
End If
On Error GoTo 0
