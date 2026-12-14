[CmdletBinding()]
param(
    [string]$OutputPath = "day-27/data/collected/day27/windows-posture.json"
)

$ErrorActionPreference = "Stop"

function Get-DefenderObservation {
    try {
        $status = Get-MpComputerStatus -ErrorAction Stop

        return [ordered]@{
            collection_status = "success"
            antivirus_enabled = [bool]$status.AntivirusEnabled
            real_time_protection_enabled = [bool]$status.RealTimeProtectionEnabled
            running_mode = [string]$status.AMRunningMode
            signature_last_updated = if ($status.AntivirusSignatureLastUpdated) {
                $status.AntivirusSignatureLastUpdated.ToUniversalTime().ToString("o")
            } else {
                $null
            }
        }
    }
    catch {
        return [ordered]@{
            collection_status = "error"
            error_type = $_.Exception.GetType().Name
            message = $_.Exception.Message
        }
    }
}

function Get-FirewallObservation {
    try {
        $profiles = Get-NetFirewallProfile -ErrorAction Stop

        return @(
            foreach ($profile in $profiles) {
                [ordered]@{
                    name = [string]$profile.Name
                    enabled = [bool]$profile.Enabled
                    default_inbound_action = [string]$profile.DefaultInboundAction
                    default_outbound_action = [string]$profile.DefaultOutboundAction
                }
            }
        )
    }
    catch {
        return [ordered]@{
            collection_status = "error"
            error_type = $_.Exception.GetType().Name
            message = $_.Exception.Message
        }
    }
}

function Get-UacObservation {
    try {
        $settings = Get-ItemProperty `
            -Path "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System" `
            -ErrorAction Stop

        return [ordered]@{
            collection_status = "success"
            enable_lua = $settings.EnableLUA
            prompt_on_secure_desktop = $settings.PromptOnSecureDesktop
        }
    }
    catch {
        return [ordered]@{
            collection_status = "error"
            error_type = $_.Exception.GetType().Name
            message = $_.Exception.Message
        }
    }
}

function Get-OperatingSystemObservation {
    try {
        $os = Get-CimInstance Win32_OperatingSystem -ErrorAction Stop

        return [ordered]@{
            collection_status = "success"
            caption = [string]$os.Caption
            version = [string]$os.Version
            build_number = [string]$os.BuildNumber
        }
    }
    catch {
        return [ordered]@{
            collection_status = "error"
            error_type = $_.Exception.GetType().Name
            message = $_.Exception.Message
        }
    }
}

function Get-HotfixObservation {
    try {
        $items = Get-HotFix -ErrorAction Stop |
            Sort-Object InstalledOn -Descending |
            Select-Object -First 10

        return @(
            foreach ($item in $items) {
                [ordered]@{
                    hotfix_id = [string]$item.HotFixID
                    installed_on = if ($item.InstalledOn) {
                        $item.InstalledOn.ToString("yyyy-MM-dd")
                    } else {
                        $null
                    }
                    description = [string]$item.Description
                }
            }
        )
    }
    catch {
        return [ordered]@{
            collection_status = "error"
            error_type = $_.Exception.GetType().Name
            message = $_.Exception.Message
        }
    }
}

$document = [ordered]@{
    schema_version = "1.0"
    baseline_assessment = "day27-learning-baseline-v1"
    collected_at_utc = (Get-Date).ToUniversalTime().ToString("o")

    asset = [ordered]@{
        label = "local-training-device"
        operating_system = Get-OperatingSystemObservation
    }

    controls = [ordered]@{
        defender = Get-DefenderObservation
        firewall_profiles = Get-FirewallObservation
        uac = Get-UacObservation
    }

    patch_inventory = Get-HotfixObservation

    limitations = @(
        "This is a limited configuration snapshot.",
        "The hotfix list does not prove complete patch compliance.",
        "No configuration changes were made.",
        "A successful collection does not prove that a control is effective."
    )
}

$parent = Split-Path -Parent $OutputPath
if ($parent -and -not (Test-Path $parent)) {
    New-Item -ItemType Directory -Force -Path $parent | Out-Null
}

$json = $document | ConvertTo-Json -Depth 8
Set-Content -Path $OutputPath -Value $json -Encoding utf8

Write-Host "Collection completed."
Write-Host "Output: $OutputPath"
