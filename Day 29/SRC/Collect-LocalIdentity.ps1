$ErrorActionPreference = "Stop"

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$outputDirectory = Join-Path $repoRoot "reports\day29"
New-Item -ItemType Directory -Force -Path $outputDirectory | Out-Null

$collectionTime = [DateTime]::UtcNow.ToString("o")
$computer = Get-CimInstance Win32_ComputerSystem
$sections = @()

function Add-CollectionSection {
param(
    [string]$Name,
    [scriptblock]$Action
)

try {
    $items = @(& $Action)

    [pscustomobject]@{
        section    = $Name
        status     = if ($items.Count -gt 0) { "SUCCESS" } else { "NO_DATA" }
        item_count = $items.Count
        data       = $items
        error      = $null
    }
}
catch {
    [pscustomobject]@{
        section    = $Name
        status     = "ERROR"
        item_count = 0
        data       = @()
        error      = $_.Exception.Message
    }
}
}

$sections += Add-CollectionSection -Name "local_users" -Action {
Get-LocalUser | ForEach-Object {
    [pscustomobject]@{
        name       = $_.Name
        enabled    = $_.Enabled
        last_logon = if ($_.LastLogon) {
            $_.LastLogon.ToUniversalTime().ToString("o")
        } else {
            $null
        }
        sid        = [string]$_.SID
    }
}
}

$sections += Add-CollectionSection -Name "local_groups" -Action {
Get-LocalGroup | ForEach-Object {
    [pscustomobject]@{
        name        = $_.Name
        description = $_.Description
        sid         = [string]$_.SID
    }
}
}

$sections += Add-CollectionSection -Name "administrators_members" -Action {
Get-LocalGroupMember -Group "Administrators" | ForEach-Object {
    [pscustomobject]@{
        name             = $_.Name
        object_class     = $_.ObjectClass
        principal_source = [string]$_.PrincipalSource
        sid              = [string]$_.SID
    }
}
}

$sections += [pscustomobject]@{
section    = "computer_domain_status"
status     = "SUCCESS"
item_count = 1
data       = @(
    [pscustomobject]@{
        computer_name  = $computer.Name
        part_of_domain = $computer.PartOfDomain
        domain         = $computer.Domain
        workgroup      = $computer.Workgroup
    }
)
error      = $null
}

$collection = [pscustomobject]@{
schema_version    = "1.0"
collector_version = "1.0"
collected_at_utc  = $collectionTime
sections          = $sections
}

$timestamp = [DateTime]::UtcNow.ToString("yyyyMMddTHHmmssZ")
$outputFile = Join-Path $outputDirectory "local-identity-$timestamp.json"
$jsonText = $collection | ConvertTo-Json -Depth 6

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($outputFile, ($jsonText + "`r`n"), $utf8NoBom)

$hash = Get-FileHash -LiteralPath $outputFile -Algorithm SHA256
$hashFile = "$outputFile.sha256.txt"
$hashLine = "SHA256  $($hash.Hash)  $([IO.Path]::GetFileName($outputFile))"
[System.IO.File]::WriteAllText($hashFile, ($hashLine + "`r`n"), [System.Text.Encoding]::ASCII)

Write-Host "Collection completed."
Write-Host "Output: $outputFile"
Write-Host "SHA256: $($hash.Hash)"
