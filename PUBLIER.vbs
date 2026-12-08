Option Explicit
Dim fs, sh, root, command
Set fs=CreateObject("Scripting.FileSystemObject")
Set sh=CreateObject("WScript.Shell")
root=fs.GetParentFolderName(WScript.ScriptFullName)
command="powershell.exe -NoLogo -NoProfile -STA -ExecutionPolicy Bypass -WindowStyle Hidden -File " & Chr(34) & root & "\_moteur\Publication_V100.ps1" & Chr(34)
sh.Run command,0,False
