# Sincroniza el material compartido y crea en dist\ un .zip por skill (la carpeta de la skill queda como raíz del zip)
# y un plugin con las cuatro (plugin-calificacion-integridad-academica.zip), para las apps que suben skills en Plugins.
# Uso (PowerShell): powershell -ExecutionPolicy Bypass -File .\empaquetar.ps1
$raiz = $PSScriptRoot
& (Join-Path $raiz 'verificar_compartido.ps1')
if ($LASTEXITCODE -ne 0) { Write-Host 'Se detiene: el material compartido difiere.'; exit 1 }
Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem
$dist = Join-Path $raiz 'dist'
New-Item -ItemType Directory -Force $dist | Out-Null
foreach ($s in Get-ChildItem -Directory (Join-Path $raiz 'skills')) {
    $zipRuta = Join-Path $dist ($s.Name + '.zip')
    if (Test-Path $zipRuta) { Remove-Item $zipRuta }
    $zip = [System.IO.Compression.ZipFile]::Open($zipRuta, 'Create')
    foreach ($a in Get-ChildItem $s.FullName -Recurse -File | Where-Object { $_.FullName -notmatch '__pycache__' -and $_.Extension -ne '.pyc' }) {
        # Rutas con "/" para que el zip se lea igual en cualquier sistema.
        $rel = $s.Name + '/' + $a.FullName.Substring($s.FullName.Length + 1).Replace('\', '/')
        [System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, $a.FullName, $rel) | Out-Null
    }
    $zip.Dispose()
    Write-Host "Creado $zipRuta"
}
# Plugin: .claude-plugin/plugin.json y README.md de plugin\, y las cuatro skills en skills/.
$zipRuta = Join-Path $dist 'plugin-calificacion-integridad-academica.zip'
if (Test-Path $zipRuta) { Remove-Item $zipRuta }
$zip = [System.IO.Compression.ZipFile]::Open($zipRuta, 'Create')
$pl = Join-Path $raiz 'plugin'
[System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, (Join-Path $pl '.claude-plugin\plugin.json'), '.claude-plugin/plugin.json') | Out-Null
[System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, (Join-Path $pl 'README.md'), 'README.md') | Out-Null
foreach ($s in Get-ChildItem -Directory (Join-Path $raiz 'skills')) {
    foreach ($a in Get-ChildItem $s.FullName -Recurse -File | Where-Object { $_.FullName -notmatch '__pycache__' -and $_.Extension -ne '.pyc' }) {
        $rel = 'skills/' + $s.Name + '/' + $a.FullName.Substring($s.FullName.Length + 1).Replace('\', '/')
        [System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, $a.FullName, $rel) | Out-Null
    }
}
$zip.Dispose()
Write-Host "Creado $zipRuta"
