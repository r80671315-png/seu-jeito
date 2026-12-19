param([string]$Titulo = "Escolha a pasta")
[Console]::OutputEncoding = [Text.Encoding]::UTF8
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class Frente {
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
    public static void Trazer(IntPtr h) {
        keybd_event(0x12, 0, 0, UIntPtr.Zero);
        keybd_event(0x12, 0, 2, UIntPtr.Zero);
        SetForegroundWindow(h);
    }
}
"@
$dono = New-Object System.Windows.Forms.Form
$dono.TopMost = $true
$dono.ShowInTaskbar = $false
$dono.FormBorderStyle = 'None'
$dono.StartPosition = 'CenterScreen'
$dono.Size = New-Object System.Drawing.Size(1,1)
$dono.Opacity = 0
$dono.Show()
[Frente]::Trazer($dono.Handle)
$dono.Activate()
$dlg = New-Object System.Windows.Forms.FolderBrowserDialog
$dlg.Description = $Titulo
$dlg.ShowNewFolderButton = $true
if ($dlg.ShowDialog($dono) -eq 'OK') { $dlg.SelectedPath }
$dono.Close()
