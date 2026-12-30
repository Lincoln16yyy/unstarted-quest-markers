param(
    [string]$GamePath = "C:\Program Files (x86)\Steam\steamapps\common\Fallout 4",
    [string]$Version = "1.0.0",
    [string]$OutputDirectory = "",
    [string]$Lang = "pt"
)

$ErrorActionPreference = "Stop"

$repo = Split-Path -Parent $PSScriptRoot
if ($Version -notmatch '^\d+\.\d+\.\d+$') {
    throw "Version must use MAJOR.MINOR.PATCH format."
}
if ($Lang -notin @("pt", "en")) {
    throw "Lang must be pt or en."
}
if (-not $OutputDirectory) {
    $OutputDirectory = Join-Path $repo "dist"
}

$python = Get-Command python -ErrorAction Stop
$compilerScript = Join-Path $PSScriptRoot "compile_papyrus.ps1"
$buildScript = Join-Path $PSScriptRoot "build_uqm_esp.py"
$validator = Join-Path $PSScriptRoot "validate_quests.py"
$pexHelper = Join-Path $PSScriptRoot "sanitize_pex.py"
$expectedPex = @(
    "UQM_QuestTrackerScript.pex",
    "UQM_PlayerAliasScript.pex",
    "UQM_HolotapeTerminalScript.pex"
)
$requiredSources = @(
    $compilerScript,
    $buildScript,
    $validator,
    $pexHelper,
    (Join-Path $repo "data\quests_data.json"),
    (Join-Path $repo "data\quests_data_dlc.json"),
    (Join-Path $repo "MCM\Config\UQM\config.json"),
    (Join-Path $repo "MCM\Config\UQM\config_en.json"),
    (Join-Path $repo "LICENSE"),
    (Join-Path $repo "LICENSE-DATA"),
    (Join-Path $repo "src\Scripts\Source\User\UQM_QuestTrackerScript.psc"),
    (Join-Path $repo "src\Scripts\Source\User\UQM_PlayerAliasScript.psc"),
    (Join-Path $repo "src\Scripts\Source\User\UQM_HolotapeTerminalScript.psc")
)
foreach ($path in $requiredSources) {
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
        throw "Required release input is missing: $path"
    }
}

$outputDirectory = [System.IO.Path]::GetFullPath($OutputDirectory)
New-Item -ItemType Directory -Path $outputDirectory -Force | Out-Null
$workRoot = Join-Path (Join-Path $repo "build") ("release-work-" + [guid]::NewGuid().ToString("N"))
$compiledDir = Join-Path $workRoot "compiled"
$packageRoot = Join-Path $workRoot "package"
$pluginPath = Join-Path $workRoot "UQM.esp"
$suffix = if ($Lang -eq "en") { "-EN" } else { "" }
$zipPath = Join-Path $outputDirectory "UQM-$Version$suffix.zip"
$temporaryZip = Join-Path $outputDirectory ("UQM-$Version-" + [guid]::NewGuid().ToString("N") + ".tmp.zip")

try {
    New-Item -ItemType Directory -Path $workRoot, $compiledDir, $packageRoot -Force | Out-Null

    foreach ($dataFile in @("quests_data.json", "quests_data_dlc.json")) {
        & $python.Source $validator (Join-Path $repo "data\$dataFile")
        if ($LASTEXITCODE -ne 0) {
            throw "Quest data validation failed for $dataFile (exit $LASTEXITCODE)."
        }
    }

    & $python.Source $buildScript --out $pluginPath --lang $Lang
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $pluginPath -PathType Leaf)) {
        throw "UQM.esp generation failed (exit $LASTEXITCODE)."
    }

    $powerShellHost = Join-Path $PSHOME "powershell.exe"
    if (-not (Test-Path -LiteralPath $powerShellHost)) {
        $powerShellHost = Join-Path $PSHOME "pwsh.exe"
    }
    if (-not (Test-Path -LiteralPath $powerShellHost)) {
        throw "Could not locate a PowerShell executable to run the Papyrus compiler script."
    }
    & $powerShellHost -NoProfile -ExecutionPolicy Bypass -File $compilerScript -GamePath $GamePath -OutDir $compiledDir
    if ($LASTEXITCODE -ne 0) {
        throw "Papyrus compilation failed (exit $LASTEXITCODE)."
    }

    foreach ($name in $expectedPex) {
        $compiledPex = Join-Path $compiledDir $name
        if (-not (Test-Path -LiteralPath $compiledPex -PathType Leaf) -or (Get-Item -LiteralPath $compiledPex).Length -eq 0) {
            throw "Fresh Papyrus output is missing or empty: $compiledPex"
        }
    }

    & $python.Source $pexHelper sanitize $compiledDir
    if ($LASTEXITCODE -ne 0) {
        throw "PEX header sanitization failed (exit $LASTEXITCODE)."
    }

    $packageScripts = Join-Path $packageRoot "Scripts"
    $packageMcm = Join-Path $packageRoot "MCM\Config\UQM"
    New-Item -ItemType Directory -Path $packageScripts, $packageMcm -Force | Out-Null
    Copy-Item -LiteralPath $pluginPath -Destination (Join-Path $packageRoot "UQM.esp")
    foreach ($name in $expectedPex) {
        Copy-Item -LiteralPath (Join-Path $compiledDir $name) -Destination (Join-Path $packageScripts $name)
    }
    $mcmSource = if ($Lang -eq "en") { Join-Path $repo "MCM\Config\UQM\config_en.json" } else { Join-Path $repo "MCM\Config\UQM\config.json" }
    Copy-Item -LiteralPath $mcmSource -Destination (Join-Path $packageMcm "config.json")
    Copy-Item -LiteralPath (Join-Path $repo "LICENSE") -Destination (Join-Path $packageRoot "LICENSE")
    Copy-Item -LiteralPath (Join-Path $repo "LICENSE-DATA") -Destination (Join-Path $packageRoot "LICENSE-DATA")

    $expectedEntries = @(
        "UQM.esp",
        "Scripts/UQM_QuestTrackerScript.pex",
        "Scripts/UQM_PlayerAliasScript.pex",
        "Scripts/UQM_HolotapeTerminalScript.pex",
        "MCM/Config/UQM/config.json",
        "LICENSE",
        "LICENSE-DATA"
    )
    Add-Type -AssemblyName System.IO.Compression
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $archive = [System.IO.Compression.ZipFile]::Open($temporaryZip, [System.IO.Compression.ZipArchiveMode]::Create)
    try {
        foreach ($entry in $expectedEntries) {
            $sourcePath = Join-Path $packageRoot ($entry.Replace("/", "\"))
            $zipEntry = $archive.CreateEntry($entry, [System.IO.Compression.CompressionLevel]::Optimal)
            $inputStream = [System.IO.File]::OpenRead($sourcePath)
            try {
                $outputStream = $zipEntry.Open()
                try {
                    $inputStream.CopyTo($outputStream)
                } finally {
                    $outputStream.Dispose()
                }
            } finally {
                $inputStream.Dispose()
            }
        }
    } finally {
        $archive.Dispose()
    }

    $archive = [System.IO.Compression.ZipFile]::OpenRead($temporaryZip)
    try {
        $actualEntries = @(
            $archive.Entries |
                ForEach-Object { $_.FullName.Replace("\", "/") } |
                Sort-Object
        )
        $sortedExpected = @($expectedEntries | Sort-Object)
        if (($actualEntries -join "`n") -cne ($sortedExpected -join "`n")) {
            Write-Host "Actual ZIP files: $($actualEntries -join ', ')"
            Write-Host "Expected ZIP files: $($sortedExpected -join ', ')"
            throw "ZIP contents differ from the approved player package file list."
        }
    } finally {
        $archive.Dispose()
    }

    $privacyTokens = @(
        $env:USERNAME,
        $env:COMPUTERNAME,
        $env:TEMP,
        $env:USERPROFILE,
        "uqm-build-"
    ) | Where-Object { $_ -and $_.Trim().Length -ge 3 } | Select-Object -Unique
    & $python.Source $pexHelper verify-zip $temporaryZip @privacyTokens
    if ($LASTEXITCODE -ne 0) {
        throw "Final ZIP privacy verification failed (exit $LASTEXITCODE)."
    }

    Move-Item -LiteralPath $temporaryZip -Destination $zipPath -Force
    Write-Host "Created $zipPath"
    Write-Host "ZIP contents:"
    $expectedEntries | ForEach-Object { Write-Host "  $_" }
} finally {
    if (Test-Path -LiteralPath $workRoot) {
        Remove-Item -LiteralPath $workRoot -Recurse -Force
    }
    if (Test-Path -LiteralPath $temporaryZip) {
        Remove-Item -LiteralPath $temporaryZip -Force
    }
}
