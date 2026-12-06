# Bulk Employee Onboarding
# Requires an active Microsoft Graph connection

$domain = Read-Host "Enter tenant domain"
$employees = Import-Csv ./configs/sample-employees.csv

foreach ($employee in $employees) {

    $upn = "$($employee.Username)@$domain"
    $displayName = "$($employee.FirstName) $($employee.LastName)"

    $existing = Get-MgUser -Filter "userPrincipalName eq '$upn'"

    if ($existing) {
        Write-Host "SKIPPED: $upn already exists"
        continue
    }

    $password = Read-Host "Enter temporary password for $displayName" -MaskInput

    $params = @{
        AccountEnabled = $true
        DisplayName = $displayName
        GivenName = $employee.FirstName
        Surname = $employee.LastName
        UserPrincipalName = $upn
        MailNickname = $employee.Username
        Department = $employee.Department
        JobTitle = $employee.JobTitle
        OfficeLocation = $employee.OfficeLocation

        PasswordProfile = @{
            Password = $password
            ForceChangePasswordNextSignIn = $true
        }
    }

    try {
        $user = New-MgUser @params -ErrorAction Stop

        Write-Host "CREATED: $($user.UserPrincipalName)"
    }
    catch {
        Write-Host "FAILED: $upn"
        Write-Host $_.Exception.Message
    }
    finally {
        Remove-Variable password,params -ErrorAction SilentlyContinue
    }
}