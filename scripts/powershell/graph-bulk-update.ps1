# Bulk Employee Attribute Updates
# Requires an active Microsoft Graph connection

$domain = Read-Host "Enter tenant domain"
$employees = Import-Csv ./configs/sample-employee-updates.csv

foreach ($employee in $employees) {

    $upn = "$($employee.Username)@$domain"

    try {
        $user = Get-MgUser -UserId $upn -ErrorAction Stop

        Update-MgUser `
            -UserId $user.Id `
            -Department $employee.Department `
            -JobTitle $employee.JobTitle `
            -OfficeLocation $employee.OfficeLocation `
            -ErrorAction Stop

        Write-Host "UPDATED: $upn"
    }
    catch {
        Write-Host "FAILED: $upn"
        Write-Host $_.Exception.Message
    }
}