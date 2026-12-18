# SOC-CLIENT-01, Z02-Client. Idempotent, dukung -WhatIf.
# OpenSSH Server key-only, Wazuh agent, keyboard ENG US.
# Tanpa password di skrip. Kunci publik operator diisi lewat parameter.
# Snapshot baru hanya sesudah login console domain dan lokal terbukti.
[CmdletBinding(SupportsShouldProcess)]
param(
    [string]$OperatorPublicKey = "",
    [string]$WazuhManager = "192.168.30.10",
    [string]$WazuhAgentName = "client-vlan20",
    [string]$WazuhMsiPath = ""
)

$ErrorActionPreference = "Stop"

# OpenSSH Server.
$cap = Get-WindowsCapability -Online -Name "OpenSSH.Server*"
if ($cap.State -ne "Installed") {
    if ($PSCmdlet.ShouldProcess("OpenSSH.Server", "Install")) {
        Add-WindowsCapability -Online -Name $cap.Name | Out-Null
    }
}
if ($PSCmdlet.ShouldProcess("sshd", "Start dan Automatic")) {
    Set-Service sshd -StartupType Automatic
    Start-Service sshd
}

# Kunci publik operator untuk akun administrator.
if ($OperatorPublicKey -match "^ssh-(ed25519|rsa) ") {
    $keys = "C:\ProgramData\ssh\administrators_authorized_keys"
    $existing = if (Test-Path $keys) { Get-Content $keys } else { @() }
    if ($existing -notcontains $OperatorPublicKey) {
        if ($PSCmdlet.ShouldProcess($keys, "Tambah kunci publik")) {
            Add-Content -Path $keys -Value $OperatorPublicKey
        }
    }
    if ($PSCmdlet.ShouldProcess($keys, "Perbaiki ACL")) {
        icacls $keys /inheritance:r /grant "Administrators:F" `
            /grant "SYSTEM:F" | Out-Null
        Restart-Service sshd
    }
} else {
    Write-Warning "OperatorPublicKey kosong, kunci tidak diubah."
}

# Audit client: Logon, Process Creation, Account Lockout.
foreach ($sub in @("Logon", "Process Creation", "Account Lockout")) {
    if ($PSCmdlet.ShouldProcess($sub, "Aktifkan audit")) {
        auditpol /set /subcategory:"$sub" /success:enable /failure:enable | Out-Null
    }
}

# Wazuh agent: install hanya bila MSI diberikan, selain itu verifikasi.
$svc = Get-Service WazuhSvc -ErrorAction SilentlyContinue
if (-not $svc -and $WazuhMsiPath) {
    if ($PSCmdlet.ShouldProcess("Wazuh agent", "Install dari MSI")) {
        msiexec /i $WazuhMsiPath /q `
            WAZUH_MANAGER=$WazuhManager WAZUH_AGENT_NAME=$WazuhAgentName
    }
    $svc = Get-Service WazuhSvc -ErrorAction SilentlyContinue
}
if ($svc -and $PSCmdlet.ShouldProcess("WazuhSvc", "Start dan Automatic")) {
    Set-Service WazuhSvc -StartupType Automatic
    Start-Service WazuhSvc
}

# Keyboard ENG US saja.
if ($PSCmdlet.ShouldProcess("Keyboard", "ENG US")) {
    Set-WinUserLanguageList (New-WinUserLanguageList en-US) -Force
}

Write-Host "Verifikasi:"
Get-Service sshd, WazuhSvc -ErrorAction SilentlyContinue |
    Select-Object Status, Name
Write-Host "Agent harus terhubung ke $WazuhManager port 1514."
Write-Host "Jangan update Windows sebelum snapshot."
