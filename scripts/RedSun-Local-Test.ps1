# Run with Windows PowerShell 5.1+ on your own interactive desktop.
[CmdletBinding()]
param([string]$EngineDir, [string]$DataDir, [string]$Cell = 'Seyda Neen', [switch]$PrepareOnly)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
function Pick-Folder([string]$Message) {
    $d = New-Object System.Windows.Forms.FolderBrowserDialog
    $d.Description = $Message
    try {
        if ($d.ShowDialog() -ne [System.Windows.Forms.DialogResult]::OK) { throw 'Selection cancelled.' }
        return $d.SelectedPath
    } finally { $d.Dispose() }
}
function Hash([string]$p) { (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() }
function ConfigPath([string]$p) { '"' + $p.Replace('\','/').Replace('&','&&') + '"' }
if (!$EngineDir) { $EngineDir = Pick-Folder 'Select the RedSun folder containing openmw.exe' }
if (!$DataDir) { $DataDir = Pick-Folder 'Select the original Morrowind Data Files folder' }
$EngineDir = (Resolve-Path -LiteralPath $EngineDir).Path
$DataDir = (Resolve-Path -LiteralPath $DataDir).Path
$exe = Join-Path $EngineDir 'openmw.exe'
$expected = '0fa10baba3d8d8b34462f701654b77475a8df3612ba1c6889f01406ce441a52c'
if ((Hash $exe) -ne $expected) { throw 'Selected executable does not match the supplied RedSun reference build.' }
foreach ($n in 'Morrowind.esm','Morrowind.bsa') {
    if (!(Test-Path -LiteralPath (Join-Path $DataDir $n) -PathType Leaf)) { throw "Missing $n" }
}
$sourceCfg = Join-Path $EngineDir 'openmw.cfg'
$fallbacks = @(Get-Content -LiteralPath $sourceCfg | Where-Object { $_ -match '^\s*fallback\s*=' })
if (!$fallbacks.Count) { throw 'No fallback settings in engine openmw.cfg.' }
$root = Join-Path $env:LOCALAPPDATA ('Morrowind-Mod\Tests\RedSun-' + [Guid]::NewGuid().ToString('N'))
$engine = Join-Path $root 'engine'
$profile = Join-Path $root 'profile'
$user = Join-Path $root 'userdata'
$data = Join-Path $root 'game-data'
$evidence = Join-Path $root 'evidence'
foreach ($dir in $engine,$profile,$user,$data,$evidence,(Join-Path $user 'data')) {
    New-Item -ItemType Directory -Path $dir -Force | Out-Null
}
Get-ChildItem -LiteralPath $EngineDir -File | Where-Object {
    $_.Extension -eq '.dll' -or $_.Name -in 'openmw.exe','defaults.bin','gamecontrollerdb.txt'
} | Copy-Item -Destination $engine
foreach ($n in 'osgPlugins-3.6.5','platforms','imageformats','iconengines','styles') {
    $p = Join-Path $EngineDir $n
    if (Test-Path -LiteralPath $p -PathType Container) { Copy-Item -LiteralPath $p -Destination $engine -Recurse }
}
$res = Join-Path $EngineDir 'resources'
if ((Test-Path -LiteralPath (Join-Path $res 'vfs')) -and (Test-Path -LiteralPath (Join-Path $res 'vfs-mw'))) {
    Copy-Item -LiteralPath $res -Destination $engine -Recurse
} else {
    $seven = Join-Path $env:ProgramFiles '7-Zip\7z.exe'
    if (!(Test-Path -LiteralPath $seven)) { $seven = (Get-Command 7z.exe -ErrorAction Stop).Source }
    & $seven x -y "-o$engine" (Join-Path $EngineDir 'resources.7z') | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Engine resources extraction failed.' }
}
$res = Join-Path $engine 'resources'
foreach ($n in 'vfs','vfs-mw') {
    if (!(Test-Path -LiteralPath (Join-Path $res $n) -PathType Container)) { throw "Missing resources/$n" }
}
foreach ($n in 'OpenAL32.dll','SDL2.dll','MyGUIEngine.dll','osg.dll','osgViewer.dll','OpenThreads.dll','avcodec-62.dll') {
    if (!(Test-Path -LiteralPath (Join-Path $engine $n))) { throw "Missing $n" }
}
foreach ($n in 'MSVCP140.dll','VCRUNTIME140.dll','VCRUNTIME140_1.dll') {
    if (!(Test-Path -LiteralPath (Join-Path $engine $n)) -and !(Test-Path -LiteralPath (Join-Path "$env:SystemRoot\System32" $n))) { throw "Microsoft Visual C++ x64 runtime missing: $n" }
}
foreach ($n in 'Morrowind.esm','Morrowind.bsa') { Copy-Item -LiteralPath (Join-Path $DataDir $n) -Destination $data }
$hashes = [ordered]@{engine_sha256 = Hash (Join-Path $engine 'openmw.exe'); game_esm_sha256 = Hash (Join-Path $data 'Morrowind.esm'); game_bsa_sha256 = Hash (Join-Path $data 'Morrowind.bsa'); requested_cell = $Cell}
$hashes['matches_supplied_game_backup'] = ($hashes.game_esm_sha256 -eq '5c3c8c2cbd20e25901b59b3ece33d36b7ef0e3d60ad8d11828bcc61a5ead1647' -and $hashes.game_bsa_sha256 -eq '3dcd5e6bfa08245521a53374bf733ee5c920df49103898a15aa31144ad64cf48')
$utf8 = New-Object System.Text.UTF8Encoding($false)
$localCfg = @('config=' + (ConfigPath $profile); 'user-data=' + (ConfigPath $user); 'data-local=' + (ConfigPath (Join-Path $user 'data')); 'resources=' + (ConfigPath $res)) + $fallbacks
[IO.File]::WriteAllLines((Join-Path $engine 'openmw.cfg'), [string[]]$localCfg, $utf8)
$testCfg = @('replace=data'; 'replace=content'; 'replace=fallback-archive'; 'encoding=win1252'; 'data=' + (ConfigPath (Join-Path $res 'vfs-mw')); 'data=' + (ConfigPath $data); 'fallback-archive=Morrowind.bsa'; 'content=Morrowind.esm')
[IO.File]::WriteAllLines((Join-Path $profile 'openmw.cfg'), [string[]]$testCfg, $utf8)
[IO.File]::WriteAllText((Join-Path $profile 'settings.cfg'), "[Video]" + [Environment]::NewLine + "resolution x = 1280" + [Environment]::NewLine + "resolution y = 720" + [Environment]::NewLine + "fullscreen = false" + [Environment]::NewLine + "framerate limit = 30" + [Environment]::NewLine + "[General]" + [Environment]::NewLine + "screenshot format = png" + [Environment]::NewLine, $utf8)
$hashes['result'] = 'STAGED_NOT_EXECUTED'
$report = Join-Path $evidence 'result.json'
$hashes | ConvertTo-Json | Set-Content -LiteralPath $report -Encoding UTF8
Write-Host "Isolated test: $root"
if ($PrepareOnly) { return }
Write-Host 'When the game loads, press F12 for a genuine screenshot, then exit normally.'
Push-Location $engine
try {
    & (Join-Path $engine 'openmw.exe') --replace config --config $profile --user-data $user --data-local (Join-Path $user 'data') --resources $res --skip-menu --start $Cell --no-sound | Out-Null
    $hashes['exit_code'] = $LASTEXITCODE
} finally { Pop-Location }
$shots = @(Get-ChildItem -LiteralPath $user -Filter '*.png' -Recurse -File | Where-Object { $_.Length -gt 1024 })
foreach ($shot in $shots) { Copy-Item -LiteralPath $shot.FullName -Destination $evidence }
$hashes['screenshot_count'] = $shots.Count
$hashes['result'] = if ($shots.Count -gt 0) { 'SCREENSHOT_CAPTURED_REVIEW_REQUIRED' } else { 'NO_SCREENSHOT_UNVERIFIED' }
$hashes | ConvertTo-Json | Set-Content -LiteralPath $report -Encoding UTF8
Start-Process explorer.exe -ArgumentList ('"' + $evidence + '"')
Write-Host "Return screenshot(s) and result.json only. Do not upload the game-data or engine folders."
