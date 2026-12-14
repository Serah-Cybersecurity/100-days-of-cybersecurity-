[CmdletBinding()]
param(
[string]$ScenarioHost = 'NS-WKS-028',
[int]$LookbackHours = 12,
[int]$MaxSystemEvents = 25,
[string]$OutputJsonPath,
[string]$OutputHashPath
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ScriptVersion = '2.0.0-labB'
$SchemaVersion = '1.0-labB'
$RepoRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))

if ([string]::IsNullOrWhiteSpace($OutputJsonPath)) {
$OutputJsonPath = Join-Path $RepoRoot 'reports\day28\processed\NS-WKS-028-collection.json'
}

if ([string]::IsNullOrWhiteSpace($OutputHashPath)) {
$OutputHashPath = "$OutputJsonPath.sha256.txt"
}

function Invoke-ReviewProbe {
param(
    [Parameter(Mandatory = $true)]
    [string]$ProbeId,

    [Parameter(Mandatory = $true)]
    [scriptblock]$ProbeBlock
)

$probeTimestampUtc = (Get-Date).ToUniversalTime().ToString('o')
$probeStatus = 'ERROR'
$probeError = $null
$records = @()

try {
    $rawResult = & $ProbeBlock
    if ($null -eq $rawResult) {
        $records = @()
        $probeStatus = 'EMPTY'
    }
    else {
        $records = @($rawResult)
        if ($records.Count -eq 0) {
            $probeStatus = 'EMPTY'
        }
        else {
            $probeStatus = 'SUCCESS'
        }
    }
}
catch {
    $msg = $_.Exception.Message
    if ($msg -match 'No events were found that match the specified selection criteria') {
        $records = @()
        $probeStatus = 'EMPTY'
        $probeError = $null
    }
    else {
        $records = @()
        $probeStatus = 'ERROR'
        $probeError = $msg
    }
}

[pscustomobject][ordered]@{
    probe_id      = $ProbeId
    status        = $probeStatus
    probed_at_utc = $probeTimestampUtc
    record_count  = $records.Count
    records       = @($records)
    error_message = $probeError
}
}

$targetServices = @('WinDefend', 'MpsSvc', 'wuauserv', 'EventLog', 'Dnscache', 'LanmanWorkstation')

$probes = @(
# Probe 1: Operating system and uptime
Invoke-ReviewProbe -ProbeId 'os_and_uptime' -ProbeBlock {
    $os = Get-CimInstance -ClassName Win32_OperatingSystem
    $nowUtc = (Get-Date).ToUniversalTime()
    $bootUtc = $os.LastBootUpTime.ToUniversalTime()
    $uptime = $nowUtc - $bootUtc

    [pscustomobject][ordered]@{
        os_caption        = $os.Caption
        os_version        = $os.Version
        os_build_number   = $os.BuildNumber
        os_architecture   = $os.OSArchitecture
        last_boot_utc     = $bootUtc.ToString('o')
        calculated_at_utc = $nowUtc.ToString('o')
        uptime_days       = [math]::Round($uptime.TotalDays, 2)
        uptime_hours      = [math]::Round($uptime.TotalHours, 2)
        uptime_formatted  = '{0}d {1}h {2}m' -f $uptime.Days, $uptime.Hours, $uptime.Minutes
    }
}

# Probe 2: Six selected Windows services (exceeds minimum of five)
Invoke-ReviewProbe -ProbeId 'selected_services' -ProbeBlock {
    $filterParts = $targetServices | ForEach-Object { "Name='$_'" }
    $cimFilter = $filterParts -join ' OR '
    $found = @(Get-CimInstance -ClassName Win32_Service -Filter $cimFilter)
    $foundMap = @{}
    foreach ($svc in $found) {
        $foundMap[$svc.Name] = $svc
    }

    foreach ($name in $targetServices) {
        if ($foundMap.ContainsKey($name)) {
            $s = $foundMap[$name]
            [pscustomobject][ordered]@{
                service_name = $s.Name
                display_name = $s.DisplayName
                state        = $s.State
                start_mode   = $s.StartMode
                present      = $true
            }
        }
        else {
            [pscustomobject][ordered]@{
                service_name = $name
                display_name = $null
                state        = 'NotFound'
                start_mode   = $null
                present      = $false
            }
        }
    }
}

# Probe 3: Bounded recent System events
Invoke-ReviewProbe -ProbeId 'recent_system_events' -ProbeBlock {
    $cutoff = (Get-Date).AddHours(-1 * [Math]::Abs($LookbackHours))
    $events = Get-WinEvent -FilterHashtable @{
        LogName   = 'System'
        StartTime = $cutoff
    } -MaxEvents $MaxSystemEvents

    foreach ($ev in $events) {
        [pscustomobject][ordered]@{
            event_time_utc = if ($ev.TimeCreated) { $ev.TimeCreated.ToUniversalTime().ToString('o') } else { $null }
            event_id       = [int]$ev.Id
            level_name     = $ev.LevelDisplayName
            provider_name  = $ev.ProviderName
            record_id      = [long]$ev.RecordId
        }
    }
}
)

$runUtc = (Get-Date).ToUniversalTime().ToString('o')

$payload = [pscustomobject][ordered]@{
schema_version    = $SchemaVersion
collector_version = $ScriptVersion
collection_id     = "NS-WKS-028-$([guid]::NewGuid().ToString('N').Substring(0, 12))"
collected_at_utc  = $runUtc
target_identifier = $ScenarioHost
data_origin       = 'synthetic_scenario_model_on_training_host'
lookback_hours    = $LookbackHours
max_system_events = $MaxSystemEvents
probes            = @($probes)
}

$jsonDir = Split-Path -Path $OutputJsonPath -Parent
if (-not [string]::IsNullOrWhiteSpace($jsonDir)) {
New-Item -ItemType Directory -Path $jsonDir -Force | Out-Null
}

$jsonString = $payload | ConvertTo-Json -Depth 8
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($OutputJsonPath, $jsonString, $utf8NoBom)

$hashObj = Get-FileHash -LiteralPath $OutputJsonPath -Algorithm SHA256
$hashDir = Split-Path -Path $OutputHashPath -Parent
if (-not [string]::IsNullOrWhiteSpace($hashDir)) {
New-Item -ItemType Directory -Path $hashDir -Force | Out-Null
}

$hashContent = "$($hashObj.Hash)  $(Split-Path -Path $OutputJsonPath -Leaf)`r`n"
[System.IO.File]::WriteAllText($OutputHashPath, $hashContent, [System.Text.Encoding]::ASCII)

[pscustomobject][ordered]@{
TargetIdentifier = $ScenarioHost
DataOrigin       = 'synthetic_scenario_model_on_training_host'
CollectionFile   = $OutputJsonPath
HashFile         = $OutputHashPath
SHA256           = $hashObj.Hash
ProbeCount       = $probes.Count
}