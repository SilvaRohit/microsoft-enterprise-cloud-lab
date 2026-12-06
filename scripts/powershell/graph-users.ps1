# Microsoft Graph Directory User Report
# Requires an active Microsoft Graph connection

$users = Get-MgUser -All -Property `
    DisplayName,UserPrincipalName,Department,`
    JobTitle,OfficeLocation,AccountEnabled

Write-Host "`nEmployee Directory"

$users |
    Sort-Object Department,DisplayName |
    Select-Object DisplayName,Department,JobTitle,`
        OfficeLocation,AccountEnabled |
    Format-Table -AutoSize

Write-Host "`nDepartment Summary"

$users |
    Group-Object Department |
    Select-Object Name,Count |
    Format-Table -AutoSize

Write-Host "`nAccount Summary"

Write-Host "Total Users: $($users.Count)"

Write-Host "Enabled Users: $(@($users |
    Where-Object {$_.AccountEnabled -eq $true}).Count)"

Write-Host "Disabled Users: $(@($users |
    Where-Object {$_.AccountEnabled -eq $false}).Count)"