# 从 ../云 抄最新的主角过来，然后打开桌宠。平时双击「打开桌宠.vbs」就行，它会悄悄跑这个。
param([string[]]$Extra = @(), [switch]$Wait)
$ErrorActionPreference = 'Stop'
$here = $PSScriptRoot
$cloud = Join-Path (Split-Path $here) '云'
try {
    $godot = @($env:GODOT, 'E:\_create_game\Godot\Godot_v4.7.1-stable_win64.exe\Godot_v4.7.1-stable_win64.exe') |
        Where-Object { $_ -and (Test-Path $_ -PathType Leaf) } | Select-Object -First 1
    if (-not $godot) { $c = Get-Command godot -ErrorAction SilentlyContinue; if ($c) { $godot = $c.Source } }
    if (-not $godot) { throw '找不到 Godot 4.7。把它的完整路径写进环境变量 GODOT 再试。' }

    $files = @('fonts\PixelFont_ui.ttf', 'fonts\PixelFont_ui.ttf.import')
    foreach ($n in 'hero_talk.gd', 'hero_words.gd', 'hero_eye.gdshader', 'i18n.gd', 'ui_theme.gd') { $files += "scripts\$n", "scripts\$n.uid" }
    $files += Get-ChildItem (Join-Path $cloud 'art\characters\hero\talk') -File | ForEach-Object { 'art\characters\hero\talk\' + $_.Name }
    $changed = -not (Test-Path (Join-Path $here '.godot\imported'))
    foreach ($f in $files) {
        $from = Join-Path $cloud $f; $to = Join-Path $here $f
        if ((Test-Path $to) -and (Get-FileHash $from).Hash -eq (Get-FileHash $to).Hash) { continue }
        New-Item -ItemType Directory -Force (Split-Path $to) | Out-Null
        Copy-Item $from $to -Force
        $changed = $true
    }
    if ($changed) {
        Start-Process $godot -ArgumentList '--headless', '--path', "`"$here`"", '--import' -WindowStyle Hidden -Wait
    }
    $a = @('--path', "`"$here`"")
    if ($Extra) { $a += '--'; $a += $Extra }
    Start-Process $godot -ArgumentList $a -Wait:$Wait
} catch {
    Add-Type -AssemblyName System.Windows.Forms
    [Windows.Forms.MessageBox]::Show("$_", '云桌宠') | Out-Null
}
