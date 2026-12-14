# 1) Copia compartido\*.md a references\ y compartido\scripts\*.py a scripts\ de las 4 skills.
# 2) Comprueba que queden idénticos.
# 3) Comprueba que existan todos los archivos que cada SKILL.md menciona (references/... y scripts/...).
# Uso (PowerShell): powershell -ExecutionPolicy Bypass -File .\verificar_compartido.ps1
$raiz = $PSScriptRoot
$estado = 0
$skills = Get-ChildItem -Directory (Join-Path $raiz 'skills')
function Sincronizar($archivo, $destinoRel) {
    $hashes = @((Get-FileHash $archivo.FullName -Algorithm SHA256).Hash)
    foreach ($s in $skills) {
        $dir = Join-Path $s.FullName $destinoRel
        New-Item -ItemType Directory -Force $dir | Out-Null
        $destino = Join-Path $dir $archivo.Name
        Copy-Item $archivo.FullName $destino -Force
        $hashes += (Get-FileHash $destino -Algorithm SHA256).Hash
    }
    if (@($hashes | Sort-Object -Unique).Count -eq 1) { Write-Host "OK     $destinoRel/$($archivo.Name) idéntico en las skills" }
    else { Write-Host "ERROR  $destinoRel/$($archivo.Name) difiere"; $script:estado = 1 }
}
foreach ($f in Get-ChildItem (Join-Path $raiz 'compartido') -Filter *.md) { Sincronizar $f 'references' }
foreach ($f in Get-ChildItem (Join-Path $raiz 'compartido\scripts') -Filter *.py) { Sincronizar $f 'scripts' }
foreach ($s in $skills) {
    $skillMd = Get-Content (Join-Path $s.FullName 'SKILL.md') -Raw -Encoding UTF8
    foreach ($m in [regex]::Matches($skillMd, '`((references|scripts)/[^`]+)`')) {
        $ruta = Join-Path $s.FullName ($m.Groups[1].Value -replace '/', '\')
        if (-not (Test-Path $ruta -PathType Leaf)) { Write-Host "ERROR  $($s.Name)\SKILL.md menciona $($m.Groups[1].Value), que no existe"; $estado = 1 }
    }
    $nombre = [regex]::Match($skillMd, '(?m)^name:\s*(.+?)\s*$').Groups[1].Value
    if ($nombre -ne $s.Name) { Write-Host "ERROR  $($s.Name): name ($nombre) no coincide con la carpeta"; $estado = 1 }
    $desc = [regex]::Match($skillMd, '(?m)^description:\s*(.+?)\s*$').Groups[1].Value
    if ($desc.Length -gt 200) { Write-Host "ERROR  $($s.Name): description de $($desc.Length) caracteres (máximo 200)"; $estado = 1 }
}
if ($estado -eq 0) { Write-Host 'Todo correcto.' }
exit $estado
