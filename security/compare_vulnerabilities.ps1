# GestureFlow AI
# Multi-stage security vulnerability comparison


$ErrorActionPreference = "Stop"

$Stages = [ordered]@{
    Baseline = "vulnerability-report.json"
    OS_Patched = "vulnerability-patched.json"
    Python_Patched = "vulnerability-python-patched.json"
    Runtime_Hardened = "vulnerability-runtime-hardened.json"
    Multistage = "vulnerability-multistage.json"
}

function Read-Findings {
    param([string]$FileName)

    $Path = Join-Path $PSScriptRoot $FileName

    if (!(Test-Path -LiteralPath $Path)) {
        throw "Missing report: $Path"
    }

    if ((Get-Item -LiteralPath $Path).Length -eq 0) {
        throw "Empty report: $Path"
    }

    $Report = Get-Content -LiteralPath $Path -Raw |
        ConvertFrom-Json

    if (!$Report.Results) {
        throw "Invalid report structure: $Path"
    }

    foreach ($Result in $Report.Results) {
        foreach ($Vulnerability in $Result.Vulnerabilities) {
            if ($null -ne $Vulnerability) {
                [PSCustomObject]@{
                    Type = $Result.Type
                    Package = $Vulnerability.PkgName
                    CVE = $Vulnerability.VulnerabilityID
                    Severity = $Vulnerability.Severity
                    Installed = $Vulnerability.InstalledVersion
                    Fixed = $Vulnerability.FixedVersion
                }
            }
        }
    }
}

$Findings = [ordered]@{}

foreach ($Stage in $Stages.Keys) {
    $Findings[$Stage] = @(
        Read-Findings $Stages[$Stage]
    )
}

$Metrics = @(
    "CRITICAL",
    "HIGH",
    "MEDIUM",
    "LOW",
    "UNKNOWN",
    "PYTHON",
    "FIXABLE",
    "TOTAL"
)

$Comparison = foreach ($Metric in $Metrics) {

    $Row = [ordered]@{
        Metric = $Metric
    }

    foreach ($Stage in $Stages.Keys) {

        $Items = $Findings[$Stage]

        $Count = switch ($Metric) {

            "TOTAL" {
                $Items.Count
            }

            "PYTHON" {
                @(
                    $Items | Where-Object {
                        $_.Type -eq "python-pkg"
                    }
                ).Count
            }

            "FIXABLE" {
                @(
                    $Items | Where-Object {
                        -not [string]::IsNullOrWhiteSpace(
                            $_.Fixed
                        )
                    }
                ).Count
            }

            default {
                @(
                    $Items | Where-Object {
                        $_.Severity -eq $Metric
                    }
                ).Count
            }
        }

        $Row[$Stage] = $Count
    }

    [PSCustomObject]$Row
}

Write-Host ""
Write-Host "GESTUREFLOW AI - SECURITY EVOLUTION" `
    -ForegroundColor Cyan

$Comparison | Format-Table -AutoSize

$Baseline = $Findings["Baseline"].Count
$Final = $Findings["Multistage"].Count
$Reduction = $Baseline - $Final

$Rate = if ($Baseline -gt 0) {
    [math]::Round(
        ($Reduction / $Baseline) * 100,
        2
    )
} else {
    0
}

Write-Host "Baseline findings: $Baseline"
Write-Host "Multistage findings: $Final"
Write-Host "Net reduction: $Reduction"
Write-Host "Reduction rate: $Rate%"

Write-Host ""
Write-Host "REMAINING CRITICAL FINDINGS" `
    -ForegroundColor Yellow

$Findings["Multistage"] |
    Where-Object {
        $_.Severity -eq "CRITICAL"
    } |
    Format-Table Package, CVE, Installed, Fixed -AutoSize

Write-Host ""
Write-Host "REMAINING FIXABLE FINDINGS" `
    -ForegroundColor Yellow

$Findings["Multistage"] |
    Where-Object {
        -not [string]::IsNullOrWhiteSpace($_.Fixed)
    } |
    Format-Table Package, CVE, Severity, Fixed -AutoSize

$OutputPath = Join-Path `
    $PSScriptRoot "vulnerability-comparison.csv"

$Comparison |
    Export-Csv -Path $OutputPath -NoTypeInformation

Write-Host ""
Write-Host "Report exported to: $OutputPath"

