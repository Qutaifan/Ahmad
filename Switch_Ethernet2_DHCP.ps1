# Switch "Ethernet 2" to automatic (DHCP). Run as Administrator.
# If no DHCP lease arrives within 60s, it restores the static NAV setup
# (10.1.30.238/24, host routes to 10.1.100.1/.9/.13 via 10.1.30.254).
$if = "Ethernet 2"
$navRoutes = '10.1.100.1/32','10.1.100.9/32','10.1.100.13/32'

Get-NetIPAddress -InterfaceAlias $if -AddressFamily IPv4 -ErrorAction SilentlyContinue | Remove-NetIPAddress -Confirm:$false -ErrorAction SilentlyContinue
foreach ($d in $navRoutes) { Remove-NetRoute -InterfaceAlias $if -DestinationPrefix $d -Confirm:$false -ErrorAction SilentlyContinue }
Set-NetIPInterface -InterfaceAlias $if -Dhcp Enabled
Set-DnsClientServerAddress -InterfaceAlias $if -ResetServerAddresses
ipconfig /renew "$if" | Out-Null

$a = $null
for ($i = 0; $i -lt 12; $i++) {
  Start-Sleep 5
  $a = Get-NetIPAddress -InterfaceAlias $if -AddressFamily IPv4 -ErrorAction SilentlyContinue | Where-Object { $_.IPAddress -notlike '169.254*' }
  if ($a) { break }
}

if ($a) {
  Write-Host "DHCP OK: $($a.IPAddress)/$($a.PrefixLength)" -ForegroundColor Green
} else {
  Write-Host "No DHCP lease after 60s - DHCP server still down. Restoring static NAV setup." -ForegroundColor Yellow
  Set-NetIPInterface -InterfaceAlias $if -Dhcp Disabled
  Get-NetIPAddress -InterfaceAlias $if -AddressFamily IPv4 -ErrorAction SilentlyContinue | Remove-NetIPAddress -Confirm:$false -ErrorAction SilentlyContinue
  New-NetIPAddress -InterfaceAlias $if -IPAddress 10.1.30.238 -PrefixLength 24 | Out-Null
  foreach ($d in $navRoutes) { New-NetRoute -InterfaceAlias $if -DestinationPrefix $d -NextHop 10.1.30.254 -RouteMetric 5 -ErrorAction SilentlyContinue | Out-Null }
  Set-DnsClientServerAddress -InterfaceAlias $if -ServerAddresses 10.1.100.13,10.1.100.1
}

$r = Test-NetConnection 10.1.100.9 -Port 7046 -WarningAction SilentlyContinue
Write-Host "NAV 10.1.100.9:7046 reachable: $($r.TcpTestSucceeded) via $($r.InterfaceAlias)"
