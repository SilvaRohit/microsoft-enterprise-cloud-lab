# Department-Based Group Membership Management
# Requires an active Microsoft Graph connection

$ErrorActionPreference = "Stop"

$domain = Read-Host "Enter tenant domain"

$employees = Import-Csv ./configs/sample-employees.csv
$mappings = Import-Csv ./configs/department-group-mapping.csv

$groups = @{}

# Validate departmental groups before making changes

foreach ($mapping in $mappings) {

    $group = @(Get-MgGroup -All `
        -Filter "displayName eq '$($mapping.GroupName)'")

    if ($group.Count -ne 1 -or
        -not $group[0].SecurityEnabled) {

        throw "Invalid or ambiguous group: $($mapping.GroupName)"
    }

    $groups[$mapping.Department] = $group[0]
}

# Process test employees only

foreach ($employee in $employees) {

    $upn = "$($employee.Username)@$domain"

    try {

        $user = Get-MgUser -UserId $upn `
            -Property Id,DisplayName,Department,AccountEnabled

        if (-not $user.AccountEnabled) {
            Write-Host "SKIPPED: $upn is disabled"
            continue
        }

        if (-not $user.Department -or
            -not $groups.ContainsKey($user.Department)) {

            Write-Host "SKIPPED: No department mapping for $upn"
            continue
        }

        $targetGroup = $groups[$user.Department]

        $memberships = @(
            Get-MgUserMemberOf -UserId $user.Id -All
        )

        $memberIds = @($memberships.Id)

        Write-Host "`nProcessing: $($user.DisplayName)"
        Write-Host "Department: $($user.Department)"

        # Remove outdated departmental memberships

        foreach ($group in $groups.Values) {

            if ($group.Id -ne $targetGroup.Id -and
                $group.Id -in $memberIds) {

                Remove-MgGroupMemberByRef `
                    -GroupId $group.Id `
                    -DirectoryObjectId $user.Id

                Write-Host "REMOVED: $($group.DisplayName)"
            }
        }

        # Assign correct departmental group

        if ($targetGroup.Id -notin $memberIds) {

            New-MgGroupMemberByRef `
                -GroupId $targetGroup.Id `
                -BodyParameter @{
                    "@odata.id" = "https://graph.microsoft.com/v1.0/directoryObjects/$($user.Id)"
                }

            Write-Host "ADDED: $($targetGroup.DisplayName)"
        }
        else {
            Write-Host "UNCHANGED: $($targetGroup.DisplayName)"
        }
    }
    catch {
        Write-Host "FAILED: $upn"
        Write-Host $_.Exception.Message
    }
}