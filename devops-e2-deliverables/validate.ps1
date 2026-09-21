$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$schema = Join-Path $root 'schema\task.schema.json'
$validDir = Join-Path $root 'examples\valid'
$invalidDir = Join-Path $root 'examples\invalid'
$passed = 0
$total = 0

function Test-Semantics {
    param([object]$Document)

    if ($Document.job_type -eq 'INCREMENTAL_CHECK') {
        if ($Document.input.baseline.commit -ne $Document.input.base_commit) {
            return $false
        }
        if ($Document.input.baseline.configuration_id -ne $Document.input.environment.configuration_id) {
            return $false
        }
    }
    return $true
}

Get-ChildItem -LiteralPath $validDir -Filter '*.json' | Sort-Object Name | ForEach-Object {
    $total++
    $content = Get-Content -LiteralPath $_.FullName -Raw
    $schemaValid = $content | Test-Json -SchemaFile $schema -ErrorAction SilentlyContinue
    $document = $content | ConvertFrom-Json
    $semanticValid = Test-Semantics -Document $document
    if ($schemaValid -and $semanticValid) {
        $passed++
        Write-Output "PASS valid/$($_.Name)"
    } else {
        Write-Output "FAIL valid/$($_.Name)"
    }
}

Get-ChildItem -LiteralPath $invalidDir -Filter '*.json' | Sort-Object Name | ForEach-Object {
    $total++
    $content = Get-Content -LiteralPath $_.FullName -Raw
    $schemaValid = $content | Test-Json -SchemaFile $schema -ErrorAction SilentlyContinue
    $document = $content | ConvertFrom-Json
    $semanticValid = Test-Semantics -Document $document
    if (-not ($schemaValid -and $semanticValid)) {
        $passed++
        Write-Output "PASS invalid/$($_.Name): rejected as expected"
    } else {
        Write-Output "FAIL invalid/$($_.Name): unexpectedly accepted"
    }
}

Write-Output ""
Write-Output "$passed/$total checks passed"
if ($passed -ne $total) {
    exit 1
}
