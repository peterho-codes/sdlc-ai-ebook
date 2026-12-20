# Render all single-source Mermaid diagrams in diagrams/*.mmd to SVG and PDF.
$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent $PSScriptRoot
$SourceDir = Join-Path $RepoRoot "diagrams"
$OutDir = Join-Path $SourceDir "rendered"

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

$files = Get-ChildItem -Path $SourceDir -Filter "*.mmd" | Sort-Object Name
if ($files.Count -eq 0) {
    Write-Host "No .mmd files found in $SourceDir"
    exit 0
}

foreach ($file in $files) {
    $base = [System.IO.Path]::GetFileNameWithoutExtension($file.Name)
    $svgOut = Join-Path $OutDir "$base.svg"
    $pdfOut = Join-Path $OutDir "$base.pdf"

    Write-Host "Rendering $($file.Name) -> SVG & PDF"
    npx -y @mermaid-js/mermaid-cli -i $file.FullName -o $svgOut
    npx -y @mermaid-js/mermaid-cli -i $file.FullName -o $pdfOut -f
}

Write-Host "Rendered $($files.Count) diagram(s) to $OutDir"
