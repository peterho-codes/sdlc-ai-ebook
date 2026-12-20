# Idempotently install portable book-rendering tools inside .tools/ (gitignored).
$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent $PSScriptRoot
$ToolsRoot = Join-Path $RepoRoot ".tools"
$BinDir = Join-Path $ToolsRoot "bin"
$MermaidDir = Join-Path $ToolsRoot "mermaid"
$TmpDir = Join-Path $ToolsRoot "tmp"

New-Item -ItemType Directory -Force -Path $BinDir, $MermaidDir, $TmpDir | Out-Null

function Install-ZipExecutable {
    param(
        [Parameter(Mandatory = $true)][string]$Name,
        [Parameter(Mandatory = $true)][string]$Url,
        [Parameter(Mandatory = $true)][string]$ExeName
    )
    $targetExe = Join-Path $BinDir $ExeName
    if (Test-Path $targetExe) {
        Write-Host "[skip] $Name already installed at $targetExe"
        return
    }

    $zipPath = Join-Path $TmpDir "$Name.zip"
    $extractDir = Join-Path $TmpDir $Name
    if (Test-Path $extractDir) { Remove-Item -Recurse -Force $extractDir }

    Write-Host "[download] $Name from $Url"
    Invoke-WebRequest -Uri $Url -OutFile $zipPath -UseBasicParsing
    Expand-Archive -Path $zipPath -DestinationPath $extractDir -Force

    $found = Get-ChildItem -Path $extractDir -Recurse -Filter $ExeName | Select-Object -First 1
    if (-not $found) {
        throw "Could not locate $ExeName inside downloaded archive for $Name"
    }
    Copy-Item -Path $found.FullName -Destination $targetExe -Force
    Write-Host "[ok] $Name -> $targetExe"
}

# 1. mdBook v0.4.43
Install-ZipExecutable `
    -Name "mdbook" `
    -Url "https://github.com/rust-lang/mdBook/releases/download/v0.4.43/mdbook-v0.4.43-x86_64-pc-windows-msvc.zip" `
    -ExeName "mdbook.exe"

# 2. Pandoc 3.6
Install-ZipExecutable `
    -Name "pandoc" `
    -Url "https://github.com/jgm/pandoc/releases/download/3.6/pandoc-3.6-windows-x86_64.zip" `
    -ExeName "pandoc.exe"

# 3. Tectonic (latest Windows x86_64 MSVC release)
$tectonicExe = Join-Path $BinDir "tectonic.exe"
if (Test-Path $tectonicExe) {
    Write-Host "[skip] tectonic already installed at $tectonicExe"
} else {
    Write-Host "[resolve] latest tectonic release metadata"
    $headers = @{ "User-Agent" = "sldc-ai-ebook-setup" }
    $release = Invoke-RestMethod -Uri "https://api.github.com/repos/tectonic-typesetting/tectonic/releases/latest" -Headers $headers
    $asset = $release.assets | Where-Object { $_.name -like "*x86_64-pc-windows-msvc.zip" } | Select-Object -First 1
    if (-not $asset) {
        throw "Could not find Windows x86_64 MSVC zip asset in latest tectonic release ($($release.tag_name))"
    }
    Install-ZipExecutable -Name "tectonic" -Url $asset.browser_download_url -ExeName "tectonic.exe"
}

# 4. Mermaid CLI (@mermaid-js/mermaid-cli)
$mmdcCmd = Join-Path $MermaidDir "node_modules\.bin\mmdc.cmd"
if (Test-Path $mmdcCmd) {
    Write-Host "[skip] mmdc already installed at $mmdcCmd"
} else {
    Write-Host "[install] @mermaid-js/mermaid-cli into $MermaidDir"
    npm install --prefix $MermaidDir @mermaid-js/mermaid-cli
    if ($LASTEXITCODE -ne 0) {
        throw "npm install @mermaid-js/mermaid-cli failed with exit code $LASTEXITCODE"
    }
    $puppeteerCmd = Join-Path $MermaidDir "node_modules\.bin\puppeteer.cmd"
    if (Test-Path $puppeteerCmd) {
        Write-Host "[install] chrome-headless-shell for mmdc"
        & $puppeteerCmd browsers install chrome-headless-shell
        if ($LASTEXITCODE -ne 0) {
            throw "puppeteer chrome-headless-shell install failed with exit code $LASTEXITCODE"
        }
    }
    Write-Host "[ok] mmdc -> $mmdcCmd"
}

# Clean up temporary downloads
if (Test-Path $TmpDir) {
    Remove-Item -Recurse -Force $TmpDir
}

Write-Host "Local book toolchain ready in $ToolsRoot"
