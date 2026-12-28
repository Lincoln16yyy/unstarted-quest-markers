# Compila os scripts Papyrus do Unstarted Quest Markers com o PapyrusCompiler
# que vem com o Creation Kit (Steam).
#
# Uso:
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\compile_papyrus.ps1
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\compile_papyrus.ps1 -GamePath "D:\Steam\steamapps\common\Fallout 4"
#
# Saida padrao: build\Scripts\*.pex (essa pasta nao vai para o Git).

param(
    [string]$GamePath = "C:\Program Files (x86)\Steam\steamapps\common\Fallout 4",
    [string]$OutDir = ""
)

$ErrorActionPreference = "Stop"

$repo = Split-Path -Parent $PSScriptRoot
if (-not $OutDir) { $OutDir = Join-Path $repo "build\Scripts" }

$compiler = Join-Path $GamePath "Papyrus Compiler\PapyrusCompiler.exe"
$sourceRoot = Join-Path $GamePath "Data\Scripts\Source"
$baseZip = Join-Path $sourceRoot "Base\Base.zip"

if (-not (Test-Path $compiler)) { throw "PapyrusCompiler.exe nao encontrado em: $compiler" }
if (-not (Test-Path $baseZip)) { throw "Base.zip (fontes base do jogo) nao encontrado em: $baseZip" }

$tmp = Join-Path $env:TEMP ("uqm-build-" + [guid]::NewGuid().ToString("N"))
$baseDir = Join-Path $tmp "base"
$srcDir = Join-Path $tmp "src"
$logDir = Join-Path $tmp "log"
New-Item -ItemType Directory -Path $baseDir, $srcDir, $logDir, $OutDir -Force | Out-Null

Write-Host "Extraindo fontes base do jogo (tar.exe)..."
# tar.exe do Windows (bsdtar) le ZIP e e bem mais rapido que Expand-Archive.
& "$env:SystemRoot\System32\tar.exe" -C $baseDir -xf $baseZip
if ($LASTEXITCODE -ne 0) { throw "Falha ao extrair $baseZip (tar exit $LASTEXITCODE)" }

$flg = Join-Path $sourceRoot "Institute_Papyrus_Flags.flg"
if (-not (Test-Path $flg)) { $flg = Join-Path $baseDir "Institute_Papyrus_Flags.flg" }
if (-not (Test-Path $flg)) { throw "Institute_Papyrus_Flags.flg nao encontrado." }

$userSource = Join-Path $repo "src\Scripts\Source\User"
Get-ChildItem $userSource -Filter "*.psc" -File -Recurse | ForEach-Object {
    $relative = $_.FullName.Substring($userSource.Length).TrimStart("\")
    $destination = Join-Path $srcDir $relative
    New-Item -ItemType Directory -Path (Split-Path -Parent $destination) -Force | Out-Null
    Copy-Item $_.FullName $destination -Force
}

$imports = @($srcDir, $baseDir, $sourceRoot, (Join-Path $sourceRoot "User"))
Get-ChildItem $sourceRoot -Directory | Where-Object { $_.Name -like "DLC*" -or $_.Name -eq "CreationClub" } | ForEach-Object {
    $imports += $_.FullName
}
$importArg = $imports -join ";"

$scripts = @("UQM_QuestTrackerScript", "UQM_PlayerAliasScript", "UQM_HolotapeTerminalScript")
$falhas = 0

Push-Location $srcDir
try {
    foreach ($name in $scripts) {
        $log = Join-Path $logDir "$name.log"
        $out = & $compiler "$name.psc" -f="$flg" -i="$importArg" -o="$OutDir" 2>&1
        $code = $LASTEXITCODE
        $out | Set-Content -Path $log -Encoding UTF8
        if ($code -eq 0 -and (Test-Path (Join-Path $OutDir "$name.pex"))) {
            Write-Host "[OK] $name -> $(Join-Path $OutDir "$name.pex")"
        } else {
            $falhas++
            Write-Host "[ERRO] $name (exit $code)"
            $out | Where-Object { $_ -notmatch "^Compiling|^Batch|^\s*$" } | ForEach-Object { Write-Host "  $_" }
        }
    }
} finally {
    Pop-Location
    Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue
}

if ($falhas -gt 0) { exit 1 }
Write-Host "Compilacao concluida."
