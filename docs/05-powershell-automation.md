# Lab 05 — PowerShell Administration and Automation

**Status:** Completed  
**Platform:** Microsoft Entra ID / Microsoft Graph PowerShell SDK  
**Authentication:** Delegated and certificate-based application authentication

## 1. Overview

This lab demonstrates enterprise identity administration and automation using Microsoft Graph PowerShell SDK.

Building upon Lab 03 and Lab 04, the implementation covers employee lifecycle management, bulk provisioning, departmental access management, licence inventory and directory reporting.

The lab reuses the existing Entra application registration and certificate without requiring an additional Entra premium subscription.

## 2. Architecture

```mermaid
flowchart TD
    A[IT Administrator] --> B[PowerShell SDK]
    C[Employee CSV] --> B
    D[Department Mapping CSV] --> B
    B --> E[Microsoft Entra ID Authentication]
    E -->|OAuth Access Token| B
    B --> F[Microsoft Graph API]
    F --> G[User Management]
    F --> H[Security Groups]
    F --> I[Licence Inventory]
    F --> J[Session Management]
    B --> K[CSV Reporting]
```

## 3. Lab Environment

| Component | Technology |
|---|---|
| Operating system | macOS ARM64 |
| Scripting environment | PowerShell 7 |
| Administration SDK | Microsoft Graph PowerShell |
| Identity provider | Microsoft Entra ID |
| Application | Enterprise-Integration-Lab |
| Authentication | OAuth 2.0 / X.509 Certificate |
| Input configuration | CSV |
| Reporting | PowerShell / CSV |

### PowerShell installation

![PowerShell Version](../screenshots/integration/lab05-01-powershell-version.png)

### Microsoft Graph modules

![Microsoft Graph Modules](../screenshots/integration/lab05-02-microsoft-graph-modules.png)

## 4. Authentication

Two authentication methods were implemented and tested.

### 4.1 Delegated Authentication

Interactive administrator authentication using delegated Microsoft Graph permissions.

```powershell
Connect-MgGraph -Scopes "User.Read.All","GroupMember.Read.All" -ContextScope Process
```

![Delegated Authentication](../screenshots/integration/lab05-03-delegated-authentication.png)

### 4.2 Certificate-Based Authentication

The existing certificate from Lab 03 was converted into a password-protected PFX bundle and loaded into PowerShell.

```powershell
Connect-MgGraph `
    -TenantId $env:TENANT_ID `
    -ClientId $env:CLIENT_ID `
    -Certificate $cert `
    -ContextScope Process
```

![Certificate Authentication](../screenshots/integration/lab05-04-certificate-authentication.png)

![Graph User Retrieval](../screenshots/integration/lab05-05-powershell-graph-user-retrieval.png)

| Feature | Delegated | Application |
|---|---|---|
| Identity | Administrator | Service principal |
| Permission | Delegated scopes | Application permissions |
| Interactive sign-in | Yes | No |
| Primary use | Daily administration | Unattended automation |

## 5. User Administration and Reporting

PowerShell pipelines were used to retrieve, filter, sort and group directory objects.

```powershell
Get-MgUser -All `
    -Filter "department eq 'Finance'" `
    -Property DisplayName,Department |
    Select-Object DisplayName,Department
```

![User Filtering](../screenshots/integration/lab05-06-powershell-user-filtering.png)

![Department Summary](../screenshots/integration/lab05-07-powershell-department-summary.png)

![Directory Report](../screenshots/integration/lab05-08-powershell-directory-report.png)

Script: [graph-users.ps1](../scripts/powershell/graph-users.ps1)

Server-side filtering reduces unnecessary API responses, while PowerShell pipelines provide flexible local object processing.

## 6. Bulk Employee Onboarding

Employee records were imported from CSV and provisioned automatically through Microsoft Graph.

The implementation includes duplicate account checking, temporary password input, employee attribute assignment and individual error handling.

![Employee CSV Import](../screenshots/integration/lab05-09-employee-csv-import.png)

![Bulk Employee Onboarding](../screenshots/integration/lab05-10-bulk-employee-onboarding.png)

![Provisioned Users](../screenshots/integration/lab05-11-entra-provisioned-users.png)

### Idempotency Testing

Re-executing the onboarding script skips existing employee accounts rather than creating duplicates.

![Duplicate Prevention](../screenshots/integration/lab05-12-duplicate-prevention.png)

Script: [graph-bulk-onboarding.ps1](../scripts/powershell/graph-bulk-onboarding.ps1)

Configuration: [sample-employees.csv](../configs/sample-employees.csv)

## 7. Bulk Employee Attribute Updates

Employee promotions, departmental transfers and office relocations were simulated through CSV-driven updates.

![Employee Update CSV](../screenshots/integration/lab05-13-employee-update-csv.png)

![Bulk Employee Update](../screenshots/integration/lab05-14-bulk-employee-update.png)

![Updated Employee Attributes](../screenshots/integration/lab05-15-updated-employee-attributes.png)

Script: [graph-bulk-update.ps1](../scripts/powershell/graph-bulk-update.ps1)

Configuration: [sample-employee-updates.csv](../configs/sample-employee-updates.csv)

## 8. Automated Group Membership Management

Departmental security group membership was managed using employee department attributes and a configurable mapping file.

| Department | Security Group |
|---|---|
| IT | SG-IT |
| Finance | SG-Finance |
| Procurement | SG-Procurement |
| Human Resources | SG-HR |

![Department Group Mapping](../screenshots/integration/lab05-16-department-group-mapping.png)

![Automated Group Assignment](../screenshots/integration/lab05-17-automated-group-assignment.png)

### Departmental Transfer

The automation removes outdated departmental memberships and assigns the appropriate security group while preserving unrelated memberships.

![Department Transfer](../screenshots/integration/lab05-18-department-transfer.png)

![Verified Group Membership](../screenshots/integration/lab05-19-verified-group-membership.png)

Script: [graph-group-assignment.ps1](../scripts/powershell/graph-group-assignment.ps1)

Configuration: [department-group-mapping.csv](../configs/department-group-mapping.csv)

This provides a script-based alternative to licensed Entra dynamic group membership for basic departmental access management.

## 9. Microsoft 365 Licence Inventory

Microsoft Graph PowerShell was used to query subscribed products, consumed licences and available licence capacity.

```powershell
Get-MgSubscribedSku -All |
    Select-Object SkuPartNumber,ConsumedUnits,
    @{Name="TotalLicenses";Expression={$_.PrepaidUnits.Enabled}},
    @{Name="AvailableLicenses";Expression={$_.PrepaidUnits.Enabled - $_.ConsumedUnits}} |
    Format-Table -AutoSize
```

Required application permission: `LicenseAssignment.Read.All`.

![Licence Inventory](../screenshots/integration/lab05-20-license-inventory.png)

Licence availability depends on the subscriptions provisioned within the tenant.

## 10. Employee Offboarding

Employee offboarding was demonstrated through account disabling and session revocation.

```powershell
Update-MgUser -UserId $upn -AccountEnabled:$false

Revoke-MgUserSignInSession -UserId $upn
```

![Employee Offboarding](../screenshots/integration/lab05-21-employee-offboarding.png)

Production offboarding should additionally address group membership removal, licence recovery, application access and organizational data retention.

## 11. Directory Reporting and CSV Export

Directory information was exported into CSV format for administrative reporting and auditing.

```powershell
Get-MgUser -All `
    -Property DisplayName,UserPrincipalName,Department,JobTitle,AccountEnabled |
    Select-Object DisplayName,UserPrincipalName,Department,JobTitle,AccountEnabled |
    Export-Csv ./powershell-directory-report.csv -NoTypeInformation
```

![Directory CSV Export](../screenshots/integration/lab05-22-directory-csv-export.png)

Generated directory reports are excluded from version control to protect employee information.

## 12. Microsoft Graph API Permissions

| Application Permission | Purpose |
|---|---|
| User.Read.All | Read directory users |
| User.ReadWrite.All | Create and update users |
| GroupMember.Read.All | Read group membership |
| GroupMember.ReadWrite.All | Manage group membership |
| Group.Create | Create security groups |
| User.EnableDisableAccount.All | Enable or disable accounts |
| User.RevokeSessions.All | Revoke user sessions |
| LicenseAssignment.Read.All | Retrieve licence inventory |

Application permissions require administrator consent.

## 13. Enterprise Use Case

The implementation demonstrates the Joiner–Mover–Leaver identity lifecycle.

```mermaid
flowchart LR
    A[HR System / ERP] --> B[PowerShell Automation]
    B --> C[Joiner]
    B --> D[Mover]
    B --> E[Leaver]
    C --> F[Provision Account]
    D --> G[Update Attributes and Access]
    E --> H[Disable Account and Revoke Sessions]
    F --> I[Microsoft Entra ID]
    G --> I
    H --> I
```

The same approach can be extended to integrate HR systems and ERP applications with Microsoft Entra ID through scheduled automation or event-driven workflows.

## 14. Security and Production Considerations

- Apply least-privilege permissions.
- Separate administrator and application identities.
- Protect certificates, private keys and temporary passwords.
- Implement approval workflows for access changes.
- Introduce audit logging, retry handling and dry-run functionality.
- Use managed identities where supported.
- Respect the authoritative identity source in hybrid AD environments.
- Exclude credentials and sensitive directory reports from Git.

## 15. Lab Outcomes

- Microsoft Graph PowerShell SDK administration.
- Delegated and certificate-based authentication.
- Bulk employee provisioning with duplicate prevention.
- Automated employee attribute updates.
- Department-based security group management.
- Microsoft 365 licence inventory.
- Employee account disabling and session revocation.
- Directory reporting and CSV export.

The implemented scripts provide reusable administrative functionality. A standalone administration toolkit and scheduled execution remain potential future enhancements.

## 16. References

- [Microsoft Graph PowerShell SDK](https://learn.microsoft.com/en-us/powershell/microsoftgraph/overview)
- [Microsoft Graph PowerShell Authentication](https://learn.microsoft.com/en-us/powershell/microsoftgraph/authentication-commands)
- [Microsoft Graph API Documentation](https://learn.microsoft.com/en-us/graph/overview)
- [Microsoft Graph Permissions Reference](https://learn.microsoft.com/en-us/graph/permissions-reference)
