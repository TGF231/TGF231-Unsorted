# Verifica se o script está sendo executado como administrador
If (-Not ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator"))
{
    # Cria um novo processo com permissões de administrador
    $newProcess = New-Object System.Diagnostics.ProcessStartInfo "PowerShell";
    $newProcess.Arguments = "-NoProfile -ExecutionPolicy Bypass -File `"" + $MyInvocation.MyCommand.Path + "`"";
    $newProcess.Verb = "runas";
    [System.Diagnostics.Process]::Start($newProcess) | Out-Null;
    Exit;
}

# Debug: Verifique se está rodando como administrador
Write-Output "Executando como administrador."

# Função para adicionar regra de firewall se não existir
function Add-FirewallRuleIfNotExists {
    param (
        [string]$displayName,
        [string]$direction,
        [string]$protocol,
        [int]$localPort,
        [String]$service,
        [String]$program
    )

    $firewallRule = Get-NetFirewallRule -DisplayName $displayName -ErrorAction SilentlyContinue

    if ($firewallRule) {
        Write-Output "A regra $displayName já existe"
    }
    else {
        Write-Output "A regra $displayName foi adicionada"
        New-NetFirewallRule -DisplayName $displayName -Direction $direction -Protocol $protocol -LocalPort $localPort -service $service -program $program -Action Allow -Group "!MAXIMUS" > $null
    }
}

# Adiciona as regras de firewall
Add-FirewallRuleIfNotExists -displayName "FALCON TCP IN" -direction Inbound -protocol TCP -localPort 8585 -service FalconSLLService -program "C:\Program Files (x86)\Eagle\Falcon SLL\FalconSLL.exe"
Add-FirewallRuleIfNotExists -displayName "FALCON TCP OUT" -direction Outbound -protocol TCP -localPort 8585 -service FalconSLLService -program "C:\Program Files (x86)\Eagle\Falcon SLL\FalconSLL.exe"
Add-FirewallRuleIfNotExists -displayName "FALCON UPD IN" -direction Inbound -protocol UDP -localPort 8585 -service FalconSLLService -program "C:\Program Files (x86)\Eagle\Falcon SLL\FalconSLL.exe"
Add-FirewallRuleIfNotExists -displayName "FALCON UDP OUT" -direction Outbound -protocol UDP -localPort 8585 -service FalconSLLService -program "C:\Program Files (x86)\Eagle\Falcon SLL\FalconSLL.exe"
Add-FirewallRuleIfNotExists -displayName "FIREBIRD TCP IN" -direction Inbound -protocol TCP -localPort 3050 -service FirebirdServerDefaultInstance -program "C:\Program Files\Firebird\Firebird_2_5\bin\fb_inet_server.exe"
Add-FirewallRuleIfNotExists -displayName "FIREBIRD TCP OUT" -direction Outbound -protocol TCP -localPort 3050 -service FirebirdServerDefaultInstance -program "C:\Program Files\Firebird\Firebird_2_5\bin\fb_inet_server.exe"
Add-FirewallRuleIfNotExists -displayName "FIREBIRD UPD IN" -direction Inbound -protocol UDP -localPort 3050 -service FirebirdServerDefaultInstance -program "C:\Program Files\Firebird\Firebird_2_5\bin\fb_inet_server.exe"
Add-FirewallRuleIfNotExists -displayName "FIREBIRD UDP OUT" -direction Outbound -protocol UDP -localPort 3050 -service FirebirdServerDefaultInstance -program "C:\Program Files\Firebird\Firebird_2_5\bin\fb_inet_server.exe"

PAUSE
