# Run from a reviewed repository checkout on the target PC. -Apply requires user authorization.
[CmdletBinding()]
param([switch]$Apply)
$ErrorActionPreference = 'Stop'
function Get-BridgePlan($installed, $target, $policy, $signed) {
    if ($installed -and ([version]$installed -ge [version]$target)) { return 'reuse' }
    if (!$signed -and $policy -eq 'On') { return 'blocked_unsigned' }
    if (!$signed -and $policy -notin @('Off','Evaluation','NotApplicable')) { return 'security_unknown' }
    return 'install'
}
function Get-BridgePolicy {
    if ((Get-CimInstance Win32_OperatingSystem).ProductType -in @(2,3)) { return 'NotApplicable' }
    if ([Environment]::OSVersion.Version.Build -lt 22000) { return 'NotApplicable' }
    try {
        $value = [string](Get-MpComputerStatus -ErrorAction Stop).SmartAppControlState
        if ($value -in @('On','Off','Evaluation')) { return $value }
    } catch {}
    return 'Unknown'
}
function Invoke-BridgeSetup {
    if ($env:OS -ne 'Windows_NT' -or $env:PROCESSOR_ARCHITECTURE -ne 'AMD64') { throw 'Requires Windows x64' }
    $manifest = Get-Content (Join-Path $PSScriptRoot '../deploy/windows-stable.json') -Raw | ConvertFrom-Json
    $version = $manifest.version
    if ($version -notmatch '^\d+\.\d+\.\d+$' -or $manifest.sha256 -notmatch '^[a-f0-9]{64}$') { throw 'Invalid release manifest' }
    $dir = Join-Path $env:LOCALAPPDATA 'Programs\Bridge Projects'
    $exe = Join-Path $dir 'BridgeProjects.exe'
    $installed = $null
    if (Test-Path -LiteralPath $exe) {
        $installed = (Get-Item -LiteralPath $exe).VersionInfo.ProductVersion
        if (!$installed) { throw 'Unknown installed version. Preserve existing files.' }
    } elseif (Test-Path -LiteralPath $dir) {
        throw 'Unrecognized installation. Preserve existing files.'
    }
    $policy = Get-BridgePolicy
    $action = Get-BridgePlan $installed $version $policy $manifest.signed
    if ($Apply -and $action -eq 'install') {
        $url = "https://github.com/cesarriat/dot-artifact-bridge/releases/download/bridge-projects-v$version/BridgeProjects-$version-Windows.exe"
        $tmp = New-Item -Type Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString()))
        try {
            $setup = Join-Path $tmp.FullName 'BridgeProjects.exe'
            Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $setup
            if ((Get-FileHash $setup -Algorithm SHA256).Hash -ne $manifest.sha256) { throw 'Checksum mismatch' }
            if ($manifest.signed -and (Get-AuthenticodeSignature $setup).Status -ne 'Valid') { throw 'Invalid signature' }
            $proc = Start-Process -FilePath $setup -ArgumentList '/SILENT','/NORESTART','/NOCLOSEAPPLICATIONS','/CURRENTUSER' -PassThru -Wait
            if ($proc.ExitCode -ne 0) { throw "Setup failed: $($proc.ExitCode)" }
            $installed = (Get-Item -LiteralPath $exe).VersionInfo.ProductVersion
            if ([version]$installed -ne [version]$version) { throw 'Installed version mismatch' }
            $action = 'installed'
        } finally { Remove-Item -LiteralPath $tmp.FullName -Recurse -Force }
    }
    [ordered]@{action=$action; installed=$installed; target=$version; smartAppControl=$policy; chatAccess='unverified'} | ConvertTo-Json -Compress
    if ($Apply -and $action -in @('security_unknown','blocked_unsigned')) { throw 'Keep Windows protection enabled. No download.' }
}
if ($MyInvocation.InvocationName -ne '.') { Invoke-BridgeSetup }
