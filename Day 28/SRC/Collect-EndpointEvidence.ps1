param(
[string]$OutputDirectory
)

$ErrorActionPreference = 'Stop'
$CollectorVersion = '1.0.0'

if ([string]::IsNullOrWhiteSpace($OutputDirectory)) {
$OutputDirectory = Join-Path $PSScriptRoot '..\..\reports\day28\raw'
}

$OutputDirectory = [System.IO.Path]::GetFullPath($OutputDirectory)

function Invoke-CollectionSection {
param(
    [Parameter(Mandatory = $true)]
    [string]$Name,

    [Parameter(Mandatory = $true)]
    [scriptblock]$Action
)

$startedAt = (Get-Date).ToUniversalTime().ToString('o')

try {
    $items = @(& $Action)

    if ($items.Count -eq 0) {
        $status = 'NO_DATA'
    }
    else {
        $status = 'SUCCESS'
    }

    $errorMessage = $null
}
catch {
    $items = @()
    $status = 'ERROR'
    $errorMessage = $_.Exception.Message
}

[pscustomobject]@{
    section          = $Name
    status           = $status
    collected_at_utc = $startedAt
    item_count       = $items.Count
    data             = @($items)
    error            = $errorMessage
}
}

$sections = @()

# 1. Operating system information
$sections += Invoke-CollectionSection -Name 'operating_system' -Action {
Get-CimInstance -ClassName Win32_OperatingSystem |
    Select-Object Caption, Version, BuildNumber,
                  OSArchitecture, LastBootUpTime
}

# 2. Selected security-related services
$sections += Invoke-CollectionSection -Name 'security_services' -Action {
Get-CimInstance -ClassName Win32_Service -Filter `
    "Name='WinDefend' OR Name='MpsSvc' OR Name='wuauserv'" |
    Select-Object Name, State, StartMode
}

# 3. Windows Firewall profiles
$sections += Invoke-CollectionSection -Name 'firewall_profiles' -Action {
if (-not (Get-Command Get-NetFirewallProfile -ErrorAction SilentlyContinue)) {
    throw 'Get-NetFirewallProfile is unavailable in this session.'
}

Get-NetFirewallProfile |
    Select-Object Name, Enabled,
                  DefaultInboundAction,
                  DefaultOutboundAction
}

# 4. Defender status
$sections += Invoke-CollectionSection -Name 'defender_status' -Action {
if (-not (Get-Command Get-MpComputerStatus -ErrorAction SilentlyContinue)) {
    throw 'Get-MpComputerStatus is unavailable in this session.'
}

Get-MpComputerStatus |
    Select-Object AMServiceEnabled,
                  AntivirusEnabled,
                  RealTimeProtectionEnabled,
                  AntivirusSignatureLastUpdated
}

# 5. Recent authentication event metadata
$sections += Invoke-CollectionSection -Name 'security_events' -Action {
$startTime = (Get-Date).AddHours(-24)

Get-WinEvent -FilterHashtable @{
    LogName   = 'Security'
    Id        = @(4624, 4625)
    StartTime = $startTime
} -MaxEvents 50 |
    Select-Object @{
        Name = 'TimeCreatedUtc'
        Expression = {
            if ($_.TimeCreated) {
                $_.TimeCreated.ToUniversalTime().ToString('o')
            }
            else {
                $null
            }
        }
    }, Id, ProviderName, RecordId, LogName
}

# 6. Recent System event metadata
$sections += Invoke-CollectionSection -Name 'system_events' -Action {
$startTime = (Get-Date).AddHours(-24)

Get-WinEvent -FilterHashtable @{
    LogName   = 'System'
    StartTime = $startTime
} -MaxEvents 30 |
    Select-Object @{
        Name = 'TimeCreatedUtc'
        Expression = {
            if ($_.TimeCreated) {
                $_.TimeCreated.ToUniversalTime().ToString('o')
            }
            else {
                $null
            }
        }
    }, Id, ProviderName, RecordId, LogName
}

New-Item -ItemType Directory -Path $OutputDirectory -Force |
Out-Null

$collection = [pscustomobject][ordered]@{
schema_version     = '1.0'
collector_version  = $CollectorVersion
collection_id      = [guid]::NewGuid().ToString()
collected_at_utc   = (Get-Date).ToUniversalTime().ToString('o')
computer_name      = $env:COMPUTERNAME
powershell_version = $PSVersionTable.PSVersion.ToString()
sections           = @($sections)
}

$timestamp = (Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ')
$uniqueId = [guid]::NewGuid().ToString('N').Substring(0, 8)
$outputFile = "endpoint-collection-$timestamp-$uniqueId.json"
$outputPath = Join-Path $OutputDirectory $outputFile

$jsonBody = $collection | ConvertTo-Json -Depth 8
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($outputPath, $jsonBody, $utf8NoBom)

$hash = Get-FileHash -LiteralPath $outputPath -Algorithm SHA256
$hashPath = "$outputPath.sha256.txt"
$hashLine = "$($hash.Hash)  $outputFile"
[System.IO.File]::WriteAllText($hashPath, ($hashLine + "`r`n"), $utf8NoBom)

[pscustomobject]@{
CollectionFile = $outputPath
HashFile       = $hashPath
SHA256         = $hash.Hash
SectionCount   = $sections.Count
Collector      = $CollectorVersion
}