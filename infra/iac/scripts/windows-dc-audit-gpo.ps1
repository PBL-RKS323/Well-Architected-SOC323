# WS1-DC, Z05-DC. Idempotent, dukung -WhatIf.
# Backup GPO dulu, audit policy, hardening registry, keyboard ENG US.
# Tanpa password di skrip. Jalankan di PowerShell administrator.
[CmdletBinding(SupportsShouldProcess)]
param(
    [string]$GpoName = "SOC323-Baseline",
    [string]$BackupRoot = "C:\SOC323-Backup"
)

$ErrorActionPreference = "Stop"

if ($PSCmdlet.ShouldProcess($GpoName, "Backup GPO")) {
    $stamp = Get-Date -Format "yyyyMMdd-HHmmss"
    $dest = Join-Path $BackupRoot "GPO-$stamp"
    New-Item -ItemType Directory -Force $dest | Out-Null
    Backup-GPO -All -Path $dest | Out-Null
    Get-GPOReport -Name $GpoName -ReportType Html `
        -Path (Join-Path $dest "$GpoName.html")
    Write-Host "Backup GPO: $dest"
}

# Audit: Logon, Process Creation, Account Lockout, manajemen user/group,
# Directory Service Changes. Success dan Failure.
$audit = @(
    "Logon", "Process Creation", "Account Lockout",
    "User Account Management", "Security Group Management",
    "Directory Service Changes"
)
foreach ($sub in $audit) {
    if ($PSCmdlet.ShouldProcess($sub, "Aktifkan audit")) {
        auditpol /set /subcategory:"$sub" /success:enable /failure:enable | Out-Null
    }
}

# Command line proses ikut tercatat, NTLMv2 saja, anonymous dibatasi.
$reg = @(
    @{ Path = "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System\Audit"
       Name = "ProcessCreationIncludeCmdLine_Enabled"; Value = 1 },
    @{ Path = "HKLM:\SYSTEM\CurrentControlSet\Control\Lsa"
       Name = "LmCompatibilityLevel"; Value = 5 },
    @{ Path = "HKLM:\SYSTEM\CurrentControlSet\Control\Lsa"
       Name = "RestrictAnonymous"; Value = 1 }
)
foreach ($item in $reg) {
    if ($PSCmdlet.ShouldProcess($item.Name, "Set registry")) {
        if (-not (Test-Path $item.Path)) {
            New-Item -Path $item.Path -Force | Out-Null
        }
        Set-ItemProperty -Path $item.Path -Name $item.Name `
            -Value $item.Value -Type DWord
    }
}

# Log Security 512 MB.
if ($PSCmdlet.ShouldProcess("Security log", "Set ukuran 512 MB")) {
    wevtutil sl Security /ms:536870912
}

# Keyboard ENG US saja, supaya password tidak berubah karena layout.
if ($PSCmdlet.ShouldProcess("Keyboard", "ENG US")) {
    $list = New-WinUserLanguageList en-US
    Set-WinUserLanguageList $list -Force
}

Write-Host "Verifikasi: gpresult /r, auditpol /get /category:*"
Get-GPO -Name $GpoName | Select-Object DisplayName, GpoStatus
